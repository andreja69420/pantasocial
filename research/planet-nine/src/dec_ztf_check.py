"""Check DECam tracks against ZTF public alerts. Fit the DECam detections, predict the orbit (with Monte Carlo spread
from perturbed refits) at every usable public ZTF image of the same pixel (data/ztf, from ztf_prep.py), and count
nights with an ALeRCE one-night alert object at the prediction. A real body gives an alert in a clean public image
37.5% of the time when it is >= 0.5 mag brighter than the image limit (Quaoar calibration).
usage: dec_ztf_check.py tracks.csv out.csv     (tracks: pix, ids, X, V, t as in final_real_tracks_n4.csv)"""
import sys, os, zlib; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd, healpy as hp
from scipy.optimize import least_squares
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'vet_deep.py')).read()
exec(src[:src.index('T = pd.read_csv(sys.argv[1])')], ns := {'__file__': os.path.abspath(__file__)})
predict, residuals, SOLAR, D = ns['predict'], ns['residuals'], ns['SOLAR'], ns['D']
ZOFF = {'g': 0.79, 'r': -0.02, 'i': -0.39}        # ZTF magpsf - V for a solar-coloured body (Quaoar)
V_R = 0.17                                        # V - r(DECam) for solar colours
AV = 0.375; UNC_MAX = 30.0
T = pd.read_csv(sys.argv[1]); OUT = sys.argv[2]; res = []
for t in T.itertuples():
    zb = f'{D}/ztf/pix{t.pix:05d}'
    if not os.path.exists(zb + '_exp.csv'): continue
    E = pd.read_csv(zb + '_exp.csv'); A = pd.read_csv(zb + '.csv.gz')
    if not len(E): continue
    o = pd.read_csv(f'{D}/pix/pix{t.pix:05d}.csv.gz'); o['id'] = o.id.astype(str); o = o.drop_duplicates('id').set_index('id')
    det = o.loc[t.ids.split(';')].reset_index().sort_values('mjd').reset_index(drop=True)
    X = np.array([float(v) for v in t.X.split(';')]); V = np.array([float(v) for v in t.V.split(';')])
    xs = np.r_[np.full(3, np.linalg.norm(X) * 1e-3), np.full(3, 0.05)]
    s = least_squares(residuals, np.r_[X, V], args=(det, t.t), x_scale=xs, method='trf', max_nfev=5000)
    p0 = s.x; sig = max(np.sqrt(np.mean(s.fun ** 2)), 0.1)
    vb = [det.loc[i, b + 'mag'] - SOLAR[b] for i in det.index for b in 'grizy' if det.loc[i, b + 'mag'] < 50]
    Vmag = float(np.median(vb)) + V_R
    ra, de = predict(p0[:3], p0[3:], t.t, E.mjd.values); E['pra'], E['pdec'] = ra, de
    sep = np.degrees(np.arccos(np.clip(np.sin(np.radians(de)) * np.sin(np.radians(E.dec)) + np.cos(np.radians(de)) * np.cos(np.radians(E.dec)) * np.cos(np.radians(ra - E.ra)), -1, 1)))
    E['mag'] = Vmag + E['filter'].map(ZOFF).fillna(0)
    E = E[(sep < 0.43) & (E.depth95 + 0.2 - E.mag >= 0.5) & (hp.ang2pix(32, ra, de, lonlat=True) == t.pix)].copy()
    rng = np.random.default_rng(zlib.crc32(t.ids.encode()))
    if len(E):
        P = []
        for _ in range(20):
            dd = det.copy(); dd['ra'] += rng.normal(0, sig, len(dd)) / 3600 / np.cos(np.radians(dd.dec)); dd['dec'] += rng.normal(0, sig, len(dd)) / 3600
            sm = least_squares(residuals, p0, args=(dd, t.t), x_scale=xs, method='trf', max_nfev=2000)
            P.append(predict(sm.x[:3], sm.x[3:], t.t, E.mjd.values))
        P = np.array(P)
        E['unc'] = np.maximum(3.0, 3 * np.hypot((P[:, 0] - E.pra.values) * np.cos(np.radians(E.pdec.values)), P[:, 1] - E.pdec.values).std(0) * 3600)
        E = E[E.unc < UNC_MAX]
    E['night'] = np.floor(E.mjd - 0.5).astype(int) if len(E) else []
    A['night'] = np.floor(A.mjd - 0.5).astype(int)
    G = E.groupby('night').agg(n=('mjd', 'size'), pra=('pra', 'mean'), pdec=('pdec', 'mean'), unc=('unc', 'max')) if len(E) else pd.DataFrame(columns=['n', 'pra', 'pdec', 'unc'])
    hits = []
    for nt, g in G.iterrows():
        a = A[A.night == nt]
        dist = 3600 * np.hypot((a.ra - g.pra) * np.cos(np.radians(g.pdec)), a.dec - g.pdec)
        hits.append(bool((dist < g.unc).any()))
    G['hit'] = hits; G['p'] = 1 - (1 - AV) ** G.n.astype(float)
    n_exp, n_obs = float(G.p.sum()), int(G.hit.sum())
    sims = (rng.random((20000, len(G))) < G.p.values).sum(1) if len(G) else np.zeros(1)
    res.append(dict(pix=t.pix, ids=t.ids, ra=round(t.ra, 4), dec=round(t.dec, 4), V=round(Vmag, 2), ztf_nights=len(G),
                    median_unc=round(float(G.unc.median()), 1) if len(G) else np.nan, expected=round(n_exp, 1), observed=n_obs,
                    p_this_few=float((sims <= n_obs).mean())))
    print(res[-1], flush=True)
pd.DataFrame(res).to_csv(OUT, index=False)
