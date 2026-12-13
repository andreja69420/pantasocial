"""Vet real ZTF-alert tracks that pass the final cuts.
(1) Photometry: each detection's magnitude from ALeRCE, turned into V with solar colours; scatter of the nightly V.
(2) Missing nights: the track's orbit is predicted at every usable public ZTF image of its pixel; on each night where
    the image limit is >= 0.5 mag fainter than the predicted magnitude, the calibrated alert chance is 0.40 per image.
    Compare the nights with a one-night alert object within 3" of the prediction with the expected number.
(3) Planet Nine-like orbit (vet_deep.p9_fit).
usage: ztf_vet.py tracks.csv out.csv [max_tracks]"""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd, requests
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'vet_deep.py')).read()
exec(src[:src.index('T = pd.read_csv(sys.argv[1])')], ns := {'__file__': os.path.abspath(__file__)})
p9_fit, predict = ns['p9_fit'], ns['predict']
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../data')
SOLAR_V = {'g': 0.27, 'r': -0.17, 'i': -0.27}; FID = {1: 'g', 2: 'r', 3: 'i'}; AV = 0.40
T = pd.read_csv(sys.argv[1]); OUT = sys.argv[2]; NMAX = int(sys.argv[3]) if len(sys.argv) > 3 else len(T)
S = requests.Session(); rng = np.random.default_rng(7); res = []


def dets(oid):
    for k in range(4):
        try:
            r = S.get(f'https://api.alerce.online/ztf/v1/objects/{oid}/detections', timeout=120)
            if r.status_code == 200:
                return pd.DataFrame(r.json())
        except Exception:
            pass
        time.sleep(5 * (k + 1))
    return pd.DataFrame()


for k, t in T.head(NMAX).iterrows():
    ids = t.ids.split(';'); X = np.array([float(v) for v in t.X.split(';')]); V = np.array([float(v) for v in t.V.split(';')])
    o = pd.read_csv(f'{D}/ztf/pix{t.pix:05d}.csv.gz'); det = o[o.id.isin(ids)].sort_values('mjd').reset_index(drop=True)
    # (1) photometry
    P = pd.concat([dets(i).assign(oid=i) for i in ids], ignore_index=True)
    if len(P):
        P['band'] = P.fid.map(FID); P['Vest'] = P.magpsf - P.band.map(SOLAR_V)
        P['night'] = np.floor(P.mjd - 0.5).astype(int)
        nv = P.groupby('night').Vest.mean(); vsd = float(nv.std()); vmean = float(nv.mean())
        neg = int((P.isdiffpos.astype(str).str.strip().str.lower().isin(['f', '0', 'false', '-1', '-1.0'])).sum())   # ALeRCE stores -1
        rb = float(P.drb.median()) if 'drb' in P and P.drb.notna().any() else np.nan
    else:
        vsd = vmean = rb = np.nan; neg = -1
    # (2) missing nights
    E = pd.read_csv(f'{D}/ztf/pix{t.pix:05d}_exp.csv')
    ra, de = predict(X, V, t.t, E.mjd.values)
    sep = np.degrees(np.arccos(np.clip(np.sin(np.radians(de)) * np.sin(np.radians(E.dec)) + np.cos(np.radians(de)) * np.cos(np.radians(E.dec)) * np.cos(np.radians(ra - E.ra)), -1, 1)))
    mag = vmean + E['filter'].map(SOLAR_V).fillna(0)
    E['ok'] = (sep < 0.43) & (E.depth95 + 0.2 - mag >= 0.5)
    E['ra_p'], E['de_p'] = ra, de
    E['night'] = np.floor(E.mjd - 0.5).astype(int)
    G = E[E.ok].groupby('night').agg(n=('ok', 'size'), ra_p=('ra_p', 'mean'), de_p=('de_p', 'mean'), mjd=('mjd', 'mean'))
    G['p'] = 1 - (1 - AV) ** G.n
    A = pd.read_csv(f'{D}/ztf/pix{t.pix:05d}.csv.gz'); A['night'] = np.floor(A.mjd - 0.5).astype(int)
    hit = []
    for nt, g in G.iterrows():
        a = A[A.night == nt]
        s = 3600 * np.hypot((a.ra - g.ra_p) * np.cos(np.radians(g.de_p)), a.dec - g.de_p)
        hit.append(bool((s < 3).any()))
    G['hit'] = hit
    n_exp, n_obs = float(G.p.sum()), int(G.hit.sum())
    sims = (rng.random((20000, len(G))) < G.p.values).sum(1) if len(G) else np.zeros(1)
    p_low = float((sims <= n_obs).mean())
    # (3) Planet Nine-like orbit
    b = p9_fit(det[['ra', 'dec', 'mjd']], X, t.t, rng, n=40)
    res.append(dict(pix=t.pix, ra=round(t.ra, 4), dec=round(t.dec, 4), nights=t.nights, r=round(t.r, 1), rms=round(t.rms, 3),
                    V_mean=round(vmean, 2), V_night_sd=round(vsd, 2), neg_diff=neg, drb_median=rb,
                    covered_nights=len(G), expected_det_nights=round(n_exp, 1), observed_det_nights=n_obs, p_this_few=p_low,
                    p9_rms=round(b[0], 3), p9_penalty=round(b[3], 3)))
    print(res[-1], flush=True)
pd.DataFrame(res).to_csv(OUT, index=False)
