"""Per-exposure detail of the missing-nights test for one NSC track: every other-night exposure that covered the
predicted position, its depth against the estimate, and the nearest catalogue detection to the prediction.
usage: vt_detail.py tracks.csv row"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd, healpy as hp
T = pd.read_csv(sys.argv[1]); t = T.iloc[int(sys.argv[2])]
S = '/tmp/claude-0/s/059102681848/scratchpad'
os.environ['TNO_SRC'] = 'nsc'
os.environ['TNO_NSC_PIX'] = ','.join(str(q) for q in [int(t.center)] + [int(q) for q in hp.get_all_neighbours(32, int(t.center)) if q >= 0]
                                     if os.path.exists(f'{S}/data/pix/pix{q:05d}.csv.gz'))
import run_ztf_tno as R, linker as lk, orbit as ob
D = R.load().reset_index(drop=True)
EX = pd.read_csv(f'{S}/data/exposures_depth_all.csv')
EX = EX[(EX.exptime >= 30) & EX['filter'].isin(list('grizY'))]
for k in ('mjd', 'ra', 'dec', 'depth95'):
    EX[k] = pd.to_numeric(EX[k], errors='coerce')
EX = EX.dropna(subset=['mjd', 'ra', 'dec', 'depth95']); EX['night'] = np.floor(EX.mjd - 0.75).astype(int)
OFF = {'g': 0.62, 'r': -0.19, 'i': -0.55, 'z': -0.65, 'Y': -0.7}
sub = D[D.id.isin(t.ids.split(';'))].sort_values('mjd').reset_index(drop=True)
sub['night'] = np.floor(sub.mjd - 0.75).astype(int)
print(sub[[c for c in ('id', 'mjd', 'ra', 'dec', 'mag', 'filter') if c in sub]].to_string())
rms, X, V, t0, r = lk.fit_orbit(sub, np.arange(len(sub)), t.d0)
E = EX[(EX.mjd > sub.mjd.min() - 60) & (EX.mjd < sub.mjd.max() + 60)]
pra, pde = lk.predict(X, V, t0, E.mjd.values)
dra = ((pra - E.ra.values + 180) % 360 - 180) * np.cos(np.radians(pde))
ins = np.hypot(dra, pde - E.dec.values) < 1.0
E = E[ins].assign(pra=pra[ins], pde=pde[ins])
Vest = np.nanmedian(sub.mag.values) + 0.2
E = E.assign(need=Vest + E['filter'].map(OFF).fillna(0), track=E.night.isin(set(sub.night)))
U = ob.unit(D.ra.values, D.dec.values)
from scipy.spatial import cKDTree
tree = cKDTree(U)
near = []
for e in E.itertuples():
    k = tree.query_ball_point(ob.unit(np.array([e.pra]), np.array([e.pde]))[0], np.radians(30 / 3600))
    k = [i for i in k if abs(D.mjd.values[i] - e.mjd) < 0.01]
    if k:
        d = [np.degrees(np.arccos(np.clip(U[i] @ ob.unit(np.array([e.pra]), np.array([e.pde]))[0], -1, 1))) * 3600 for i in k]
        near.append(f'{min(d):.1f}"')
    else:
        near.append('-')
E = E.assign(nearest=near, margin=(E.depth95 - E.need).round(2))
pd.set_option('display.width', 250)
print(f'Vest {Vest:.2f}; rms {rms:.3f}')
print(E[['exposure', 'night', 'mjd', 'filter', 'exptime', 'depth95', 'need', 'margin', 'track', 'nearest']].sort_values('mjd').to_string())
