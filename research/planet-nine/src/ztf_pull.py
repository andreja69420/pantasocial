"""Download, for each target pixel, the public ZTF alert objects (ALeRCE) whose detections all fall within one night,
and the ZTF images (IRSA) covering the pixel centre with their 5-sigma depths.
usage: ztf_pull.py targets.csv outdir nworkers"""
import sys, os, io, time
from concurrent.futures import ThreadPoolExecutor
import numpy as np, pandas as pd, healpy as hp, requests
T = pd.read_csv(sys.argv[1]); OUT = sys.argv[2]; NW = int(sys.argv[3]); os.makedirs(OUT, exist_ok=True)
ALE = 'https://api.alerce.online/ztf/v1/objects/'
IBE = 'https://irsa.ipac.caltech.edu/ibe/search/ztf/products/sci'
KEEP = ['oid', 'meanra', 'meandec', 'firstmjd', 'lastmjd', 'deltajd', 'ndet', 'ndethist', 'ncovhist', 'stellar']


def get(s, url, params, tries=5):
    for k in range(tries):
        try:
            r = s.get(url, params=params, timeout=300)
            if r.status_code == 200:
                return r
        except Exception:
            pass
        time.sleep(10 * (k + 1))
    return None


def one(pix):
    f = f'{OUT}/ztf{pix:05d}.csv.gz'; fe = f'{OUT}/ztf{pix:05d}_exp.csv'
    if os.path.exists(f) and os.path.exists(fe):
        return
    s = requests.Session(); t0 = time.time()
    ra, dec = hp.pix2ang(32, pix, lonlat=True)
    v = hp.boundaries(32, pix, step=4).T
    c = hp.ang2vec(ra, dec, lonlat=True)
    ra = max(ra, 1e-4)                                   # ALeRCE answers 500 for a cone centred on RA exactly 0
    rad = np.degrees(np.arccos(np.clip(v @ c, -1, 1))).max() + 0.02
    parts, page = [], 1
    while True:
        r = get(s, ALE, {'ra': ra, 'dec': dec, 'radius': rad * 3600, 'page_size': 1000, 'page': page, 'order_by': 'oid'})
        if r is None:
            print(f'pix {pix} FAILED at page {page}', flush=True); return
        it = r.json().get('items', [])
        if it:
            d = pd.DataFrame(it)
            parts.append(d[[k for k in KEEP if k in d]])
        if len(it) < 1000:
            break
        page += 1
    A = pd.concat(parts, ignore_index=True) if parts else pd.DataFrame(columns=KEEP)
    n_all = len(A)
    A = A.drop_duplicates('oid')
    for c in ('meanra', 'meandec', 'firstmjd', 'lastmjd', 'deltajd', 'ndet'):
        A[c] = pd.to_numeric(A[c], errors='coerce')
    A = A.dropna(subset=['meanra', 'meandec', 'deltajd'])
    A = A[(A.deltajd < 0.5)]
    A = A[hp.ang2pix(32, A.meanra.values, A.meandec.values, lonlat=True) == pix]
    r = get(s, IBE, {'POS': f'{ra},{dec}', 'ct': 'csv', 'COLUMNS': 'obsjd,filtercode,maglimit,seeing,ipac_gid,infobits,field,rcid'})
    if r is None or not r.text.startswith('in_row_id'):
        print(f'pix {pix} FAILED exposures', flush=True); return
    E = pd.read_csv(io.StringIO(r.text))
    A.to_csv(f, index=False); E.to_csv(fe, index=False)
    print(f'pix {pix}: {n_all} objects in {page} pages, {len(A)} one-night in pixel, {len(E)} images, {time.time() - t0:.0f}s', flush=True)


def safe(pix):
    try:
        one(pix)
    except Exception as e:
        print(f'pix {pix} FAILED: {e!r}', flush=True)


with ThreadPoolExecutor(NW) as ex:
    list(ex.map(safe, T.pix.astype(int)))
print('ZTF PULL DONE', flush=True)
