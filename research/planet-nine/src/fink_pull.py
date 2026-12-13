"""Pull 2026 Rubin alerts (latest alert per diaObject) from the Fink/LSST public API for HEALPix nside-32 pixels,
one 1.4-degree cone per pixel, keeping objects inside the pixel. One request at a time, with a pause.
usage: fink_pull.py targets.csv outdir"""
import sys, os, time, io
import numpy as np, pandas as pd, healpy as hp, requests
T = pd.read_csv(sys.argv[1]); OUT = sys.argv[2]; os.makedirs(OUT, exist_ok=True)
URL = 'https://api.lsst.fink-portal.org/api/v1/conesearch'
COLS = ('r:ra,r:dec,r:raErr,r:decErr,r:midpointMjdTai,r:band,r:psfFlux,r:psfFluxErr,r:snr,r:reliability,r:diaObjectId,'
        'r:diaSourceId,r:nDiaSources,r:firstDiaSourceMjdTai,r:lastDiaSourceMjdTai,r:extendedness,r:isDipole,r:visit,'
        'r:templateFlux,f:is_sso,f:is_cataloged,f:firstDiaSourceMjdTaiFink')
for _, t in T.iterrows():
    f = f'{OUT}/rubin{int(t.pix):05d}.csv.gz'
    if os.path.exists(f): continue
    payload = {'ra': round(t.ra, 5), 'dec': round(t.dec, 5), 'radius': 5040, 'n': 100, 'columns': COLS, 'output-format': 'csv'}
    t0 = time.time(); r = None
    for k in range(4):
        try:
            r = requests.post(URL, json=payload, timeout=600)
            if r.status_code == 200: break
            err = f'{r.status_code} {r.text[:120]}'
            if r.status_code == 504: break       # too dense for one cone: left for fink_pull_split.py
        except Exception as e:
            err = repr(e)[:120]
        print(f'  retry pix {int(t.pix)}: {err[:40]}', flush=True); time.sleep(30 * (k + 1))
    if r is None or r.status_code != 200:
        print(f'pix {int(t.pix)} FAILED', flush=True); continue
    txt = r.text.strip()
    df = pd.read_csv(io.StringIO(txt)) if txt else pd.DataFrame()
    if len(df):
        df.columns = [c.split(':')[1] for c in df.columns]
        df = df[hp.ang2pix(32, df.ra.values, df.dec.values, lonlat=True) == int(t.pix)]
    df.to_csv(f, index=False)
    print(f'pix {int(t.pix)}: {len(df)} objects, {time.time() - t0:.0f}s', flush=True)
    time.sleep(1)
print('PULL DONE', flush=True)
