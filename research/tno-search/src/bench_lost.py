"""Candidates the full orbit fit accepts but the line screen rejects: what are their orbits, and does a wider distance
range in the screen keep the plausible ones?  usage: bench_lost.py cand.pkl center nfit"""
import sys, os, pickle
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, healpy as hp, pandas as pd
import tlink as tl, orbit as ob
cand, w = pickle.load(open(sys.argv[1], 'rb')); c = int(sys.argv[2]); nfit = int(sys.argv[3])
ra0, dec0 = hp.pix2ang(32, c, lonlat=True); lam0, bet0 = tl.ecl_of(ra0, dec0)
uniq = {}
for idx, d0 in cand:
    uniq.setdefault(tuple(tl.thin(w, idx).tolist()), d0)
keys = list(uniq)
rng = np.random.default_rng(2)
sel = rng.choice(len(keys), min(nfit, len(keys)), replace=False)
rows = []
for i in sel:
    k = keys[i]; d0 = uniq[k]
    f = tl.fit_clip(w, np.array(k), d0, 0.35, 4)
    if f is None:
        continue
    rms, X, V, t0, idx2, rr = f
    r = np.linalg.norm(X); en = (V ** 2).sum() / 2 - ob.GM / r
    vr = X @ V / r                      # au/yr
    el = ob.elements(X, V)
    rows.append(dict(i=i, n=len(k), n_fit=len(idx2), nights=w.night.values[idx2].__len__(), d0=d0, r=r, vr=vr,
                     a=el[0], e=el[1], inc=el[2], bound=en < 0, inrange=20 < r < 160,
                     s6=tl.screen_line(w, idx2, d0, lam0, bet0, 4, span=0.06),
                     s_fit=tl.screen_line(w, idx2, r, lam0, bet0, 4, span=0.02),
                     s25=tl.screen_line(w, idx2, d0, lam0, bet0, 4, span=0.25)))
R = pd.DataFrame(rows)
pd.set_option('display.width', 220)
print(len(sel), 'fitted,', len(R), 'accepted;', int((R.bound & R.inrange).sum()), 'pass the r/bound filter')
P = R[R.bound & R.inrange]
print('of those: screen +-6% fails', int(P.s6.isna().sum()), '; at fitted r fails', int(P.s_fit.isna().sum()),
      '; +-25% fails', int(P.s25.isna().sum()))
print(P.round(2).to_string())
