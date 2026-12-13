import sys; sys.path.insert(0, '.')
import numpy as np
from orbit import *
from astropy.time import Time
import astropy.units as u
from astropy.coordinates import SkyCoord

ira, idec = 35.74075, -48.5125          # IRAS F02211-4844 (J2000)
ara, adec = 35.18379, -49.2135          # AKARI-MUSL J0220440-491247
tI0, tI1 = Time('1983-06-26'), Time('1983-09-01')
tA = Time('2006-12-26T12:00')

print('1) Parallax smear of a fixed-distance object across the IRAS scan window (Jun 26 - Sep 1 1983)')
for d in (500, 600, 700):
    X = earth_pos(tI0) + d * unit(ira, idec)       # place body on the IRAS line of sight on Jun 26
    v = np.zeros(3)                                 # ignore orbital motion (~18" in 2 months)
    pts = []
    for t in Time(np.linspace(tI0.mjd, tI1.mjd, 12), format='mjd'):
        (r_, d_), rho = radec(X - earth_pos(t)), None
        pts.append(SkyCoord(r_[0], d_[0], unit='deg'))
    sep = max(pts[0].separation(p).arcmin for p in pts)
    print(f'   d={d} au: apparent drift up to {sep:.1f} arcmin over the window')

print('\n2) Pure-parallax offset between Jun 26 2006 and Dec 26 2006 (AKARI scan dates)')
for d in (500, 700):
    X = earth_pos(tA) + d * unit(ara, adec)
    p1 = radec(X - earth_pos(Time('2006-06-26')))
    s = SkyCoord(ara, adec, unit='deg').separation(SkyCoord(p1[0][0], p1[1][0], unit='deg')).arcmin
    print(f'   d={d} au: {s:.1f} arcmin')

print('\n3) Orbits linking IRAS (each date in window) -> AKARI, scanning geocentric distances')
rows = []
for tI in Time(np.linspace(tI0.mjd, tI1.mjd, 7), format='mjd'):
    for rho1 in np.arange(200, 2001, 25):
        for drho in np.linspace(-12, 12, 49):
            rho2 = rho1 + drho
            X1, v1, t1e, ok = link(ira, idec, tI, ara, adec, tA, rho1, rho2)
            if not ok: continue
            a, e, inc, q, Q = elements(X1, v1)
            r = np.linalg.norm(X1)
            rows.append((tI.iso[:10], rho1, rho2, r, a, e, inc, q, Q))
rows = np.array(rows, dtype=object)
r = rows[:, 3].astype(float); a = rows[:, 4].astype(float); e = rows[:, 5].astype(float)
bound = (e < 1) & (a > 0)
print(f'   solutions: {len(rows)}, bound: {bound.sum()}')
print(f'   heliocentric distance range of bound solutions: {r[bound].min():.0f}-{r[bound].max():.0f} au')
for lo, hi in ((200, 300), (300, 400), (400, 500), (500, 600), (600, 700), (700, 1000), (1000, 2100)):
    m = bound & (r >= lo) & (r < hi)
    if m.any():
        inc = rows[m, 6].astype(float); ee = e[m]
        print(f'   r {lo}-{hi} au: {m.sum():5d} bound; e {ee.min():.2f}-{ee.max():.2f}; i {inc.min():.0f}-{inc.max():.0f} deg; a {a[m].min():.0f}-{a[m].max():.0f}')
    else:
        print(f'   r {lo}-{hi} au: no bound orbit')
np.save('link_solutions.npy', rows, allow_pickle=True)
