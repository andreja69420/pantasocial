"""Automated missing-nights test for the 4-night DECam tracks (data/final_real_tracks_n4.csv, nights == 4).
Same test as vet_deep.py step (2): fit the track's orbit, predict it at every other DECam exposure of 2012-2019 that
covered the path deeply (95% depth > predicted magnitude + 0.5), and count nights with an NSC one-night object at the
prediction. Two changes for speed and fairness: 12 perturbed fits instead of 40 for the prediction spread, and only
nights whose prediction lies inside the downloaded pixel count (a body that left the pixel cannot be looked up).
A track is rejected when a real body would be seen this rarely with P < 0.001.
usage: vet_n4.py tracks.csv out.csv [nproc] [pix,pix,...]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import zlib
import numpy as np, pandas as pd, healpy as hp
from multiprocessing import Pool
from scipy.optimize import least_squares
from scipy.stats import binom
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'vet_deep.py')).read()
exec(src[:src.index('T = pd.read_csv(sys.argv[1])')], ns := {'__file__': os.path.abspath(__file__)})
predict, residuals, SOLAR, A_EXP, D, ob = ns['predict'], ns['residuals'], ns['SOLAR'], ns['A_EXP'], ns['D'], ns['ob']
EXP = pd.read_csv(f'{D}/exposures_depth_all.csv')
EXP = EXP[(EXP.exptime >= 30) & (EXP['filter'].str[0].isin(list('grizY'))) & EXP.mjd.between(56200, 58900)].copy()
EXP['fov'] = EXP.instrument.map({'c4d': 1.0, 'k4m': 0.28, 'ksb': 0.5}).fillna(0.3)
EXP['b'] = EXP['filter'].str[0]
U = ob.unit(EXP.ra.values, EXP.dec.values)


def iter_pixel(d, pix, T):
    """Yields one verdict per track, so a caller can stop early."""
    f = f'{D}/pix/pix{pix:05d}.csv.gz'          # one download per pixel serves tracks from both veto runs (same NSC ids)
    if not os.path.exists(f): return
    o = pd.read_csv(f); o['id'] = o.id.astype(str); o = o.drop_duplicates('id')
    o['night'] = np.floor(o.mjd - 0.5).astype(int)
    byn = {n: g[['ra', 'dec']].values for n, g in o.groupby('night')}
    oi = o.set_index('id')
    sf = f'{D}/pix/pix{pix:05d}_static.txt'; dens = float(open(sf).read()) if os.path.exists(sf) else 0.0
    veto = 1.0 if str(d).rstrip('/').endswith('pix1') else 2.0
    p_night = A_EXP * np.exp(-dens * np.pi * (veto / 3600) ** 2)
    c = hp.pix2vec(32, pix); E0 = EXP[np.degrees(np.arccos(np.clip(U @ np.array(c), -1, 1))) < 3.0]
    for t in T.itertuples():
        rng = np.random.default_rng(zlib.crc32(t.ids.encode()))
        ids = t.ids.split(';')
        if not set(ids) <= set(oi.index):
            yield dict(pix=pix, ids=t.ids, deep_nights=-2, seen=-2, pval=np.nan); continue
        det = oi.loc[ids].reset_index().sort_values('mjd').reset_index(drop=True)
        X = np.array([float(v) for v in t.X.split(';')]); V = np.array([float(v) for v in t.V.split(';')])
        xs = np.r_[np.full(3, np.linalg.norm(X) * 1e-3), np.full(3, 0.05)]
        try:
            s = least_squares(residuals, np.r_[X, V], args=(det, t.t), x_scale=xs, method='trf', max_nfev=5000)
        except Exception:
            yield dict(pix=pix, ids=t.ids, deep_nights=-1, seen=-1, pval=np.nan); continue
        p0 = s.x; rms0 = np.sqrt(np.mean(s.fun ** 2))
        vb = [det.loc[i, b + 'mag'] - SOLAR[b] for i in det.index for b in 'grizy' if det.loc[i, b + 'mag'] < 50]
        rmag = float(np.median(vb)) if vb else 21.0
        E = E0.copy()
        E['pra'], E['pdec'] = predict(p0[:3], p0[3:], t.t, E.mjd.values)
        sep = np.degrees(np.arccos(np.clip(np.sum(ob.unit(E.ra.values, E.dec.values) * ob.unit(E.pra.values, E.pdec.values), axis=1), -1, 1)))
        E['pmag'] = rmag + E.b.map(SOLAR)
        E = E[(sep < 0.95 * E.fov) & (E.depth95 > E.pmag + 0.5)]
        E = E[hp.ang2pix(32, E.pra.values, E.pdec.values, lonlat=True) == pix]
        tn = set(np.floor(det.mjd - 0.5).astype(int))
        E = E.assign(night=np.floor(E.mjd - 0.5).astype(int)); M = E[~E.night.isin(tn)]
        k_extra = n_extra = 0
        if len(M):
            M = M.loc[M.groupby('night').apply(lambda g: (g.depth95 - g.pmag).idxmax(), include_groups=False).values]
            sig = max(rms0, 0.1); P = []
            for _ in range(12):
                dd = det.copy(); dd['ra'] += rng.normal(0, sig, len(dd)) / 3600 / np.cos(np.radians(dd.dec)); dd['dec'] += rng.normal(0, sig, len(dd)) / 3600
                sm = least_squares(residuals, p0, args=(dd, t.t), x_scale=xs, method='trf', max_nfev=2000)
                P.append(predict(sm.x[:3], sm.x[3:], t.t, M.mjd.values))
            P = np.array(P)
            spread = np.hypot((P[:, 0] - M.pra.values) * np.cos(np.radians(M.pdec.values)), P[:, 1] - M.pdec.values).std(0) * 3600
            unc = np.maximum(3.0, 3 * spread)
            for (nt, pra, pdec), u in zip(M[['night', 'pra', 'pdec']].itertuples(index=False), unc):
                if u >= 60: continue
                n_extra += 1
                xy = byn.get(nt)
                if xy is not None and len(xy):
                    dist = np.hypot((xy[:, 0] - pra) * np.cos(np.radians(pdec)), xy[:, 1] - pdec) * 3600
                    k_extra += int(dist.min() < u)
        k, n = len(tn) + k_extra, len(tn) + n_extra
        yield (dict(pix=pix, ids=t.ids, ra=t.ra, dec=t.dec, r=round(t.r, 1), rms=round(t.rms, 3), mag=round(rmag, 2),
                        deep_nights=n, seen=k, p_night=round(p_night, 3), pval=float(binom.cdf(k, n, p_night))))


def one_pixel(args):
    (d, pix), T = args
    return list(iter_pixel(d, pix, T))


if __name__ == '__main__':
    T = pd.read_csv(sys.argv[1]); T = T[T.nights == 4]; OUT = sys.argv[2]; NP = int(sys.argv[3]) if len(sys.argv) > 3 else 4
    if len(sys.argv) > 4: T = T[T.pix.isin([int(x) for x in sys.argv[4].split(',')])]
    groups = list(T.groupby(['dir', 'pix']))
    groups.sort(key=lambda g: -len(g[1]))
    res = []
    with Pool(NP) as pool:
        for k, r in enumerate(pool.imap_unordered(one_pixel, groups)):
            res.extend(r)
            if k % 25 == 0: print(f'{k + 1}/{len(groups)} pixels, {len(res)} tracks', flush=True)
    R = pd.DataFrame(res); R['reject'] = R.pval < 1e-3; R.to_csv(OUT, index=False)
    print(f'tracks {len(R)}; rejected by missing nights {int(R.reject.sum())}; survive {int((~R.reject).sum())}')
    print(R.deep_nights.describe().round(1).to_string())
