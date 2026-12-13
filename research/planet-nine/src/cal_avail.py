"""Calibrate the injection coverage model against known distant bodies.
For every exposure that the injection model would count (within the field radius, predicted magnitude < depth - 0.3),
ask whether NSC DR2 actually holds a one-night object within 2" of the JPL Horizons position.
Reports per-exposure and per-night availability, and the per-night factor q = observed / modelled to apply to injections.
usage: cal_avail.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
import orbit as ob
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../data')
SOLAR = {'g': 0.27, 'r': -0.17, 'i': -0.27, 'z': -0.30, 'Y': -0.32, 'y': -0.32, 'V': 0.0}   # as search_pixel.py
FALLBACK_DEPTH = {'g': 23.6, 'r': 23.4, 'i': 22.9, 'z': 22.3, 'Y': 21.0, 'y': 21.0, 'VR': 23.8}
E = pd.read_csv(f'{D}/exposures_depth_all.csv')
E = E[(E.exptime >= 30) & (E['filter'] != 'u')].copy()
E['depth'] = E['depth95'].fillna(E['filter'].str[0].map(FALLBACK_DEPTH).fillna(22.5))
E['fov'] = E.instrument.map({'c4d': 1.0, 'k4m': 0.28, 'ksb': 0.5}).fillna(0.3)
out = []
for name, num, V, rad, c in (('Eris', 136199, 18.7, 1.6, (25.5, -3.0)), ('Gonggong', 225088, 21.3, 1.8, (335.4, -13.05))):
    o = pd.read_csv(f'{D}/validate/{name}.csv.gz'); e = pd.read_csv(f'{D}/validate/eph_{num}.csv')
    x = E[E.mjd.between(e.mjd.min(), e.mjd.max())].copy()
    x['pra'] = np.interp(x.mjd, e.mjd, e.ra); x['pdec'] = np.interp(x.mjd, e.mjd, e.dec)
    sep = np.degrees(np.arccos(np.clip(np.sum(ob.unit(x.ra.values, x.dec.values) * ob.unit(x.pra.values, x.pdec.values), axis=1), -1, 1)))
    incone = np.degrees(np.arccos(np.clip(ob.unit(x.pra.values, x.pdec.values) @ ob.unit(*c), -1, 1))) < rad - 0.05
    x['mag'] = V + x['filter'].str[0].map(SOLAR).fillna(0)
    x = x[(sep < x.fov) & (x.mag < x.depth - 0.3) & incone].copy()
    hit = []
    for _, r in x.iterrows():
        m = o[abs(o.mjd - r.mjd) < 0.003]
        d = np.hypot((m.ra - r.pra) * np.cos(np.radians(r.pdec)), m.dec - r.pdec) * 3600
        hit.append(bool(len(d) and d.min() < 2))
    x['hit'] = hit; x['night'] = np.floor(x.mjd - 0.5).astype(int); x['margin'] = x.depth - x.mag
    g = x.groupby('night').agg(n=('hit', 'size'), hit=('hit', 'any'))
    model_night = (1 - 0.1 ** g.n).mean()           # injection model: 90% per-exposure fill factor
    print(f'{name}: exposures {len(x)}, detected {x.hit.mean():.0%}; nights {len(g)}, detected {g.hit.mean():.0%}; '
          f'model expects {model_night:.0%} of nights -> q = {g.hit.mean() / model_night:.2f}')
    for lo, hi in ((0.3, 1), (1, 2), (2, 9)):
        m = x.margin.between(lo, hi, inclusive='left')
        if m.any(): print(f'   depth margin {lo}-{hi} mag: {x.hit[m].mean():.0%} of {m.sum()} exposures')
    for inst, gg in x.groupby('instrument'): print(f'   {inst}: {gg.hit.mean():.0%} of {len(gg)}')
    out.append(x.assign(body=name))
pd.concat(out).to_csv(f'{D}/cal_avail.csv', index=False)
