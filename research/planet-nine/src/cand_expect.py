import numpy as np, pandas as pd
P = np.load('pred.npz'); pred, mjd = P['pred'], P['mjd']
e = pd.read_csv('../data/nsc_cand/exposures.csv'); e = e[e.exptime >= 30]
o = pd.read_csv('../data/nsc_cand/objects_short.csv')
L = pd.read_csv('../data/nsc_cand/objects_long.csv')
# a night 'covers' a position if NSC has detections (any object) within 60" on that night -> use short-lived objects' nights as proxy for coverage
o['night'] = np.floor(o.mjd - 0.5).astype(int)
nights = o.groupby('night').agg(mjd=('mjd', 'median'))
from scipy.spatial import cKDTree
cover = []
for nt, row in nights.iterrows():
    s = o[o.night == nt]
    tr = cKDTree(np.c_[s.ra.values * np.cos(np.radians(-49.5)), s.dec.values])
    j = np.searchsorted(mjd, row.mjd) - 1; w = (row.mjd - mjd[j]) / (mjd[j + 1] - mjd[j])
    ra = pred[:, j, 0] * (1 - w) + pred[:, j + 1, 0] * w; de = pred[:, j, 1] * (1 - w) + pred[:, j + 1, 1] * w
    dd, _ = tr.query(np.c_[ra * np.cos(np.radians(-49.5)), de])
    cover.append(dd < 90 / 3600)       # any one-night detection within 90" on that night -> field was imaged there
cover = np.array(cover)               # (nights, orbits)
n_exp = cover.sum(axis=0)
print('expected detection nights per allowed orbit: min %d, 5th pct %d, median %d, max %d' % (n_exp.min(), np.percentile(n_exp, 5), np.median(n_exp), n_exp.max()))
print('seasons covered per orbit (median):', np.median([len(set((nights.index.values[cover[:, k]] + 150) // 365)) for k in range(cover.shape[1])]))
