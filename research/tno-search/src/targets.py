"""Rank nside-32 pixels near the ecliptic by DECam cadence: best count of distinct nights in a 60-day window."""
import sys, numpy as np, pandas as pd, healpy as hp
S = '/tmp/claude-0/s/059102681848/scratchpad'
E = pd.read_csv(f'{S}/data/exposures_depth_all.csv')
E = E[(E.exptime >= 30) & E['filter'].isin(list('grizY'))].copy()
E['night'] = np.floor(E.mjd - 0.3).astype(int)
eps = np.radians(23.4393)
def ecl(ra, dec):
    ra, dec = np.radians(ra), np.radians(dec)
    sb = np.sin(dec) * np.cos(eps) - np.cos(dec) * np.sin(eps) * np.sin(ra)
    return np.degrees(np.arcsin(sb))
npix = hp.nside2npix(32)
th, ph = hp.pix2ang(32, np.arange(npix))
pra, pdec = np.degrees(ph), 90 - np.degrees(th)
beta = ecl(pra, pdec)
cand = np.where(np.abs(beta) < 12)[0]
ev = hp.ang2vec(E.ra.values, E.dec.values, lonlat=True)
from scipy.spatial import cKDTree
tree = cKDTree(ev)
rows = []
W = 60
for p in cand:
    v = hp.pix2vec(32, p)
    idx = tree.query_ball_point(v, 2 * np.sin(np.radians(1.0) / 2))
    if not idx: continue
    sub = E.iloc[idx]
    nights = np.unique(sub.night.values)
    if len(nights) < 3: continue
    best, bstart = 0, 0
    for k, n0 in enumerate(nights):
        c = np.sum((nights >= n0) & (nights < n0 + W))
        if c > best: best, bstart = c, n0
    nwin = 0; k = 0   # number of disjoint windows with >=4 nights
    while k < len(nights):
        c = np.sum((nights >= nights[k]) & (nights < nights[k] + W))
        if c >= 4: nwin += 1; k = np.searchsorted(nights, nights[k] + W)
        else: k += 1
    rows.append((p, pra[p], pdec[p], beta[p], len(sub), len(nights), best, bstart, nwin, np.median(sub.depth95)))
T = pd.DataFrame(rows, columns='pix ra dec beta nexp nnights best60 start60 nwin4 depth'.split())
T.to_csv(f'{S}/tno/targets.csv', index=False)
print(len(cand), len(T)); print((T.best60 >= 4).sum(), (T.best60 >= 5).sum(), (T.best60 >= 8).sum())
print(T.sort_values('best60', ascending=False).head(25).to_string())
