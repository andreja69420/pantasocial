"""Two-body orbit tools for linking the IRAS (1983) and AKARI (2006) detections.

Barycentric ICRS (equatorial) frame, au and years. Observer = geocentre
(IRAS/AKARI orbit altitude is <1e-4 arcsec of parallax at >300 au).
"""
import numpy as np
from astropy.time import Time
from astropy.coordinates import get_body_barycentric, solar_system_ephemeris
import astropy.units as u
from scipy.optimize import root

GM_SUN = 4 * np.pi**2                 # au^3 / yr^2
GM = GM_SUN * 1.001341                # Sun + planets: distant body orbits the barycentre
C_AU_YR = 63241.077                   # speed of light, au/yr
solar_system_ephemeris.set('builtin')


def earth_pos(t):
    return get_body_barycentric('earth', Time(t)).xyz.to(u.au).value.T


def unit(ra, dec):
    ra, dec = np.radians(ra), np.radians(dec)
    return np.array([np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)]).T


def radec(v):
    v = np.atleast_2d(v)
    r = np.linalg.norm(v, axis=1)
    return np.degrees(np.arctan2(v[:, 1], v[:, 0])) % 360, np.degrees(np.arcsin(v[:, 2] / r))


def stumpff(z):
    z = np.asarray(z, float)
    c2 = np.empty_like(z); c3 = np.empty_like(z)
    p, n, s = z > 1e-6, z < -1e-6, np.abs(z) <= 1e-6
    sp = np.sqrt(z[p]); sn = np.sqrt(-z[n])
    c2[p] = (1 - np.cos(sp)) / z[p];            c3[p] = (sp - np.sin(sp)) / sp**3
    c2[n] = (np.cosh(sn) - 1) / -z[n];          c3[n] = (np.sinh(sn) - sn) / sn**3
    c2[s] = 0.5 - z[s] / 24;                    c3[s] = 1 / 6 - z[s] / 120
    return c2, c3


def kepler(r0, v0, dt, mu=GM):
    """Universal-variable propagation of state(s) r0, v0 by dt (scalar)."""
    r0 = np.asarray(r0, float); v0 = np.asarray(v0, float)
    rn = np.linalg.norm(r0); vr = r0 @ v0 / rn
    alpha = 2 / rn - v0 @ v0 / mu
    smu = np.sqrt(mu)
    x = smu * abs(alpha) * dt if alpha > 1e-12 else smu * dt / rn
    for _ in range(100):
        z = alpha * x * x
        c2, c3 = stumpff(np.array([z])); c2, c3 = c2[0], c3[0]
        F = rn * vr / smu * x * x * c2 + (1 - alpha * rn) * x**3 * c3 + rn * x - smu * dt
        dF = rn * vr / smu * x * (1 - z * c3) + (1 - alpha * rn) * x * x * c2 + rn
        dx = F / dF; x -= dx
        if abs(dx) < 1e-12 * max(1, abs(x)): break
    z = alpha * x * x; c2, c3 = stumpff(np.array([z])); c2, c3 = c2[0], c3[0]
    f = 1 - x * x / rn * c2; g = dt - x**3 / smu * c3
    r = f * r0 + g * v0; rr = np.linalg.norm(r)
    fd = smu / (rr * rn) * (alpha * x**3 * c3 - x); gd = 1 - x * x / rr * c2
    return r, fd * r0 + gd * v0


def lambert(r1, r2, dt):
    """Velocity at r1 that reaches r2 after dt (short-way, by shooting)."""
    guess = (r2 - r1) / dt
    sol = root(lambda v: kepler(r1, v, dt)[0] - r2, guess, method='hybr', options={'xtol': 1e-13})
    return sol.x, sol.success


