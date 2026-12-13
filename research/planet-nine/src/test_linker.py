import sys, time; sys.path.insert(0, '.')
import numpy as np, pandas as pd
import orbit as ob, linker as lk
from astropy.time import Time
rng = np.random.default_rng(5)
exp = pd.read_csv('../data/nsc_cand/exposures.csv')
mjds = np.sort(exp.mjd.values)
# synthetic body: 550 au, prograde-ish arbitrary velocity, placed near field centre in 2016
ra0, dec0 = 35.3, -49.5
X = 550 * ob.unit(ra0 + 0.1, dec0 - 0.05); V = np.array([0.15, -0.12, 0.05])  # au/yr (~1.0-1.9 km/s)
t0 = 57400.0
rows = []
for m in mjds:
    (ra, de), rho = ob.observe(X, V, Time(t0, format='mjd'), Time(m, format='mjd'))
    rows.append((m, ra[0] + rng.normal(0, 0.1) / 3600 / np.cos(np.radians(de[0])), de[0] + rng.normal(0, 0.1) / 3600, 1))
syn = pd.DataFrame(rows, columns=['mjd', 'ra', 'dec', 'true'])
syn = syn.groupby(np.floor(syn.mjd - 0.5)).first().reset_index(drop=True)   # one detection per night
# noise: 300 random detections per night over 1.5x0.9 deg
nights = np.unique(np.floor(mjds - 0.5))
noise = [(n + 0.6 + rng.uniform(0, 0.2), rng.uniform(34.6, 36.3), rng.uniform(-50, -49.1), 0) for n in nights for _ in range(300)]
det = pd.concat([syn, pd.DataFrame(noise, columns=['mjd', 'ra', 'dec', 'true'])], ignore_index=True)
det['night'] = np.floor(det.mjd - 0.5).astype(int)
print('detections', len(det), 'synthetic nights', len(syn))
t = time.time(); found = []
for d in np.arange(450, 660, 5.0):
    cl = lk.link(det, d, ra0, dec0, 57400.0)
    for idx in cl:
        found.append((d, len(idx), det.true.values[idx].sum()))
print(f'link scan {time.time()-t:.1f}s; clusters {len(found)}; with >=3 true: {sum(1 for f in found if f[2] >= 3)}; best:', sorted(found, key=lambda f: -f[2])[:3])
best = max(found, key=lambda f: f[2])
idx = np.where(det.true.values == 1)[0]
rms, Xf, Vf, tf, r = lk.fit_orbit(det, idx, 550.0)
print('fit to true detections: rms %.2f" dist %.1f au' % (rms, np.linalg.norm(Xf)))
