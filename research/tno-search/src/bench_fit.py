"""Compare fit_clip with and without warm start on real prefit-passing clusters from one DECam window.
usage: bench_fit.py center win nmax"""
import sys, os, time
import numpy as np, healpy as hp
c, win, nmax = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
os.environ['TNO_NSC_PIX'] = ','.join(str(p) for p in sorted({c} | {int(p) for p in hp.get_all_neighbours(32, c) if p >= 0})
                                     if str(p) in open('nsc_bulge_pix.txt').read().split(','))     # same patches the real run used
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import run_ztf_tno as rz, tlink as tl

D = rz.load()
rz.init(D, sorted(D.pix.unique()))
B = rz.block(c)
ra0, dec0 = hp.pix2ang(32, c, lonlat=True)
lam0, bet0 = tl.ecl_of(ra0, dec0)
w = B[(B.night >= win) & (B.night < win + rz.W)].reset_index(drop=True)
tref = win + rz.W / 2
print(len(w), 'detections in window', flush=True)
seen = {}
t = time.time()
for d in tl.d_grid(step40=rz.STEP40):
    for idx in tl.link_window(w, d, lam0, bet0, tref, min_nights=rz.MIN_N, dt_min=rz.DT_MIN, dt_max=rz.W,
                              tol_pos=rz.TOL_POS, tol_vel=rz.TOL_VEL):
        seen.setdefault(tuple(np.sort(idx).tolist()), []).append(d)
print(len(seen), 'clusters', f'{time.time() - t:.0f}s', flush=True)
cand = []
for kk in sorted(seen, key=len, reverse=True):
    d0 = float(np.median(seen[kk]))
    idx = tl.prefit(w, np.array(kk), d0, lam0, bet0, rz.MIN_N)
    if idx is not None:
        cand.append((idx, d0))
print(len(cand), 'pass prefit', flush=True)
import pickle
pickle.dump((cand, w), open(f'bench_cand_{c}_{win}.pkl', 'wb'))
th = [tuple(tl.thin(w, idx).tolist()) for idx, d0 in cand]
print(len(set(th)), 'unique thinned sets;', len({t for t in th}), flush=True)
nsets = [frozenset(t) for t in set(th)]
rng = np.random.default_rng(1)
sel = rng.choice(len(cand), min(nmax, len(cand)), replace=False)
res = {}
for warm in (False, True):
    t = time.time(); out = []
    for k in sel:
        idx, d0 = cand[k]
        f = tl.fit_clip(w, idx, d0, rz.RMS_MAX, rz.MIN_N, warm=warm)
        out.append(None if f is None else (round(f[0], 3), len(f[4])))
    res[warm] = out
    print('warm' if warm else 'cold', f'{time.time() - t:.1f}s', sum(o is not None for o in out), 'accepted', flush=True)
diff = [(a, b) for a, b in zip(res[False], res[True]) if (a is None) != (b is None)]
print('acceptance differs on', len(diff), diff[:10])
