"""Orbit plausibility for surviving real tracks: Planet Nine is bound. Report the unconstrained fit's elements and
the best fit among bound orbits (energy penalty); reject if no bound orbit fits within the 0.30" final RMS cut.
usage: vet_orbit.py final_real_tracks.csv"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
from scipy.optimize import least_squares
import orbit as ob, linker as lk
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../data')
YR = 365.25

def fit(det, X0, V0, t0, bound):
    mjd = det.mjd.values; E = lk.earth_interp(mjd); cosd = np.cos(np.radians(det.dec.values))
    def model(p):
        X, V = p[:3], p[3:]; dt = (mjd - t0) / YR
        r = ob.kepler_vec(np.repeat(X[None], len(mjd), 0), np.repeat(V[None], len(mjd), 0), dt)
        lt = np.linalg.norm(r - E, axis=1) / ob.C_AU_YR
        r = ob.kepler_vec(np.repeat(X[None], len(mjd), 0), np.repeat(V[None], len(mjd), 0), dt - lt)
        ra, de = ob.radec(r - E)
        res = np.r_[((ra - det.ra.values + 180) % 360 - 180) * cosd * 3600, (de - det.dec.values) * 3600]
        if bound:      # penalise v^2 above 0.98 v_esc^2
            ex = V @ V - 0.98 * 2 * ob.GM / np.linalg.norm(X)
            res = np.r_[res, 1e3 * max(ex, 0.0)]
        return res
    s = least_squares(model, np.r_[X0, V0], x_scale=np.r_[np.full(3, np.linalg.norm(X0) * 1e-3), np.full(3, 0.05)], method='trf', max_nfev=20000)
    n = len(mjd); r = s.fun[:2 * n]
    return np.sqrt(np.mean(r ** 2)), s.x[:3], s.x[3:]

T = pd.read_csv(sys.argv[1]); out = []
for k, t in T.iterrows():
    o = pd.read_csv(f'{D}/pix/pix{t.pix:05d}.csv.gz'); det = o[o.id.astype(str).isin(t.ids.split(';'))].sort_values('mjd')
    X = np.array([float(v) for v in t.X.split(';')]); V = np.array([float(v) for v in t.V.split(';')])
    rms0, X0, V0 = fit(det, X, V, t.t, False)
    a, e, i, q, Q = ob.elements(X0, V0)
    best = (rms0, X0, V0) if e < 1 else None
    if best is None:
        for f in (0.95, 0.8, 0.6, 0.4):                    # restart from slowed-down velocities
            vesc = np.sqrt(2 * ob.GM / np.linalg.norm(X)); V1 = V * min(1.0, f * vesc / np.linalg.norm(V))
            r1, X1, V1 = fit(det, X, V1, t.t, True)
            if best is None or r1 < best[0]:
                best = (r1, X1, V1)
    rb, Xb, Vb = best; ab, eb, ib, qb, Qb = ob.elements(Xb, Vb)
    out.append(dict(row=k, pix=t.pix, rms_free=round(rms0, 3), e_free=round(e, 2), i_free=round(i, 1), r_au=round(np.linalg.norm(X0), 0),
                    rms_bound=round(rb, 3), a_bound=round(ab, 0), e_bound=round(eb, 2), i_bound=round(ib, 1),
                    verdict='REJECT (no bound orbit fits)' if rb > 0.30 else 'bound orbit fits'))
res = pd.DataFrame(out); print(res.to_string(index=False)); res.to_csv(f'{D}/vet_orbit.csv', index=False)
