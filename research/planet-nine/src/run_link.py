"""Run the linker over a 1/d grid in parallel, fit orbits to clusters, report survivors.
usage: run_link.py detections.csv out_prefix dmin dmax ra0 dec0 [min_nights] [rms_max]"""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
from multiprocessing import Pool
import linker as lk
f, out, dmin, dmax, ra0, dec0 = sys.argv[1], sys.argv[2], *map(float, sys.argv[3:7])
min_nights = int(sys.argv[7]) if len(sys.argv) > 7 else 4
rms_max = float(sys.argv[8]) if len(sys.argv) > 8 else 0.6
det = pd.read_csv(f)
if 'night' not in det: det['night'] = np.floor(det.mjd - 0.5).astype(int)
det = det.reset_index(drop=True)
tref = float(np.median(det.mjd))
grid = 1.0 / np.arange(1 / dmin, 1 / dmax, -2.5e-5)
def work(d):
    return d, [tuple(c) for c in lk.link(det, d, ra0, dec0, tref, min_nights=min_nights)]
t0 = time.time()
with Pool(4) as p:
    res = p.map(work, grid, chunksize=2)
seen = {}
for d, cls in res:
    for c in cls:
        if c not in seen: seen[c] = d
print(f'{len(det)} detections, {len(grid)} distances, {len(seen)} unique clusters in {time.time()-t0:.0f}s', flush=True)
def fit(item):
    c, d = item
    try:
        rms, X, V, t, r = lk.fit_orbit(det, np.array(c), d)
        return c, d, rms, np.linalg.norm(X), X, V, t
    except Exception as e:
        return c, d, np.inf, 0, None, None, None
items = sorted(seen.items(), key=lambda kv: -len(kv[0]))
with Pool(4) as p:
    fits = p.map(fit, items, chunksize=8)
good = [g for g in fits if g[2] < rms_max]
print(f'orbit fits done {time.time()-t0:.0f}s; clusters with rms<{rms_max}": {len(good)}', flush=True)
rows = []
for c, d, rms, r, X, V, t in sorted(good, key=lambda g: -len(g[0])):
    sub = det.iloc[list(c)]
    rows.append(dict(n=len(c), nights=sub.night.nunique(), span_d=sub.mjd.max() - sub.mjd.min(), rms=rms, r_fit=r, d_trial=d,
                     ids=';'.join(map(str, sub.id.values)) if 'id' in sub else '', ra=sub.ra.mean(), dec=sub.dec.mean(),
                     X=';'.join(f'{v:.6f}' for v in X), V=';'.join(f'{v:.6f}' for v in V), t=t))
pd.DataFrame(rows).to_csv(out + '_tracks.csv', index=False)
print(pd.DataFrame(rows).drop(columns=['ids', 'X', 'V']).head(30).to_string())
