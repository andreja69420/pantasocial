"""Test a tighter pre-screen on saved candidates: straight line in the shifted frame, distance free within +-10%,
clipping to TOL arcsec. Every candidate the full orbit fit accepts must pass it.
usage: bench_screen.py cand.pkl center nfit tol"""
import sys, os, time, pickle
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, healpy as hp
os.environ.setdefault('TNO_SRC', 'nsc')
import tlink as tl, linker as lk
cand, w = pickle.load(open(sys.argv[1], 'rb')); c = int(sys.argv[2]); nfit = int(sys.argv[3]); TOL = float(sys.argv[4])
ra0, dec0 = hp.pix2ang(32, c, lonlat=True); lam0, bet0 = tl.ecl_of(ra0, dec0)
RMS, MINN = float(os.environ.get('TNO_RMS', 0.35)), 4
uniq = {}
for idx, d0 in cand:
    uniq.setdefault(tuple(tl.thin(w, idx).tolist()), d0)
keys = list(uniq)
print(len(cand), 'candidates,', len(keys), 'unique thinned sets', flush=True)


def screen(idx, d0, tol):
    idx = np.array(idx); sub = w.iloc[idx]; nights = sub.night.values
    best = None
    for d in d0 * (1 + 0.02 * np.arange(-5, 6)):
        hra, hdec, te = lk.helio_shift(sub.mjd.values, sub.ra.values, sub.dec.values, d)
        x, y = tl.tangent_ecl(hra, hdec, lam0, bet0)
        t = (te - te.mean()) / tl.YR
        keep = np.ones(len(idx), bool)
        while keep.sum() >= 3:
            A = np.c_[np.ones(keep.sum()), t[keep]]
            cx = np.linalg.lstsq(A, x[keep], rcond=None)[0]; cy = np.linalg.lstsq(A, y[keep], rcond=None)[0]
            rr = np.hypot(x - (cx[0] + cx[1] * t), y - (cy[0] + cy[1] * t))
            rk = np.where(keep, rr, -1)
            if rk.max() <= tol:
                break
            keep[np.argmax(rk)] = False
        if keep.sum() >= 3 and len(np.unique(nights[keep])) >= MINN:
            m = rr[keep].max()
            if best is None or m < best:
                best = m
    return best


t = time.time()
sc = [screen(k, uniq[k], TOL) for k in keys]
npass = sum(s is not None for s in sc)
print(f'screen tol {TOL}": {npass} of {len(keys)} pass, {time.time() - t:.0f}s', flush=True)
rng = np.random.default_rng(2)
sel = rng.choice(len(keys), min(nfit, len(keys)), replace=False)
t = time.time(); acc = []
for i in sel:
    f = tl.fit_clip(w, np.array(keys[i]), uniq[keys[i]], RMS, MINN)
    if f is not None:
        acc.append(i)
print(f'full fit on {len(sel)} sampled: {len(acc)} accepted, {time.time() - t:.0f}s', flush=True)
lost = [i for i in acc if sc[i] is None]
print('accepted but failing the screen:', len(lost), [keys[i] for i in lost][:5])
print('screen values of accepted:', sorted(round(sc[i], 2) for i in acc if sc[i] is not None))
