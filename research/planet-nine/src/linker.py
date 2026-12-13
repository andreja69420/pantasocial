"""Distant slow-mover linker (HelioLinC-style) for single-night detections.

For each trial barycentric distance d, every detection is moved from the
observer to a point at distance d along its line of sight, which removes
Earth's parallax. A body at that distance then moves almost linearly on the
sky for years, so pairs of detections from different nights each give a
(position, velocity) estimate at a common reference epoch; detections of one
body agree in that 4-D space and form a cluster.
"""
import numpy as np
from scipy.spatial import cKDTree
from scipy.optimize import least_squares
from scipy.sparse.csgraph import connected_components
from scipy.sparse import coo_matrix
from astropy.time import Time
import orbit as ob

YR = 365.25
_egrid = None


def earth_interp(mjd):
    """Barycentric Earth position at many epochs via a 1-day table (error << 1e-5 au)."""
    global _egrid
    lo, hi = np.floor(mjd.min()) - 2, np.ceil(mjd.max()) + 2
    if _egrid is None or _egrid[0][0] > lo or _egrid[0][-1] < hi:
        g = np.arange(lo, hi + 1, 0.25)
        _egrid = (g, ob.earth_pos(Time(g, format='mjd')))
    g, E = _egrid
    return np.c_[[np.interp(mjd, g, E[:, k]) for k in range(3)]].T


def tangent(ra, dec, ra0, dec0):
    """Gnomonic projection, arcsec."""
    ra, dec, ra0, dec0 = map(np.radians, (ra, dec, ra0, dec0))
    c = np.sin(dec0) * np.sin(dec) + np.cos(dec0) * np.cos(dec) * np.cos(ra - ra0)
    x = np.cos(dec) * np.sin(ra - ra0) / c
    y = (np.cos(dec0) * np.sin(dec) - np.sin(dec0) * np.cos(dec) * np.cos(ra - ra0)) / c
    return np.degrees(x) * 3600, np.degrees(y) * 3600


def helio_shift(mjd, ra, dec, d, E=None):
    """Barycentric direction (ra, dec) and emission time for detections at distance d."""
    if E is None:
        E = earth_interp(mjd)
    u = ob.unit(ra, dec)
    eu = np.einsum('ij,ij->i', E, u)
    rho = -eu + np.sqrt(eu**2 - np.einsum('ij,ij->i', E, E) + d * d)
    X = E + rho[:, None] * u
    hra, hdec = ob.radec(X)
    return hra, hdec, mjd - rho / ob.C_AU_YR * YR


def link(det, d, ra0, dec0, tref, dt_min=10.0, dt_max=220.0, vmax=None,
         tol_pos=20.0, tol_vel=6.0, min_nights=3):
    """det: DataFrame with mjd, ra, dec, night. Returns list of index arrays (candidate tracklets)."""
    hra, hdec, te = helio_shift(det.mjd.values, det.ra.values, det.dec.values, d)
    x, y = tangent(hra, hdec, ra0, dec0)
    if vmax is None:   # arcsec / yr: fastest bound heliocentric angular rate at distance d, +20%
        vmax = 1.2 * np.sqrt(2) * 360 / d**1.5 * 3600
    tree = cKDTree(np.c_[x, y])
    pairs = tree.query_pairs(vmax * dt_max / YR, output_type='ndarray')
    if len(pairs) == 0:
        return []
    i, j = pairs[:, 0], pairs[:, 1]
    dt = (te[j] - te[i]) / YR
    sw = dt < 0
    i[sw], j[sw] = j[sw].copy(), i[sw].copy(); dt = np.abs(dt)
    ok = (dt * YR >= dt_min) & (dt * YR <= dt_max) & (det.night.values[i] != det.night.values[j])
    i, j, dt = i[ok], j[ok], dt[ok]
    vx = (x[j] - x[i]) / dt; vy = (y[j] - y[i]) / dt
    ok = np.hypot(vx, vy) <= vmax
    i, j, dt, vx, vy = i[ok], j[ok], dt[ok], vx[ok], vy[ok]
    if len(i) == 0:
        return []
    tm = 0.5 * (te[i] + te[j]); xm = 0.5 * (x[i] + x[j]); ym = 0.5 * (y[i] + y[j])
    lever = (tref - tm) / YR
    x0 = xm + vx * lever; y0 = ym + vy * lever
    # position tolerance grows with extrapolation (velocity error ~ 0.3"/dt)
    vel_err = 0.3 / dt
    feat = np.c_[x0 / tol_pos, y0 / tol_pos, vx / tol_vel, vy / tol_vel]
    t2 = cKDTree(feat)
    pp = t2.query_pairs(1.0 + 0 * vel_err.mean(), output_type='ndarray')
    if len(pp) == 0:
        return []
    n = len(i)
    A = coo_matrix((np.ones(len(pp)), (pp[:, 0], pp[:, 1])), shape=(n, n))
    ncomp, lab = connected_components(A, directed=False)
    out = []
    sizes = np.bincount(lab)
    for c in np.where(sizes >= 2)[0]:
        m = lab == c
        idx = np.unique(np.r_[i[m], j[m]])
        if det.night.values[idx].astype(int).tolist() and len(np.unique(det.night.values[idx])) >= min_nights:
            out.append(idx)
    return out


