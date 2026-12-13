import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
import orbit as ob
e = pd.read_csv('../data/nsc_exposures_p9region.csv')
e = e[(e.instrument == 'c4d') & (e.exptime >= 30)].copy()
e['night'] = np.floor(e.mjd - 0.5).astype(int)
r = pd.read_csv('../data/refpop/remaining.csv')
full = pd.read_csv('../data/refpop/reference_population.csv', comment='#', skipinitialspace=True); full.columns = [c.strip() for c in full.columns]
print('DECam exposures (>=30s) in region file:', len(e), ' years', np.bincount((e.mjd / 365.25 + 1858.88).astype(int) - 2012))
tree = cKDTree(ob.unit(e.ra.values, e.dec.values))
# P9 moves <~0.5 deg over 2013-2019 incl. parallax; use 1.0 deg radius as 'covered by exposure' (DECam radius ~1.1 deg)
rad = 2 * np.sin(np.radians(1.0) / 2)
def stats(df):
    lists = tree.query_ball_point(ob.unit(df.ra.values, df.dec.values), rad)
    nn = np.array([e.night.values[l].size and np.unique(e.night.values[l]).size for l in lists])
    return nn
r['nights'] = stats(r)
print('remaining P9s:', len(r))
for k in (1, 4, 8, 15, 30):
    m = r.nights >= k
    print(f'  covered on >= {k:2d} DECam nights: {m.mean():.1%} of remaining;  with V<23.5: {(m & (r.V < 23.5)).mean():.1%}')
m = r.nights >= 8
s = r[m]
print('remaining & >=8 nights: by RA hour', s.groupby((s.ra // 15).astype(int)).size().to_dict())
print('  dec range', s.dec.min(), s.dec.max(), ' median V', s.V.median(), ' |b| median', np.median(abs(s.b)))
r.to_csv('../data/refpop/remaining_cov.csv', index=False)
