"""Catalog-level vetting of surviving real tracks when no single-exposure images are available.
A Planet Nine at V < 23 must appear in every deep exposure that covers its position on the night of a detection.
For each detection: list same-night exposures (any band except u) covering the position with depth95 > mag + 0.5
(solar colour offsets ignored, conservative), and look for any one-night NSC object within 3" (plus motion) on
that night other than the detection itself. A detection seen in only one of >= 2 deep covering exposures is an
artifact-like single-exposure event (cosmic ray, hot pixel, satellite glint). Reject a track when >= 2 and >= 40% of
its detections are such events: real TNOs trip the flag on 2 of 46 detections (2015 BP519, 2014 UZ224; chip gaps),
so a real 5-night track is rejected with probability < 2%.
usage: vet_cat.py final_real_tracks.csv [rows]"""
import sys, os
import numpy as np, pandas as pd
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../data')
FOV = {'c4d': 1.0, 'k4m': 0.28, 'ksb': 0.5}
T = pd.read_csv(sys.argv[1]); rows = [int(x) for x in sys.argv[2:]] or range(len(T))
E = pd.read_csv(f'{D}/exposures_depth_all.csv'); E = E[(E.exptime >= 30) & (E['filter'].str[0] != 'u')]
summary = []
for k in rows:
    t = T.iloc[k]
    o = pd.read_csv(f'{D}/pix/pix{t.pix:05d}.csv.gz'); o['id'] = o.id.astype(str)
    for b in 'grizy':
        o[b + 'mag'] = o[b + 'mag'].where(o[b + 'mag'] < 50)
    o['mag'] = o[['gmag', 'rmag', 'imag', 'zmag', 'ymag']].min(axis=1)
    det = o[o.id.isin(t.ids.split(';'))].sort_values('mjd')
    out = []
    for _, d in det.iterrows():
        n = E[(abs(E.mjd - d.mjd) < 0.5)]
        sep = np.hypot((n.ra - d.ra) * np.cos(np.radians(d.dec)), n.dec - d.dec)
        cov = n[(sep < n.instrument.map(FOV).fillna(0.3) * 0.95) & (n.depth95 > d.mag + 0.5)]
        same = o[(abs(o.mjd - d.mjd) < 0.5) & (o.id != d.id)]
        s2 = np.hypot((same.ra - d.ra) * np.cos(np.radians(d.dec)), same.dec - d.dec) * 3600
        near = same[s2 < 3 + 0.5 * 24 * abs(same.mjd - d.mjd)]           # <= 0.5"/hr motion allowance
        out.append(dict(id=d.id, mjd=round(d.mjd, 4), mag=round(d.mag, 2), ndet=int(d.ndet), cover_deep=len(cov),
                        cover_bands=''.join(sorted(set(cov['filter'].str[0]))), other_same_night=len(near)))
    r = pd.DataFrame(out)
    r['single_exposure_only'] = (r.cover_deep >= 2) & (r.ndet == 1) & (r.other_same_night == 0)
    print(f'--- track row {k} pix {t.pix} (RA {t.ra:.4f}, Dec {t.dec:.4f})'); print(r.to_string(index=False))
    bad = int(r.single_exposure_only.sum()); reject = bad >= max(2, 0.4 * len(r))
    print(f'  detections seen only once despite >=2 deep covering exposures: {bad}/{len(r)} -> '
          + ('REJECT' if reject else 'consistent'))
    summary.append(dict(row=k, pix=t.pix, ra=round(t.ra, 4), dec=round(t.dec, 4), n_det=len(r), single_exposure_only=bad,
                        verdict='REJECT' if reject else 'consistent'))
pd.DataFrame(summary).to_csv(f'{D}/vet_cat.csv', index=False)
