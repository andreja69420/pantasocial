"""Deep check of one ZTF track: alert photometry of its detections, then, on every usable image night, an independent
ALeRCE cone (10") around the predicted position for objects first seen that night.
usage: ztf_deepcheck.py tracks.csv row out.csv"""
import sys, os, time
import numpy as np, pandas as pd, requests
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'vet_deep.py')).read()
exec(src[:src.index('T = pd.read_csv(sys.argv[1])')], ns := {'__file__': os.path.abspath(__file__)})
predict = ns['predict']
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../data')
T = pd.read_csv(sys.argv[1]); t = T.iloc[int(sys.argv[2])]; OUT = sys.argv[3]
X = np.array([float(v) for v in t.X.split(';')]); V = np.array([float(v) for v in t.V.split(';')])
S = requests.Session(); URL = 'https://api.alerce.online/ztf/v1/objects/'
def get(url, params=None):
    for k in range(4):
        try:
            r = S.get(url, params=params, timeout=120)
            if r.status_code == 200: return r.json()
        except Exception: pass
        time.sleep(5 * (k + 1))
    return None
for oid in t.ids.split(';'):
    d = pd.DataFrame(get(f'{URL}{oid}/detections') or [])
    if len(d): print(oid, d[['mjd', 'fid', 'magpsf', 'sigmapsf', 'rb', 'drb', 'isdiffpos', 'ra', 'dec']].round(4).to_dict('records'))
E = pd.read_csv(f'{D}/ztf/pix{t.pix:05d}_exp.csv')
ra, de = predict(X, V, t.t, E.mjd.values); E['ra_p'], E['de_p'] = ra, de
sep = np.degrees(np.arccos(np.clip(np.sin(np.radians(de)) * np.sin(np.radians(E.dec)) + np.cos(np.radians(de)) * np.cos(np.radians(E.dec)) * np.cos(np.radians(ra - E.ra)), -1, 1)))
E = E[sep < 0.43].copy(); E['night'] = np.floor(E.mjd - 0.5).astype(int)
G = E.groupby('night').agg(n=('mjd', 'size'), mjd=('mjd', 'min'), ra_p=('ra_p', 'mean'), de_p=('de_p', 'mean'),
                           best_depth=('depth95', 'max'), filters=('filter', lambda s: ''.join(sorted(set(s))))).reset_index()
rows = []
for g in G.itertuples():
    j = get(URL, {'ra': g.ra_p, 'dec': g.de_p, 'radius': 10, 'firstmjd': [g.night + 0.5 - 0.5, g.night + 1.5], 'page_size': 100})
    it = pd.DataFrame((j or {}).get('items', []))
    best = np.nan; oid = ''
    if len(it):
        s = 3600 * np.hypot((it.meanra - g.ra_p) * np.cos(np.radians(g.de_p)), it.meandec - g.de_p)
        best = float(s.min()); oid = it.oid.iloc[int(np.argmin(s.values))]
    rows.append(dict(night=g.night, n_img=g.n, depth=round(g.best_depth + 0.2, 2), filters=g.filters, ra_p=round(g.ra_p, 5),
                     de_p=round(g.de_p, 5), n_obj10=len(it), best_sep=round(best, 2), oid=oid, ok=j is not None))
R = pd.DataFrame(rows); R.to_csv(OUT, index=False)
print(f'{len(R)} nights with an image covering the prediction; queries ok {R.ok.sum()}; '
      f'nights with an object <3": {(R.best_sep < 3).sum()}, <10": {(R.n_obj10 > 0).sum()}')
print(R[R.best_sep < 10].to_string())
