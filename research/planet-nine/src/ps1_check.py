"""Precovery check of DECam tracks in Pan-STARRS1 DR2 (2010-2014). Fit the track, predict it (with Monte Carlo spread
from perturbed refits) over 2009.9-2014.9, download every PS1 object with at most 3 detections in a cone covering that
path (MAST catalog API), and count objects whose mean position lies at the prediction for their own mean epoch.
A real body as bright as r ~ 21.5 leaves short-lived PS1 objects on many nights; chance matches are estimated from the
cone's own density. Objects matched on 3 or more nights, well above chance, would be a precovery.
usage: ps1_check.py tracks.csv out.csv outdir_for_downloads"""
import sys, os, io, time, zlib; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd, requests
from scipy.optimize import least_squares
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'vet_deep.py')).read()
exec(src[:src.index('T = pd.read_csv(sys.argv[1])')], ns := {'__file__': os.path.abspath(__file__)})
predict, residuals, SOLAR, D, ob = ns['predict'], ns['residuals'], ns['SOLAR'], ns['D'], ns['ob']
URL = 'https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/mean.csv'
COLS = '[objID,raMean,decMean,epochMean,nDetections,gMeanPSFMag,rMeanPSFMag,iMeanPSFMag,zMeanPSFMag,yMeanPSFMag]'
T = pd.read_csv(sys.argv[1]); OUT = sys.argv[2]; DL = sys.argv[3]; os.makedirs(DL, exist_ok=True)
S = requests.Session(); res = []


def cone(ra, dec, rad, fn):
    if os.path.exists(fn): return pd.read_csv(fn)
    parts, page = [], 1
    while True:
        for k in range(4):
            try:
                r = S.get(URL, params={'ra': ra, 'dec': dec, 'radius': rad, 'nDetections.lte': 3, 'columns': COLS,
                                       'pagesize': 50000, 'page': page}, timeout=600)
                if r.status_code == 200: break
            except Exception:
                r = None
            time.sleep(10 * (k + 1))
        if r is None or r.status_code != 200: return None
        d = pd.read_csv(io.StringIO(r.text)) if r.text.strip() else pd.DataFrame()
        parts.append(d)
        if len(d) < 50000: break
        page += 1
    A = pd.concat(parts, ignore_index=True); A.to_csv(fn, index=False); return A


for t in T.itertuples():
    if t.dec < -30: continue
    o = pd.read_csv(f'{D}/pix/pix{t.pix:05d}.csv.gz'); o['id'] = o.id.astype(str); o = o.drop_duplicates('id').set_index('id')
    det = o.loc[t.ids.split(';')].reset_index().sort_values('mjd').reset_index(drop=True)
    X = np.array([float(v) for v in t.X.split(';')]); V = np.array([float(v) for v in t.V.split(';')])
    xs = np.r_[np.full(3, np.linalg.norm(X) * 1e-3), np.full(3, 0.05)]
    s = least_squares(residuals, np.r_[X, V], args=(det, t.t), x_scale=xs, method='trf', max_nfev=5000)
    p0 = s.x; sig = max(np.sqrt(np.mean(s.fun ** 2)), 0.1)
    vb = [det.loc[i, b + 'mag'] - SOLAR[b] for i in det.index for b in 'grizy' if det.loc[i, b + 'mag'] < 50]
    rmag = float(np.median(vb))
    rng = np.random.default_rng(zlib.crc32(t.ids.encode()))
    fits = []
    for _ in range(20):
        dd = det.copy(); dd['ra'] += rng.normal(0, sig, len(dd)) / 3600 / np.cos(np.radians(dd.dec)); dd['dec'] += rng.normal(0, sig, len(dd)) / 3600
        fits.append(least_squares(residuals, p0, args=(dd, t.t), x_scale=xs, method='trf', max_nfev=2000).x)
    grid = np.arange(55150, 56990, 5.0)
    pra, pde = predict(p0[:3], p0[3:], t.t, grid)
    c = ob.unit(pra, pde).mean(0); c /= np.linalg.norm(c)
    cra, cde = np.degrees(np.arctan2(c[1], c[0])) % 360, np.degrees(np.arcsin(c[2]))
    rad = float(np.degrees(np.arccos(np.clip(ob.unit(pra, pde) @ c, -1, 1))).max()) + 0.01
    if rad > 0.5:
        res.append(dict(pix=t.pix, ids=t.ids, r_mag=round(rmag, 2), note='path too long for one cone')); print(res[-1], flush=True); continue
    A = cone(round(cra, 5), round(cde, 5), round(rad, 4), f'{DL}/ps1_{zlib.crc32(t.ids.encode())}.csv')
    if A is None:
        res.append(dict(pix=t.pix, ids=t.ids, r_mag=round(rmag, 2), note='PS1 query failed')); print(res[-1], flush=True); continue
    A = A[A.epochMean.between(55150, 56990)]
    if not len(A):
        res.append(dict(pix=t.pix, ids=t.ids, r_mag=round(rmag, 2), note='no PS1 objects')); print(res[-1], flush=True); continue
    ra, de = predict(p0[:3], p0[3:], t.t, A.epochMean.values)
    P = np.array([predict(f[:3], f[3:], t.t, A.epochMean.values) for f in fits])
    unc = np.maximum(2.0, 3 * np.hypot((P[:, 0] - ra) * np.cos(np.radians(de)), P[:, 1] - de).std(0) * 3600)
    dist = 3600 * np.hypot((A.raMean.values - ra) * np.cos(np.radians(de)), A.decMean.values - de)
    good = unc < 20
    m = good & (dist < unc)
    nights = np.unique(np.floor(A.epochMean.values[m] - 0.5)).size
    chance = float((unc[good] ** 2).sum() / (rad * 3600) ** 2)      # each object lands within its own unc by chance
    M = A[m]
    res.append(dict(pix=t.pix, ids=t.ids, ra=round(t.ra, 4), dec=round(t.dec, 4), r_mag=round(rmag, 2), cone_deg=round(rad, 3),
                    ps1_objects=len(A), testable=int(good.sum()), median_unc=round(float(np.median(unc[good])), 1) if good.any() else np.nan,
                    matched=int(m.sum()), matched_nights=int(nights), chance_expected=round(chance, 2),
                    matched_rmag=';'.join(f'{x:.2f}' for x in M.rMeanPSFMag.values if x > 0)))
    print(res[-1], flush=True)
pd.DataFrame(res).to_csv(OUT, index=False)
