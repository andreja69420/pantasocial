"""Turn the pulled ZTF alert objects and quadrant images into search_pixel.py inputs, one exposure file per pixel.
Detections: ALeRCE objects whose detections all fall within one night (deltajd < 0.5) and that have no other
difference-image detections at that spot in the survey history (ndethist <= ndet + 2); position = object mean,
time = middle of its first and last detection. Real magnitudes are not in the object list, so a placeholder r = 19
is written; they are fetched later for any track that survives.
Images: public survey (ipac_gid 1), no quality bits, on a night when ALeRCE holds at least one one-night object in
the pixel (ALeRCE has gaps, most of 2018 among them). Depth = 5-sigma limit - 0.2, so with search_pixel's 0.3 margin a
planet must be 0.5 mag above the limit, where the Quaoar calibration gives an alert ~40% of the time (P9_AVAIL=0.40).
usage: ztf_prep.py indir outdir"""
import sys, os, glob
import numpy as np, pandas as pd, healpy as hp
IN, OUT = sys.argv[1:3]; os.makedirs(OUT, exist_ok=True)
import re
def logged(log):
    try:
        return {int(m) for m in re.findall(r'^pix (\d+): ', open(log).read(), re.M)}
    except FileNotFoundError:
        return set()
DONE = logged(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../data/ztf_pull.log')) & \
       logged(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../data/ztf_exp.log'))   # files fully written
for f in sorted(glob.glob(f'{IN}/ztf?????.csv.gz')):
    pix = int(os.path.basename(f)[3:8]); fq = f'{IN}/ztf{pix:05d}_quads.csv'
    if pix not in DONE or not os.path.exists(fq):
        continue
    A = pd.read_csv(f)
    A['mjd'] = (A.firstmjd + A.lastmjd) / 2
    nights_alerce = set(np.floor(A.mjd - 0.5).astype(int))
    A['ndethist'] = pd.to_numeric(A.ndethist, errors='coerce')
    B = A[A.ndethist.fillna(99) <= A.ndet + 2]
    o = pd.DataFrame({'id': B.oid, 'ra': B.meanra, 'dec': B.meandec, 'mjd': B.mjd, 'ndet': B.ndet})
    for b in 'gizy':
        o[b + 'mag'] = 99.99
    o['rmag'] = 19.0; o['umag'] = 99.99
    o['class_star'] = np.nan; o['fwhm'] = np.nan; o['flags'] = 0; o['asemi'] = np.nan; o['bsemi'] = np.nan
    o['near_static'] = False
    o.to_csv(f'{OUT}/pix{pix:05d}.csv.gz', index=False)
    open(f'{OUT}/pix{pix:05d}_static.txt', 'w').write('0.0\n')
    Q = pd.read_csv(fq)
    Q['mjd'] = Q.obsjd - 2400000.5 + 15 / 86400
    Q['night'] = np.floor(Q.mjd - 0.5).astype(int)
    n0 = len(Q)
    Q = Q[(Q.ipac_gid == 1) & (Q.infobits == 0) & Q.night.isin(nights_alerce) & Q.maglimit.notna()]
    E = pd.DataFrame({'exposure': Q.expid.astype(str) + '_' + Q.rcid.astype(str), 'instrument': 'ztf', 'filter': Q.filtercode.str[1],
                      'mjd': Q.mjd, 'exptime': 30.0, 'ra': Q.ra, 'dec': Q.dec, 'depth95': Q.maglimit - 0.2, 'fwhm': Q.seeing})
    E.to_csv(f'{OUT}/pix{pix:05d}_exp.csv', index=False)
    print(f'pix {pix}: {len(A)} one-night objects, {len(o)} kept, on {o.mjd.round().nunique()} nights; '
          f'images {n0} -> {len(E)} usable on {Q.night.nunique()} nights, median depth {Q.maglimit.median():.2f}', flush=True)
