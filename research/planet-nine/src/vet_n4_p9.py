"""Planet Nine-like orbit test for 4-night DECam tracks that survive vet_n4.py (same constraints as vet_deep.p9_fit:
a 250-1500 au, e <= 0.7, i <= 40 deg, RMS <= 0.30"). Tries the free fit, then a constrained fit started from it, then
up to N random prograde starts, stopping at the first fit that passes.
usage: vet_n4_p9.py vet_n4.csv out.csv [nproc] [n_random]
       vet_n4_p9.py --validate n_orbits [n_random]   (simulated reference Planet Nines on real 4-night epochs)"""
import sys, os, zlib; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
from multiprocessing import Pool
from scipy.optimize import least_squares
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'vet_deep.py')).read()
exec(src[:src.index('T = pd.read_csv(sys.argv[1])')], ns := {'__file__': os.path.abspath(__file__)})
predict, residuals, p9_penalty, RM, D, ob = ns['predict'], ns['residuals'], ns['p9_penalty'], ns['RM'], ns['D'], ns['ob']
NR = 20


def fits(p, det, t0):
    rms = np.sqrt(np.mean(residuals(p, det, t0) ** 2)); pen = np.abs(p9_penalty(p)).sum()
    return rms <= 0.30 and pen < 1e-2, rms, pen


def p9_test(det, X, V, t0, rng, nr):
    xs = np.r_[np.full(3, np.linalg.norm(X) * 1e-3), np.full(3, 0.05)]
    s = least_squares(residuals, np.r_[X, V], args=(det, t0), x_scale=xs, method='trf', max_nfev=5000)
    ok, rms, pen = fits(s.x, det, t0)
    if ok: return True, rms, 0
    c = least_squares(lambda p: np.r_[residuals(p, det, t0), p9_penalty(p)], s.x, x_scale=xs, method='trf', max_nfev=3000)
    ok, rms, pen = fits(c.x, det, t0); best = rms + 10 * pen
    if ok: return True, rms, 1
    zhat = RM.T @ np.array([0, 0, 1.0]); X = s.x[:3]
    for k in range(nr):
        d = rng.uniform(0.7, 1.4) * np.linalg.norm(X); X0 = X / np.linalg.norm(X) * d
        tdir = np.cross(zhat, X0); tdir /= np.linalg.norm(tdir); rdir = X0 / d
        th, ph = np.radians(rng.uniform(-35, 35)), np.radians(rng.uniform(-20, 20))
        V0 = 2 * np.pi / np.sqrt(d) * rng.uniform(0.6, 1.3) * (np.cos(th) * (np.cos(ph) * tdir + np.sin(ph) * np.cross(rdir, tdir)) + np.sin(th) * rdir)
        c = least_squares(lambda p: np.r_[residuals(p, det, t0), p9_penalty(p)], np.r_[X0, V0],
                          x_scale=np.r_[np.full(3, d * 1e-3), np.full(3, 0.05)], method='trf', max_nfev=3000)
        ok, rms, pen = fits(c.x, det, t0)
        if ok: return True, rms, k + 2
        best = min(best, rms + 10 * pen)
    return False, best, nr + 2


def one_pixel(args):
    pix, T, tracks, nr = args
    o = pd.read_csv(f'{D}/pix/pix{pix:05d}.csv.gz'); o['id'] = o.id.astype(str); o = o.drop_duplicates('id').set_index('id')
    out = []
    for r in T.itertuples():
        t = tracks.loc[r.ids]
        det = o.loc[r.ids.split(';')].reset_index().sort_values('mjd').reset_index(drop=True)
        X = np.array([float(v) for v in t.X.split(';')]); V = np.array([float(v) for v in t.V.split(';')])
        rng = np.random.default_rng(zlib.crc32(r.ids.encode()))
        try:
            ok, rms, k = p9_test(det, X, V, t.t, rng, nr)
        except Exception:
            ok, rms, k = True, np.nan, -1          # cannot test: keep the track (conservative)
        out.append(dict(pix=pix, ids=r.ids, p9_like=ok, p9_score=round(float(rms), 3), starts=k))
    return out


if __name__ == '__main__':
    if sys.argv[1] == '--validate':
        n = int(sys.argv[2]); nr = int(sys.argv[3]) if len(sys.argv) > 3 else NR
        sys.argv = sys.argv[:1]; import search_pixel as sp
        R = pd.read_csv(f'{D}/refpop/remaining.csv'); T = pd.read_csv(f'{D}/final_real_tracks_n4.csv'); T = T[T.nights == 4]
        rng = np.random.default_rng(11); ok = 0; ks = []
        for j, (_, row) in enumerate(R.sample(n, random_state=7).iterrows()):
            t = T.iloc[rng.integers(len(T))]
            o = pd.read_csv(f'{D}/pix/pix{t.pix:05d}.csv.gz') if os.path.exists(f'{D}/pix/pix{t.pix:05d}.csv.gz') else None
            if o is None: continue
            mjd = np.sort(o[o.id.astype(str).isin(t.ids.split(';'))].mjd.values)
            if len(mjd) < 4: continue
            X, V = sp.elements_to_state(row)
            ra, de = predict(X, V, 58270.5, mjd)
            det = pd.DataFrame(dict(mjd=mjd, ra=ra + rng.normal(0, 0.2, len(mjd)) / 3600 / np.cos(np.radians(de)), dec=de + rng.normal(0, 0.2, len(mjd)) / 3600))
            Xg = X * rng.uniform(0.9, 1.1); g, rms, k = p9_test(det, Xg, 0.9 * V, 58270.5, rng, nr)
            ok += g; ks.append(k)
            print(f'{j}: a {row.a:.0f} e {row.e:.2f} i {row.inc:.1f} V {row.V:.1f} -> {"fits" if g else "REJECT"} (rms {rms:.2f}, starts {k})', flush=True)
        print(f'validation: {ok} of {len(ks)} simulated Planet Nines pass')
        sys.exit()
    V4 = pd.read_csv(sys.argv[1]); OUT = sys.argv[2]; NP = int(sys.argv[3]) if len(sys.argv) > 3 else 4
    nr = int(sys.argv[4]) if len(sys.argv) > 4 else NR
    tracks = pd.read_csv(f'{D}/final_real_tracks_n4.csv').drop_duplicates('ids').set_index('ids')
    S = V4[~V4.reject & (V4.deep_nights >= 0)]
    groups = [(p, g, tracks.loc[g.ids], nr) for p, g in S.groupby('pix')]
    groups.sort(key=lambda g: -len(g[1]))
    res = []
    with Pool(NP) as pool:
        for k, r in enumerate(pool.imap_unordered(one_pixel, groups)):
            res.extend(r)
            if k % 25 == 0: print(f'{k + 1}/{len(groups)} pixels, {len(res)} tracks', flush=True)
    R = pd.DataFrame(res); R.to_csv(OUT, index=False)
    print(f'tracks {len(R)}; Planet Nine-like {int(R.p9_like.sum())}; rejected {int((~R.p9_like).sum())}')
