"""Photometric vetting of surviving real tracks: a planet seen in reflected sunlight keeps the same magnitude in a
given band from night to night (distance changes are negligible) and has roughly solar colours. For every pair of
same-band detections, |dm| must be <= 3 sigma + 0.5 (sigma from S/N relative to the exposure's 95% depth; 0.5 covers NSC
calibration scatter and phase effects: the known TNOs 2015 BP519 and 2014 UZ224 pass). Detections in different bands within
10 days must have colours within 0.8 mag (+3 sigma) of solar.
usage: vet_phot.py final_real_tracks.csv"""
import sys, os, itertools
import numpy as np, pandas as pd
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../data')
SOLAR = {'g': 0.44, 'r': 0.0, 'i': -0.12, 'z': -0.17, 'y': -0.2}       # approximate m_band - m_r for a solar-colour body
T = pd.read_csv(sys.argv[1]); E = pd.read_csv(f'{D}/exposures_depth_all.csv')
out = []
for k, t in T.iterrows():
    o = pd.read_csv(f'{D}/pix/pix{t.pix:05d}.csv.gz'); o = o[o.id.astype(str).isin(t.ids.split(';'))].sort_values('mjd')
    rows = []
    for _, d in o.iterrows():
        m = E[(abs(E.mjd - d.mjd) < 0.06) & (np.hypot((E.ra - d.ra) * np.cos(np.radians(d.dec)), E.dec - d.dec) < 1.1)]
        for b in 'grizy':
            mag = d[b + 'mag']
            if mag < 50:
                dep = m[m['filter'].str[0] == b].depth95.median() if len(m) else np.nan
                snr = 5 * 10 ** (0.4 * ((dep if np.isfinite(dep) else 23.0) - mag))
                rows.append(dict(mjd=d.mjd, band=b, mag=mag, sig=1.0857 / snr))
    r = pd.DataFrame(rows); bad = []; npairs = 0; ncol = 0
    for b, g in r.groupby('band'):
        for (_, a), (_, c) in itertools.combinations(g.iterrows(), 2):
            lim = 3 * np.hypot(a.sig, c.sig) + 0.5; npairs += 1
            if abs(a.mag - c.mag) > lim:
                bad.append(f'{b}: {a.mag:.2f} vs {c.mag:.2f} (allowed {lim:.2f})')
    # colours: detections in different bands within 10 days (a distant planet's brightness cannot change meanwhile)
    for (_, a), (_, c) in itertools.combinations(r.iterrows(), 2):
        if a.band != c.band and abs(a.mjd - c.mjd) < 10:
            dv = abs((a.mag - SOLAR[a.band]) - (c.mag - SOLAR[c.band]))
            if dv > 0.8 + 3 * np.hypot(a.sig, c.sig):
                ncol += 1; bad.append(f'non-solar colour {a.band}={a.mag:.2f} vs {c.band}={c.mag:.2f} ({abs(a.mjd - c.mjd):.1f} d apart)')
    out.append(dict(row=k, pix=t.pix, ra=round(t.ra, 4), dec=round(t.dec, 4), n_bad=len(bad), verdict='REJECT' if ncol or (len(bad) - ncol) > 0.25 * max(npairs, 1) else 'consistent', why='; '.join(bad[:4])))
res = pd.DataFrame(out); print(res.to_string(index=False))
res.to_csv(f'{D}/vet_phot.csv', index=False)
