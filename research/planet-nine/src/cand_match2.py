import numpy as np, pandas as pd
from scipy.spatial import cKDTree
P = np.load('pred.npz'); pred, mjd = P['pred'], P['mjd']
o = pd.read_csv('../data/nsc_cand/objects_short.csv'); L = pd.read_csv('../data/nsc_cand/objects_long.csv')
def xyz(ra, de):
    ra, de = np.radians(ra), np.radians(de); return np.c_[np.cos(de)*np.cos(ra), np.cos(de)*np.sin(ra), np.sin(de)]
tL = cKDTree(xyz(L.ra, L.dec))
dd, _ = tL.query(xyz(o.ra, o.dec)); o['d_static'] = np.degrees(dd) * 3600
for b in 'grizy': o[b + 'mag'] = o[b + 'mag'].where(o[b + 'mag'] < 50)
o['minmag'] = o[['gmag', 'rmag', 'imag', 'zmag', 'ymag']].min(axis=1)
o['night'] = np.floor(o.mjd - 0.5).astype(int)
g = o.groupby('night').agg(n=('id', 'size'), near_static=('d_static', lambda x: (x < 2).mean()))
print('per-night short-lived counts (top 10):'); print(g.sort_values('n', ascending=False).head(10).to_string())
c = o[(o.d_static > 2.0) & (o.minmag < 23.5)].copy()
c = c[(c.mjd > mjd[0]) & (c.mjd < mjd[-1])].reset_index(drop=True)
print(f'\nclean short-lived (>2" from any persistent source, mag<23.5): {len(c)}  nights: {c.night.nunique()}')
j = np.searchsorted(mjd, c.mjd.values) - 1; w = (c.mjd.values - mjd[j]) / (mjd[j + 1] - mjd[j])
ra = pred[:, j, 0] * (1 - w) + pred[:, j + 1, 0] * w; de = pred[:, j, 1] * (1 - w) + pred[:, j + 1, 1] * w
d = np.hypot((ra - c.ra.values) * np.cos(np.radians(c.dec.values)), de - c.dec.values) * 3600
nights = c.night.values
def best(dmat, r):
    return max(len(set(nights[h])) for h in (dmat < r))
for r in (10, 20, 40):
    real = best(d, r)
    rng = np.random.default_rng(2); null = [best(d[:, rng.permutation(len(c))], r) for _ in range(30)]
    print(f'radius {r}": best orbit matches {real} distinct nights; null (shuffled) median {np.median(null)}, 95th pct {np.percentile(null, 95)}')
c.to_csv('../data/nsc_cand/clean_short.csv', index=False)
