"""Deeper tests for a real track that survives the automated vetting.
(1) Planet Nine-like orbit: best fit with a in 250-1500 au, e <= 0.7, i <= 40 deg (many random prograde starts).
(2) Missing nights: predict the best-fit orbit at every DECam exposure of 2012-2019 that covered the path deeply
    (95% depth > predicted magnitude + 0.5) on nights not in the track, with Monte Carlo prediction uncertainty,
    and look for any NSC one-night object (static-flagged or not) near the prediction.
usage: vet_deep.py final_real_tracks.csv pix [pix ...]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
from scipy.optimize import least_squares
from scipy.stats import binom
import orbit as ob, linker as lk
A_EXP = 0.769     # measured share of covering exposures that hold an NSC measurement of a point source (cal_stars.py)
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../data'); YR = 365.25
SOLAR = {'g': 0.44, 'r': 0.0, 'i': -0.12, 'z': -0.17, 'y': -0.2, 'Y': -0.2}   # band - r for solar colours (vet_phot)
EPS = np.radians(23.4392911)
RM = np.array([[1, 0, 0], [0, np.cos(EPS), np.sin(EPS)], [0, -np.sin(EPS), np.cos(EPS)]])

def predict(X, V, t0, mjd):
    E = lk.earth_interp(mjd); dt = (mjd - t0) / YR
    r = ob.kepler_vec(np.repeat(X[None], len(mjd), 0), np.repeat(V[None], len(mjd), 0), dt)
    lt = np.linalg.norm(r - E, axis=1) / ob.C_AU_YR
    r = ob.kepler_vec(np.repeat(X[None], len(mjd), 0), np.repeat(V[None], len(mjd), 0), dt - lt)
    return ob.radec(r - E)

def residuals(p, det, t0):
    ra, de = predict(p[:3], p[3:], t0, det.mjd.values)
    cosd = np.cos(np.radians(det.dec.values))
    return np.r_[((ra - det.ra.values + 180) % 360 - 180) * cosd * 3600, (de - det.dec.values) * 3600]

def p9_penalty(p):
    X, V = p[:3], p[3:]
    eps_ = V @ V / 2 - ob.GM / np.linalg.norm(X)
    if eps_ >= 0: return np.array([1e3 * (1 + eps_), 0, 0])
    a = -ob.GM / (2 * eps_)
    h = np.cross(RM @ X, RM @ V); e = np.sqrt(max(0.0, 1 - (h @ h) / (ob.GM * a))); ci = h[2] / np.linalg.norm(h)
    return 1e2 * np.array([max(0, 250 - a) / 50 + max(0, a - 1500) / 300, max(0, e - 0.7), max(0, np.cos(np.radians(40)) - ci)])

def p9_fit(det, X, t0, rng, n=60):
    best = None; zhat = RM.T @ np.array([0, 0, 1.0])
    for _ in range(n):
        d = rng.uniform(0.7, 1.4) * np.linalg.norm(X); X0 = X / np.linalg.norm(X) * d
        tdir = np.cross(zhat, X0); tdir /= np.linalg.norm(tdir); rdir = X0 / d
        th, ph = np.radians(rng.uniform(-35, 35)), np.radians(rng.uniform(-20, 20))
        V0 = 2 * np.pi / np.sqrt(d) * rng.uniform(0.6, 1.3) * (np.cos(th) * (np.cos(ph) * tdir + np.sin(ph) * np.cross(rdir, tdir)) + np.sin(th) * rdir)
        s = least_squares(lambda p: np.r_[residuals(p, det, t0), p9_penalty(p)], np.r_[X0, V0],
                          x_scale=np.r_[np.full(3, d * 1e-3), np.full(3, 0.05)], method='trf', max_nfev=3000)
        rms = np.sqrt(np.mean(residuals(s.x, det, t0) ** 2)); pen = np.abs(p9_penalty(s.x)).sum()
        score = rms + 10 * pen
        if best is None or score < best[2]: best = (rms, s.x, score, pen)
    return best

T = pd.read_csv(sys.argv[1]); want = [int(x) for x in sys.argv[2:]] or list(T.pix); summary = []
EXP = pd.read_csv(f'{D}/exposures_depth_all.csv')
EXP = EXP[(EXP.exptime >= 30) & (EXP['filter'].str[0].isin(list('grizY')))].copy()
EXP['fov'] = EXP.instrument.map({'c4d': 1.0, 'k4m': 0.28, 'ksb': 0.5}).fillna(0.3)
for _, t in T[T.pix.isin(want)].iterrows():
    rng = np.random.default_rng(int(t.pix))
    o = pd.read_csv(f'{D}/pix/pix{t.pix:05d}.csv.gz'); o['id'] = o.id.astype(str)
    det = o[o.id.isin(t.ids.split(';'))].sort_values('mjd').reset_index(drop=True)
    X = np.array([float(v) for v in t.X.split(';')]); V = np.array([float(v) for v in t.V.split(';')])
    s = least_squares(residuals, np.r_[X, V], args=(det, t.t), x_scale=np.r_[np.full(3, np.linalg.norm(X) * 1e-3), np.full(3, 0.05)], method='trf', max_nfev=20000)
    rms0 = np.sqrt(np.mean(s.fun ** 2)); p0 = s.x
    print(f'pix {t.pix}: RA {t.ra:.4f} Dec {t.dec:.4f}; free fit RMS {rms0:.3f}" at r = {np.linalg.norm(p0[:3]):.0f} au')
    vb = []
    for _, d in det.iterrows():
        for b in 'grizy':
            m = d[b + 'mag']
            if m < 50: vb.append(m - SOLAR[b])
    rmag = float(np.median(vb)); print(f'  detections (solar-colour r-equivalent): median {rmag:.2f}, range {min(vb):.2f}-{max(vb):.2f}')
    show = det[['mjd', 'gmag', 'rmag', 'imag', 'zmag', 'ymag', 'fwhm', 'class_star']].copy()
    for b in 'grizy': show[b + 'mag'] = show[b + 'mag'].where(show[b + 'mag'] < 50)
    print('  ' + show.round(2).to_string(index=False).replace('\n', '\n  '))
    bp = p9_fit(det, p0[:3], t.t, rng)
    a, e, i, q, Q = ob.elements(bp[1][:3], bp[1][3:])
    ok = bp[3] < 1e-2 and bp[0] <= 0.30
    print(f'  (1) best Planet Nine-like orbit (a 250-1500, e<=0.7, i<=40): RMS {bp[0]:.2f}" (a {a:.0f}, e {e:.2f}, i {i:.1f}, constraint violation {bp[3]:.3f}) -> {"fits" if ok else "REJECT"}')
    # Monte Carlo prediction spread: refit with detections perturbed by the fit RMS
    sig = max(rms0, 0.1); fits = []
    for _ in range(40):
        dd = det.copy(); dd['ra'] += rng.normal(0, sig, len(dd)) / 3600 / np.cos(np.radians(dd.dec)); dd['dec'] += rng.normal(0, sig, len(dd)) / 3600
        sm = least_squares(residuals, p0, args=(dd, t.t), x_scale=np.r_[np.full(3, np.linalg.norm(X) * 1e-3), np.full(3, 0.05)], method='trf', max_nfev=5000)
        fits.append(sm.x)
    near = np.degrees(np.arccos(np.clip(ob.unit(EXP.ra.values, EXP.dec.values) @ ob.unit(t.ra, t.dec), -1, 1))) < 2.0
    E = EXP[near & EXP.mjd.between(56200, 58900)].copy()
    E['pra'], E['pdec'] = predict(p0[:3], p0[3:], t.t, E.mjd.values)
    sep = np.degrees(np.arccos(np.clip(np.sum(ob.unit(E.ra.values, E.dec.values) * ob.unit(E.pra.values, E.pdec.values), axis=1), -1, 1)))
    E['pmag'] = rmag + E['filter'].str[0].map(SOLAR)
    E = E[(sep < 0.95 * E.fov) & (E.depth95 > E.pmag + 0.5)].copy()
    E['night'] = np.floor(E.mjd - 0.5).astype(int)
    tn = set(np.floor(det.mjd - 0.5).astype(int))
    M = E[~E.night.isin(tn)]
    if not len(M):
        print('  (2) no other deep DECam coverage of the predicted path')
        summary.append(dict(pix=t.pix, ids=t.ids, p9_rms=round(bp[0], 2), p9_like=ok, deep_nights=len(tn), seen=len(tn), p_night=np.nan, pval=1.0)); continue
    P = np.array([predict(f[:3], f[3:], t.t, M.mjd.values) for f in fits])          # (40, 2, n)
    spread = np.hypot((P[:, 0] - M.pra.values) * np.cos(np.radians(M.pdec.values)), P[:, 1] - M.pdec.values).std(0) * 3600
    M = M.assign(unc=np.maximum(3.0, 3 * spread))
    rows = []
    for nt, g in M.groupby('night'):
        g = g.iloc[[np.argmax(g.depth95 - g.pmag)]].iloc[0]
        c = o[(abs(o.mjd - g.mjd) < 0.5)]
        dist = np.hypot((c.ra - g.pra) * np.cos(np.radians(g.pdec)), c.dec - g.pdec) * 3600
        rows.append(dict(night=nt, mjd=round(g.mjd, 3), band=g['filter'][0], depth=round(g.depth95, 2), pred_mag=round(g.pmag, 2),
                         unc_arcsec=round(g.unc, 1), nearest_obj_arcsec=round(dist.min(), 1) if len(dist) else np.nan,
                         found=bool(len(dist) and dist.min() < g.unc)))
    R = pd.DataFrame(rows)
    print('  (2) other nights with deep coverage of the predicted path:'); print('  ' + R.to_string(index=False).replace('\n', '\n  '))
    tight = R[R.unc_arcsec < 60]
    print(f'  -> {len(R)} nights deep enough; {int((~R.found).sum())} with nothing at the prediction; '
          f'{int((~tight.found).sum())} of {len(tight)} where the prediction is good to < 60"')
    veto = 1.0 if str(t.get('dir', '')).rstrip('/').endswith('pix1') else 2.0
    sf = f'{D}/pix/pix{t.pix:05d}_static.txt'; dens = float(open(sf).read()) if os.path.exists(sf) else 0.0; p_night = A_EXP * np.exp(-dens * np.pi * (veto / 3600) ** 2)
    k_det = len(tn) + int(tight.found.sum()); n_tot = len(tn) + len(tight); pval = binom.cdf(k_det, n_tot, p_night)
    print(f'  -> seen on {k_det} of {n_tot} deep nights; a real body here is measured on a night with p = {p_night:.2f}; P(this few) = {pval:.2g}')
    summary.append(dict(pix=t.pix, ids=t.ids, p9_rms=round(bp[0], 2), p9_like=ok, deep_nights=n_tot, seen=k_det, p_night=round(p_night, 2), pval=pval))
S = pd.DataFrame(summary)
# a real body is measured on a deep night with probability A_EXP x p_keep (near-static veto); reject if seeing it this rarely has P < 0.001
S['moving_object'] = [('REJECT' if pv < 1e-3 else 'not excluded') + f' (seen on {k} of {n} deep nights, P = {pv:.1g})' for k, n, pv in zip(S.seen, S.deep_nights, S.pval)]
S['p9_orbit'] = ['fits' if k else 'REJECT (best RMS %.2f")' % r for k, r in zip(S.p9_like, S.p9_rms)]
S.to_csv(f'{D}/vet_deep.csv', index=False)
