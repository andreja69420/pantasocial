"""Second pass of fink_pull.py for dense pixels whose single cone timed out: query the 16 nside-128 children of each
nside-32 pixel with 0.4-degree cones and merge. One request at a time.
usage: fink_pull_split.py outdir pix [pix ...]"""
import sys, os, time, io
import numpy as np, pandas as pd, healpy as hp, requests
OUT = sys.argv[1]; PIX = [int(p) for p in sys.argv[2:]]
URL = 'https://api.lsst.fink-portal.org/api/v1/conesearch'
COLS = ('r:ra,r:dec,r:raErr,r:decErr,r:midpointMjdTai,r:band,r:psfFlux,r:psfFluxErr,r:snr,r:reliability,r:diaObjectId,'
        'r:diaSourceId,r:nDiaSources,r:firstDiaSourceMjdTai,r:lastDiaSourceMjdTai,r:extendedness,r:isDipole,r:visit,'
        'r:templateFlux,f:is_sso,f:is_cataloged,f:firstDiaSourceMjdTaiFink')
for pix in PIX:
    f = f'{OUT}/rubin{pix:05d}.csv.gz'
    if os.path.exists(f): continue
    pn = hp.ring2nest(32, pix); kids = np.arange(pn * 16, pn * 16 + 16)
    ra, dec = hp.pix2ang(128, kids, nest=True, lonlat=True)
    parts, bad = [], 0
    t0 = time.time()
    for r0, d0 in zip(ra, dec):
        payload = {'ra': round(float(r0), 5), 'dec': round(float(d0), 5), 'radius': 1440, 'n': 100, 'columns': COLS, 'output-format': 'csv'}
        for k in range(3):
            try:
                r = requests.post(URL, json=payload, timeout=600)
                if r.status_code == 200: break
            except Exception:
                pass
            time.sleep(20 * (k + 1))
        else:
            bad += 1; continue
        txt = r.text.strip()
        if txt.startswith('r:') or txt.startswith('f:'):
            parts.append(pd.read_csv(io.StringIO(txt), low_memory=False))
        elif txt:
            print(f'pix {pix}: sub-cone at {r0:.2f},{d0:.2f} returned non-CSV, ignored: {txt[:80]!r}', flush=True); bad += 1
        time.sleep(1)
    if bad:
        print(f'pix {pix}: {bad} of 16 sub-cones failed, not saved', flush=True); continue
    df = pd.concat(parts, ignore_index=True) if parts else pd.DataFrame()
    if len(df):
        df.columns = [c.split(':')[1] for c in df.columns]
        for c in ('ra', 'dec'): df[c] = pd.to_numeric(df[c], errors='coerce')
        n0 = len(df); df = df.dropna(subset=['ra', 'dec'])
        if len(df) < n0: print(f'pix {pix}: dropped {n0 - len(df)} rows without numeric ra/dec', flush=True)
        df = df.drop_duplicates('diaObjectId')
        df = df[hp.ang2pix(32, df.ra.values, df.dec.values, lonlat=True) == pix]
    df.to_csv(f, index=False)
    print(f'pix {pix}: {len(df)} objects from 16 sub-cones, {time.time() - t0:.0f}s', flush=True)
print('SPLIT DONE', flush=True)