def fit_orbit(det, idx, d0, start=None, t0=None):
    """Full two-body fit to detections idx. Returns (rms arcsec, X, V, t_epoch, residuals).
    start, t0: start from a previous solution (state at epoch t0), e.g. while clipping outliers."""
    sub = det.iloc[idx]
    mjd = sub.mjd.values; E = earth_interp(mjd)
    if t0 is None:
        t0 = np.median(mjd)
    hra, hdec, te = helio_shift(mjd, sub.ra.values, sub.dec.values, d0, E)
    u = ob.unit(hra, hdec)
    k = np.argsort(te)
    p0 = d0 * u[k[0]]; p1 = d0 * u[k[-1]]
    v0 = (p1 - p0) / ((te[k[-1]] - te[k[0]]) / YR)
    X0 = d0 * ob.unit(*[np.atleast_1d(v)[0] for v in ob.radec(p0 + v0 * (t0 - te[k[0]]) / YR)])
    cosd = np.cos(np.radians(sub.dec.values))

    def model(p):
        X, V = p[:3], p[3:]
        dt = (mjd - t0) / YR
        r = ob.kepler_vec(np.repeat(X[None], len(mjd), 0), np.repeat(V[None], len(mjd), 0), dt)
        lt = np.linalg.norm(r - E, axis=1) / ob.C_AU_YR
        r = ob.kepler_vec(np.repeat(X[None], len(mjd), 0), np.repeat(V[None], len(mjd), 0), dt - lt)
        ra, de = ob.radec(r - E)
        dra = ((ra - sub.ra.values + 180) % 360 - 180) * cosd * 3600
        return np.r_[dra, (de - sub.dec.values) * 3600]

    res = least_squares(model, np.r_[X0, v0] if start is None else np.asarray(start, float), x_scale=np.r_[np.full(3, d0 * 1e-3), np.full(3, 0.05)],
                        method='lm', max_nfev=4000)
    r = res.fun
    rms = np.sqrt(np.mean(r**2))
    return rms, res.x[:3], res.x[3:], t0, r


def predict(X, V, t0, mjd):
    """Geocentric RA/Dec of a fitted orbit at epochs mjd."""
    mjd = np.atleast_1d(mjd); E = earth_interp(mjd); n = len(mjd)
    dt = (mjd - t0) / YR
    r = ob.kepler_vec(np.repeat(X[None], n, 0), np.repeat(V[None], n, 0), dt)
    lt = np.linalg.norm(r - E, axis=1) / ob.C_AU_YR
    r = ob.kepler_vec(np.repeat(X[None], n, 0), np.repeat(V[None], n, 0), dt - lt)
    return ob.radec(r - E)


def extend(det, idx, X, V, t0, radius=12.0, night_mjd=None):
    """Attach detections from other nights that lie within radius (arcsec) of the orbit prediction."""
    have = set(det.night.values[idx])
    if night_mjd is None:
        night_mjd = det.groupby('night').mjd.median()
    others = night_mjd[~night_mjd.index.isin(have)]
    if len(others) == 0:
        return idx
    pra, pde = predict(X, V, t0, others.values)
    add = []
    for (n, m), ra, de in zip(others.items(), pra, pde):
        sel = np.where(det.night.values == n)[0]
        c = np.cos(np.radians(de))
        dd = np.hypot((det.ra.values[sel] - ra) * c, det.dec.values[sel] - de) * 3600
        if len(dd) and dd.min() < radius:
            add.append(sel[np.argmin(dd)])
    return np.unique(np.r_[idx, add]).astype(int)
