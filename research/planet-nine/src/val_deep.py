"""Check vet_deep.py's missing-nights test on known distant bodies: it must not call a real body absent.
Builds a track from the NSC one-night detections within 2" of the JPL Horizons ephemeris, then runs vet_deep.py.
usage: val_deep.py"""
import sys, os, subprocess; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
import linker as lk
H = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(H, '../data')
rows = []
for name, num, fake, d0 in (('Gonggong', 225088, 99225, 87.4), ('Eris', 136199, 99136, 96.3)):
    o = pd.read_csv(f'{D}/validate/{name}.csv.gz'); e = pd.read_csv(f'{D}/validate/eph_{num}.csv')
    ra = np.interp(o.mjd, e.mjd, e.ra); de = np.interp(o.mjd, e.mjd, e.dec)
    sep = np.hypot((o.ra - ra) * np.cos(np.radians(de)), o.dec - de) * 3600
    det = o[sep < 2].sort_values('mjd').reset_index(drop=True)
    det['night'] = np.floor(det.mjd - 0.5).astype(int)
    rms, X, V, t0, r = lk.fit_orbit(det, np.arange(len(det)), d0)
    link = f'{D}/pix/pix{fake:05d}.csv.gz'
    if not os.path.exists(link): os.symlink(os.path.abspath(f'{D}/validate/{name}.csv.gz'), link)
    rows.append(dict(pix=fake, name=name, nights=det.night.nunique(), ra=det.ra.median(), dec=det.dec.median(), rms=rms,
                     ids=';'.join(det.id.astype(str)), X=';'.join(f'{v:.6f}' for v in X), V=';'.join(f'{v:.6f}' for v in V), t=t0))
    print(f'{name}: {len(det)} detections on {det.night.nunique()} nights, fit RMS {rms:.3f}"')
pd.DataFrame(rows).to_csv(f'{D}/val_deep_tracks.csv', index=False)
subprocess.run([sys.executable, '-I', os.path.join(H, 'vet_deep.py'), f'{D}/val_deep_tracks.csv'], check=True)
