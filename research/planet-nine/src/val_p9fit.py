"""Check that vet_deep.py's Planet Nine-like orbit test accepts real Planet Nines: simulate reference-population
orbits observed on the epochs of a given track (with noise), then run the same free fit + constrained fit.
usage: val_p9fit.py final_real_tracks.csv pix n_orbits"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
from scipy.optimize import least_squares
import orbit as ob
import search_pixel as sp
sys.argv, args = sys.argv[:1], sys.argv[1:]
import importlib.util
spec = importlib.util.spec_from_file_location('vd', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'vet_deep.py'))
src = open(spec.origin).read().split("T = pd.read_csv(sys.argv[1])")[0]      # functions only
vd = {'__file__': spec.origin}; exec(src, vd)
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../data')
T = pd.read_csv(args[0]); t = T[T.pix == int(args[1])].iloc[0]; n = int(args[2])
o = pd.read_csv(f'{D}/pix/pix{t.pix:05d}.csv.gz'); mjd = np.sort(o[o.id.astype(str).isin(t.ids.split(';'))].mjd.values)
R = pd.read_csv(f'{D}/refpop/remaining.csv'); rng = np.random.default_rng(3); ok = 0
for _, row in R.sample(n, random_state=5).iterrows():
    X, V = sp.elements_to_state(row)
    ra, de = vd['predict'](X, V, 58270.5, mjd)
    det = pd.DataFrame(dict(mjd=mjd, ra=ra + rng.normal(0, 0.2, len(mjd)) / 3600 / np.cos(np.radians(de)), dec=de + rng.normal(0, 0.2, len(mjd)) / 3600))
    t0 = mjd[len(mjd) // 2]
    # start the free fit from a rough guess (distance only), as the search does
    Xg = X / np.linalg.norm(X) * np.linalg.norm(X) * rng.uniform(0.9, 1.1)
    Xs, Vs = sp.elements_to_state(row)
    s = least_squares(vd['residuals'], np.r_[Xg, 0.9 * Vs], args=(det, t0), x_scale=np.r_[np.full(3, np.linalg.norm(X) * 1e-3), np.full(3, 0.05)], method='trf', max_nfev=20000)
    bp = vd['p9_fit'](det, s.x[:3], t0, rng)
    a, e, i, q, Q = ob.elements(bp[1][:3], bp[1][3:])
    good = bp[3] < 1e-2 and bp[0] <= 0.30; ok += good
    print(f'true a {row.a:.0f} e {row.e:.2f} i {row.inc:.1f} V {row.V:.1f} | best constrained fit RMS {bp[0]:.2f}" a {a:.0f} e {e:.2f} i {i:.1f} viol {bp[3]:.3f} -> {"fits" if good else "REJECT"}')
print(f'accepted {ok} of {n} simulated Planet Nines')
