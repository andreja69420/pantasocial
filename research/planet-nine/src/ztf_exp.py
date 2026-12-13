"""ZTF images (IRSA) overlapping each target pixel: every CCD-quadrant image, with its centre, 5-sigma depth, seeing,
program group and quality bits.
usage: ztf_exp.py targets.csv outdir nworkers"""
import sys, os, io, time
from concurrent.futures import ThreadPoolExecutor
import numpy as np, pandas as pd, healpy as hp, requests
T = pd.read_csv(sys.argv[1]); OUT = sys.argv[2]; NW = int(sys.argv[3]); os.makedirs(OUT, exist_ok=True)
IBE = 'https://irsa.ipac.caltech.edu/ibe/search/ztf/products/sci'
COLS = 'obsjd,filtercode,maglimit,seeing,ipac_gid,infobits,field,rcid,expid,ra,dec'


def one(pix):
    f = f'{OUT}/ztf{pix:05d}_quads.csv'
    if os.path.exists(f):
        return
    ra, dec = hp.pix2ang(32, pix, lonlat=True)
    v = hp.boundaries(32, pix, step=4).T
    size = 2 * np.degrees(np.arccos(np.clip(v @ hp.ang2vec(ra, dec, lonlat=True), -1, 1))).max()
    s = requests.Session()
    for k in range(5):
        try:
            r = s.get(IBE, params={'POS': f'{ra},{dec}', 'SIZE': f'{size:.3f}', 'INTERSECT': 'OVERLAPS', 'ct': 'csv', 'COLUMNS': COLS},
                      timeout=600)
            if r.status_code == 200 and r.text.startswith('in_row_id'):
                break
        except Exception:
            pass
        time.sleep(10 * (k + 1))
    else:
        print(f'pix {pix} FAILED', flush=True); return
    E = pd.read_csv(io.StringIO(r.text)).drop(columns=['in_row_id', 'in_ra', 'in_dec'])
    E.to_csv(f, index=False)
    print(f'pix {pix}: {len(E)} quadrant images, {E.expid.nunique()} exposures', flush=True)


with ThreadPoolExecutor(NW) as ex:
    list(ex.map(one, T.pix.astype(int)))
print('ZTF EXP DONE', flush=True)
