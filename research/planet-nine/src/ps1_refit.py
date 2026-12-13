"""Do a track's PS1 matches (ps1_check.py) belong to one orbit with its DECam detections? Greedy refit (tracks with matches on >= 2 nights): add matched PS1
objects one at a time (best first) and keep each only if the joint fit stays within RMS 0.30" and every residual
within 0.6". Control: the same procedure on a copy of the predicted path shifted 30" east, where matches are chance.
usage: ps1_refit.py tracks.csv ps1_check.csv dl_dir out.csv"""
import sys, os, zlib; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
from scipy.optimize import least_squares
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'vet_deep.py')).read()
exec(src[:src.index('T = pd.read_csv(sys.argv[1])')], ns := {'__file__': os.path.abspath(__file__)})
predict, residuals, D = ns['predict'], ns['residuals'], ns['D']
T = pd.read_csv(sys.argv[1]).set_index('ids'); C = pd.read_csv(sys.argv[2]); DL = sys.argv[3]; OUT = sys.argv[4]
C = C[C.get('matched_nights', pd.Series(0, index=C.index)).fillna(0) >= 2]
res = []


def greedy(det, p0, t0, cand, xs):
    p = p0.copy(); kept = []
    for c in cand.itertuples():
        trial = pd.concat([det, pd.DataFrame(dict(mjd=[c.epochMean], ra=[c.raMean], dec=[c.decMean]))], ignore_index=True)
        s = least_squares(residuals, p, args=(trial, t0), x_scale=xs, method='trf', max_nfev=3000)
        r = s.fun.reshape(2, -1); rr = np.hypot(r[0], r[1])
        if np.sqrt(np.mean(s.fun ** 2)) <= 0.30 and rr.max() <= 0.6:
            det, p = trial, s.x; kept.append(c.epochMean)
    return kept, p


for c in C.itertuples():
    t = T.loc[c.ids]
    o = pd.read_csv(f'{D}/pix/pix{t.pix:05d}.csv.gz'); o['id'] = o.id.astype(str); o = o.drop_duplicates('id').set_index('id')
    det = o.loc[c.ids.split(';')].reset_index().sort_values('mjd').reset_index(drop=True)[['mjd', 'ra', 'dec']]
    X = np.array([float(v) for v in t.X.split(';')]); V = np.array([float(v) for v in t.V.split(';')])
    xs = np.r_[np.full(3, np.linalg.norm(X) * 1e-3), np.full(3, 0.05)]
    s = least_squares(residuals, np.r_[X, V], args=(det, t.t), x_scale=xs, method='trf', max_nfev=5000); p0 = s.x
    rng = np.random.default_rng(zlib.crc32(c.ids.encode())); sig = max(np.sqrt(np.mean(s.fun ** 2)), 0.1); fits = []
    for _ in range(20):
        dd = det.copy(); dd['ra'] += rng.normal(0, sig, len(dd)) / 3600 / np.cos(np.radians(dd.dec)); dd['dec'] += rng.normal(0, sig, len(dd)) / 3600
        fits.append(least_squares(residuals, p0, args=(dd, t.t), x_scale=xs, method='trf', max_nfev=2000).x)
    A = pd.read_csv(f'{DL}/ps1_{zlib.crc32(c.ids.encode())}.csv'); A = A[A.epochMean.between(55150, 56990)]
    ra, de = predict(p0[:3], p0[3:], t.t, A.epochMean.values)
    P = np.array([predict(f[:3], f[3:], t.t, A.epochMean.values) for f in fits])
    unc = np.maximum(2.0, 3 * np.hypot((P[:, 0] - ra) * np.cos(np.radians(de)), P[:, 1] - de).std(0) * 3600)
    out = dict(pix=t.pix, ids=c.ids)
    for name, shift in (('real', 0.0), ('control', 30.0)):
        rr = ra + shift / 3600 / np.cos(np.radians(de))
        dist = 3600 * np.hypot((A.raMean.values - rr) * np.cos(np.radians(de)), A.decMean.values - de)
        m = (unc < 20) & (dist < unc)
        cand = A[m].assign(q=dist[m] / unc[m]).sort_values('q')
        if name == 'control':     # shift the candidates back onto the real path so the same orbit can absorb them
            cand = cand.assign(raMean=cand.raMean - shift / 3600 / np.cos(np.radians(cand.decMean)))
        kept, _ = greedy(det, p0, t.t, cand, xs)
        out[f'{name}_matched'] = len(cand); out[f'{name}_kept'] = len(kept)
        out[f'{name}_kept_nights'] = int(np.unique(np.floor(np.array(kept) - 0.5)).size) if kept else 0
    res.append(out); print(out, flush=True)
pd.DataFrame(res).to_csv(OUT, index=False)
