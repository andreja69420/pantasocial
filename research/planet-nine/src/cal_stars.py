"""Per-exposure availability of NSC DR2 measurements, measured on stars in searched pixels.
For isolated point sources with 19 < r < 20.5, count the exposures the injection model would count (within the field
radius, star magnitude in that band < depth - 0.3, exptime >= 30 s) and the fraction that hold a measurement of the star.
usage: cal_stars.py n_pixels stars_per_pixel threads"""
import sys, os, io, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd, healpy as hp
from concurrent.futures import ThreadPoolExecutor
import orbit as ob
from tap import tap
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../data')
npix, nstar, thr = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
FALLBACK_DEPTH = {'g': 23.6, 'r': 23.4, 'i': 22.9, 'z': 22.3, 'Y': 21.0, 'y': 21.0, 'VR': 23.8}
E = pd.read_csv(f'{D}/exposures_depth_all.csv')
E = E[(E.exptime >= 30) & (E['filter'] != 'u')].copy()
E['depth'] = E['depth95'].fillna(E['filter'].str[0].map(FALLBACK_DEPTH).fillna(22.5))
E['fov'] = E.instrument.map({'c4d': 1.0, 'k4m': 0.28, 'ksb': 0.5}).fillna(0.3)
EU = ob.unit(E.ra.values, E.dec.values)
P = pd.read_csv(f'{D}/pixel_summary.csv'); P = P[~P.skipped]
pix = np.random.default_rng(7).choice(P.pix.values, npix, replace=False)
def job(p):
    pn = hp.ring2nest(32, int(p)); ch = hp.nest2ring(256, pn * 64 + 27)       # one ring256 child near the pixel centre
    s = pd.read_csv(io.StringIO(tap(f"SELECT id, ra, dec, gmag, rmag, imag, zmag, ymag FROM nsc_dr2.object WHERE ring256 = {ch} "
                                    f"AND deltamjd > 100 AND class_star > 0.8 AND rmag BETWEEN 19 AND 20.5 AND fwhm < 2 LIMIT {nstar}", timeout=600)))
    rows = []
    for _, st in s.iterrows():
        m = pd.read_csv(io.StringIO(tap(f"SELECT exposure FROM nsc_dr2.meas WHERE objectid = '{st.id}'", timeout=600)))
        have = set(m.exposure.astype(str))
        sep = np.degrees(np.arccos(np.clip(EU @ ob.unit(st.ra, st.dec), -1, 1)))
        x = E[sep < E.fov]
        band = x['filter'].str[0].replace({'Y': 'y'})
        mag = np.array([st.get(b + 'mag', np.nan) for b in band]); mag = np.where(mag > 50, np.nan, mag)
        x = x[np.isfinite(mag) & (mag < x.depth.values - 0.3)]
        for _, e in x.iterrows():
            rows.append(dict(pix=p, star=st.id, exposure=e.exposure, inst=e.instrument, sep=0, measured=e.exposure in have))
    return rows
t0 = time.time(); allrows = []
with ThreadPoolExecutor(thr) as ex:
    for k, r in enumerate(ex.map(job, pix)):
        allrows += r; print(f'[{k+1}/{len(pix)}] {len(r)} star-exposures, measured {np.mean([x["measured"] for x in r]) if r else float("nan"):.0%}  {time.time()-t0:.0f}s', flush=True)
R = pd.DataFrame(allrows); R.to_csv(f'{D}/cal_stars.csv', index=False)
print(f'per-exposure availability: {R.measured.mean():.1%} of {len(R)} star-exposures ({R.star.nunique()} stars, {R.pix.nunique()} pixels)')
print(R.groupby('inst').measured.agg(['mean', 'size']))
ps = R.groupby('pix').measured.mean(); print('per-pixel spread: 10/50/90 pct', np.percentile(ps, [10, 50, 90]).round(2))