def elements(r, v, mu=GM):
    """a, e, i (ecliptic), perihelion q, aphelion Q."""
    eps = np.radians(23.4392911)
    R = np.array([[1, 0, 0], [0, np.cos(eps), np.sin(eps)], [0, -np.sin(eps), np.cos(eps)]])
    r, v = R @ r, R @ v
    h = np.cross(r, v); rn = np.linalg.norm(r)
    evec = np.cross(v, h) / mu - r / rn; e = np.linalg.norm(evec)
    a = 1 / (2 / rn - v @ v / mu)
    inc = np.degrees(np.arccos(h[2] / np.linalg.norm(h)))
    return a, e, inc, a * (1 - e), a * (1 + e) if e < 1 else np.inf


def observe(r_obj_at, v_obj_at, t_epoch, t_obs):
    """Geocentric astrometric RA/Dec at t_obs (with light-time) of an orbit given at t_epoch."""
    E = earth_pos(t_obs)
    dt = (Time(t_obs) - Time(t_epoch)).to(u.yr).value
    r, _ = kepler(r_obj_at, v_obj_at, dt)
    for _ in range(3):
        lt = np.linalg.norm(r - E) / C_AU_YR
        r, _ = kepler(r_obj_at, v_obj_at, dt - lt)
    return radec(r - E), np.linalg.norm(r - E)


def link(ra1, de1, t1, ra2, de2, t2, rho1, rho2):
    """Orbit through geocentric detections (ra,dec) at t1,t2 at geocentric distances rho1, rho2.
    Light-time handled by placing the object at emission times. Returns r1, v1 at emission epoch t1e."""
    E1, E2 = earth_pos(t1), earth_pos(t2)
    X1 = E1 + rho1 * unit(ra1, de1); X2 = E2 + rho2 * unit(ra2, de2)
    t1e = Time(t1) - (rho1 / C_AU_YR) * u.yr; t2e = Time(t2) - (rho2 / C_AU_YR) * u.yr
    dt = (t2e - t1e).to(u.yr).value
    v1, ok = lambert(X1, X2, dt)
    return X1, v1, t1e, ok


def kepler_vec(r0, v0, dt, mu=GM):
    """Vectorised universal-variable propagation: r0, v0 (N,3), dt scalar or (N,)."""
    r0 = np.asarray(r0, float); v0 = np.asarray(v0, float)
    dt = np.broadcast_to(np.asarray(dt, float), (len(r0),)).copy()
    rn = np.linalg.norm(r0, axis=1); vr = np.einsum('ij,ij->i', r0, v0) / rn
    alpha = 2 / rn - np.einsum('ij,ij->i', v0, v0) / mu
    smu = np.sqrt(mu)
    x = smu * dt / rn
    for _ in range(60):
        z = alpha * x * x; c2, c3 = stumpff(z)
        F = rn * vr / smu * x * x * c2 + (1 - alpha * rn) * x**3 * c3 + rn * x - smu * dt
        dF = rn * vr / smu * x * (1 - z * c3) + (1 - alpha * rn) * x * x * c2 + rn
        dx = F / dF; x -= dx
        if np.all(np.abs(dx) < 1e-12 * np.maximum(1, np.abs(x))): break
    z = alpha * x * x; c2, c3 = stumpff(z)
    f = 1 - x * x / rn * c2; g = dt - x**3 / smu * c3
    r = f[:, None] * r0 + g[:, None] * v0
    return r


def observe_vec(X, V, t_epoch_mjd, t_obs):
    """Geocentric RA/Dec (deg) and distance at Time t_obs for N orbits (X,V at t_epoch_mjd)."""
    E = earth_pos(t_obs)
    dt = (t_obs.mjd - np.asarray(t_epoch_mjd)) / 365.25
    r = kepler_vec(X, V, dt)
    for _ in range(2):
        lt = np.linalg.norm(r - E, axis=1) / C_AU_YR
        r = kepler_vec(X, V, dt - lt)
    ra, de = radec(r - E)
    return ra, de, np.linalg.norm(r - E, axis=1), np.linalg.norm(r, axis=1)
