"""Per-exposure test of a DECam track: for each exposure that covered the predicted position deeply enough,
ask NSC DR2 meas for a detection within 2" of the prediction at that exposure's time.
usage: meas_check.py dets.csv d0 vmag [drop_fwhm_below]"""
import sys, os
sys.path.insert(0, '/tmp/claude-0/s/059102681848/scratchpad/p9')
import numpy as np, pandas as pd, linker as lk
from tap import tap
import io
S = '/tmp/claude-0/s/059102681848/scratchpad'
D = pd.read_csv(sys.argv[1]); d0 = float(sys.argv[2]); vmag = float(sys.argv[3])
fmin = float(sys.argv[4]) if len(sys.argv) > 4 else 0.0
good = D[D.fwhm > fmin].reset_index(drop=True)
rms, X, V, t0, r = lk.fit_orbit(good, np.arange(len(good)), d0)
EX = pd.read_csv(f'{S}/data/exposures_depth_all.csv')
EX = EX[(EX.mjd > good.mjd.min() - 1) & (EX.mjd < good.mjd.max() + 1)]
pra, pde = lk.predict(X, V, t0, EX.mjd.values)
sep = np.hypot(((pra - EX.ra.values + 180) % 360 - 180) * np.cos(np.radians(pde)), pde - EX.dec.values)
E = EX[sep < 1.0].assign(pra=pra[sep < 1.0], pde=pde[sep < 1.0])
OFF = {'g': 0.62, 'r': -0.19, 'i': -0.55, 'z': -0.65, 'Y': -0.7}
E['pmag'] = vmag + E['filter'].map(OFF)
E = E[E.depth95 - E.pmag > 0.3].sort_values('mjd')
rows = []
for e in E.itertuples():
    q = (f"SELECT ra, dec, mjd, filter, mag_auto, fwhm, flags FROM nsc_dr2.meas WHERE q3c_radial_query(ra, dec, {e.pra:.7f}, {e.pde:.7f}, {2/3600:.7f}) "
         f"AND mjd BETWEEN {e.mjd - 0.0015:.6f} AND {e.mjd + 0.0015:.6f}")
    try:
        t = pd.read_csv(io.StringIO(tap(q, retries=3, timeout=300)))
    except Exception as ex:
        t = None
    if t is None:
        rows.append(dict(exposure=e.exposure, filt=e.filter, mjd=e.mjd, depth=e.depth95, pmag=e.pmag, found='query failed')); continue
    if len(t):
        dd = np.hypot((t.ra - e.pra) * np.cos(np.radians(e.pde)), t.dec - e.pde) * 3600
        k = int(np.argmin(dd.values))
        found = f'{dd.values[k]:.2f}" mag {t.mag_auto.values[k]:.2f} fwhm {t.fwhm.values[k]:.2f}'
    else:
        found = 'none'
    rows.append(dict(exposure=e.exposure, filt=e.filter, mjd=round(e.mjd, 4), depth=round(e.depth95, 2), pmag=round(e.pmag, 2), found=found))
    print(rows[-1], flush=True)
R = pd.DataFrame(rows)
print(f'fit rms {rms:.3f}"; exposures deep enough: {len(R)}; with a detection: {(R.found.str.contains(chr(34))).sum()}')
R.to_csv(sys.argv[1].replace('_dets.csv', '_meas.csv'), index=False)
