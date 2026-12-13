"""Calibrate ps1_check.py on a known distant body: count PS1 objects (<= 3 detections) that lie within 2" of the JPL
ephemeris at their own mean epoch, and the nights they fall on. The path is split into time segments that fit in
0.25-degree cones.
usage: ps1_known.py ephem.csv (mjd, ra, dec) dl_dir out.csv"""
import sys, os, io, time
import numpy as np, pandas as pd, requests
E = pd.read_csv(sys.argv[1]).sort_values('mjd').reset_index(drop=True); DL = sys.argv[2]; OUT = sys.argv[3]; os.makedirs(DL, exist_ok=True)
URL = 'https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/mean.csv'
COLS = '[objID,raMean,decMean,epochMean,nDetections,gMeanPSFMag,rMeanPSFMag,iMeanPSFMag,zMeanPSFMag,yMeanPSFMag]'
def unit(ra, dec):
    ra, dec = np.radians(ra), np.radians(dec); return np.c_[np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)]
U = unit(E.ra.values, E.dec.values); segs = []; i = 0
while i < len(E):
    j = i + 1
    while j <= len(E):
        c = U[i:j].mean(0); c /= np.linalg.norm(c)
        if np.degrees(np.arccos(np.clip(U[i:j] @ c, -1, 1))).max() > 0.24: break
        j += 1
    j -= 1; c = U[i:j].mean(0); c /= np.linalg.norm(c); segs.append((i, j, c)); i = j
print(len(segs), 'segments', flush=True)
S = requests.Session(); M = []
for k, (i, j, c) in enumerate(segs):
    ra, dec = np.degrees(np.arctan2(c[1], c[0])) % 360, np.degrees(np.arcsin(c[2]))
    fn = f'{DL}/seg{k:03d}.csv'
    if not os.path.exists(fn):
        r = None
        for t in range(4):
            try:
                r = S.get(URL, params={'ra': round(ra, 5), 'dec': round(dec, 5), 'radius': 0.25, 'nDetections.lte': 3, 'columns': COLS, 'pagesize': 50000}, timeout=600)
                if r.status_code == 200: break
            except Exception: r = None
            time.sleep(10 * (t + 1))
        if r is None or r.status_code != 200: print('segment', k, 'failed', flush=True); continue
        open(fn, 'w').write(r.text)
    A = pd.read_csv(fn)
    t0, t1 = E.mjd[i], E.mjd[min(j, len(E) - 1)]
    A = A[A.epochMean.between(t0, t1)]
    if not len(A): continue
    pra = np.interp(A.epochMean, E.mjd, E.ra); pde = np.interp(A.epochMean, E.mjd, E.dec)
    d = 3600 * np.hypot((A.raMean - pra) * np.cos(np.radians(pde)), A.decMean - pde)
    A = A.assign(dist=d.values); M.append(A[A.dist < 2])
    print(f'segment {k}: MJD {t0:.0f}-{t1:.0f}, {len(A)} objects, {int((A.dist < 2).sum())} within 2"', flush=True)
M = pd.concat(M, ignore_index=True) if M else pd.DataFrame(); M.to_csv(OUT, index=False)
print(f'matched objects {len(M)}, nights {np.unique(np.floor(M.epochMean - 0.5)).size if len(M) else 0}')
if len(M): print(M[['epochMean', 'nDetections', 'gMeanPSFMag', 'rMeanPSFMag', 'iMeanPSFMag', 'zMeanPSFMag', 'dist']].round(2).to_string())
