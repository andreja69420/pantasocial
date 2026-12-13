"""Turn pulled Fink/Rubin alerts into the per-pixel detection files and exposure table that search_pixel.py reads.
Detections: one-night diaObjects (all their diaSources within 0.9 d), not associated with a known solar-system body,
positive difference flux, S/N >= 5, not a dipole. Rubin visits come from every pulled alert: centre = mean position of
its alerts, 5-sigma depth from the median flux error.
usage: rubin_prep.py indir outdir exposures_out.csv"""
import sys, os, glob
import numpy as np, pandas as pd, healpy as hp
IN, OUT, EXPF = sys.argv[1:4]; os.makedirs(OUT, exist_ok=True)
ZP = 31.4                       # AB magnitude of 1 nJy
TAI_UTC = 37 / 86400
allv = []
for f in sorted(glob.glob(f'{IN}/rubin*.csv.gz')):
    pix = int(os.path.basename(f)[5:10])
    A = pd.read_csv(f)
    if not len(A): continue
    allv.append(A[['visit', 'band', 'midpointMjdTai', 'ra', 'dec', 'psfFluxErr']])
    first = A['firstDiaSourceMjdTaiFink'] if 'firstDiaSourceMjdTaiFink' in A else A.midpointMjdTai
    span = (A.midpointMjdTai - first.fillna(A.midpointMjdTai)).abs()
    ok = (span < 0.9) & ~A.is_sso.astype(bool) & (A.psfFlux > 0) & (A.snr >= 5) & ~A.isDipole.fillna(False).astype(bool)
    B = A[ok].drop_duplicates('diaObjectId')
    o = pd.DataFrame({'id': B.diaObjectId.astype(str), 'ra': B.ra, 'dec': B.dec, 'mjd': B.midpointMjdTai - TAI_UTC,
                      'deltamjd': span[ok].loc[B.index], 'ndet': B.nDiaSources})
    mag = ZP - 2.5 * np.log10(B.psfFlux.values)
    for b in 'grizy':
        o[b + 'mag'] = np.where(B.band.values == b, mag, 99.99)
    o['umag'] = np.where(B.band.values == 'u', mag, 99.99)
    o['class_star'] = np.nan; o['fwhm'] = np.nan; o['flags'] = 0; o['asemi'] = np.nan; o['bsemi'] = np.nan
    o['near_static'] = False
    o['reliability'] = B.reliability.values; o['extendedness'] = B.extendedness.values
    o.to_csv(f'{OUT}/pix{pix:05d}.csv.gz', index=False)
    open(f'{OUT}/pix{pix:05d}_static.txt', 'w').write('0.0\n')     # difference imaging: no static-source veto
    print(f'pix {pix}: {len(A)} objects, {len(o)} one-night detections on {o.mjd.round().nunique()} nights', flush=True)
V = pd.concat(allv, ignore_index=True)
xyz = np.c_[np.cos(np.radians(V.dec)) * np.cos(np.radians(V.ra)), np.cos(np.radians(V.dec)) * np.sin(np.radians(V.ra)), np.sin(np.radians(V.dec))]
V[['x', 'y', 'z']] = xyz
g = V.groupby('visit').agg(x=('x', 'mean'), y=('y', 'mean'), z=('z', 'mean'), band=('band', 'first'), mjd=('midpointMjdTai', 'median'),
                           err=('psfFluxErr', 'median'), n=('ra', 'size')).reset_index()
g = g[g.n >= 3]
E = pd.DataFrame({'exposure': g.visit.astype(str), 'instrument': 'lsst', 'filter': g.band, 'mjd': g.mjd - TAI_UTC, 'exptime': 30.0,
                  'ra': np.degrees(np.arctan2(g.y, g.x)) % 360, 'dec': np.degrees(np.arcsin(g.z / np.sqrt(g.x**2 + g.y**2 + g.z**2))),
                  'depth95': ZP - 2.5 * np.log10(5 * g.err), 'fwhm': 0.9})
E.to_csv(EXPF, index=False)
print(f'{len(E)} visits; median 5-sigma depth by band: {E.groupby("filter").depth95.median().round(2).to_dict()}')
