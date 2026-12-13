"""Download NSC DR2 short-lived objects (deltamjd<1 d) for nside-32 target pixels via ring256 index.
usage: pixel_pull.py targets.csv outdir first last threads"""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd, healpy as hp, gzip
from concurrent.futures import ThreadPoolExecutor, as_completed
from tap import tap
tg, out, a, b, nthr = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
os.makedirs(out, exist_ok=True)
pix = pd.read_csv(tg).pix.values[a:b]
VETO = float(os.environ.get('P9_VETO_ARCSEC', 2.0))
cols = 'id,ra,dec,mjd,deltamjd,ndet,gmag,rmag,imag,zmag,ymag,class_star,fwhm,flags,asemi,bsemi'
def children(p):
    pn = hp.ring2nest(32, int(p))
    return hp.nest2ring(256, np.arange(pn * 64, pn * 64 + 64))
def job(p):
    fn = f'{out}/pix{p:05d}.csv.gz'
    if os.path.exists(fn): return p, -1, 0
    t0 = time.time()
    ch = ','.join(map(str, children(p)))
    scols = ','.join('s.' + c for c in cols.split(','))
    txt = tap(f"SELECT {scols}, EXISTS(SELECT 1 FROM nsc_dr2.object l WHERE q3c_join(s.ra, s.dec, l.ra, l.dec, {VETO / 3600:.7f}) AND l.deltamjd >= 1) AS near_static FROM nsc_dr2.object s WHERE s.ring256 IN ({ch}) AND s.deltamjd < 1.0", timeout=1800)
    with gzip.open(fn + '.tmp', 'wt') as f: f.write(txt)
    os.rename(fn + '.tmp', fn)
    return p, txt.count('\n') - 1, time.time() - t0
t0 = time.time()
with ThreadPoolExecutor(nthr) as ex:
    futs = {ex.submit(job, p): p for p in pix}
    for k, f in enumerate(as_completed(futs)):
        try:
            p, n, dt = f.result(); print(f'[{k+1}/{len(pix)}] pix {p} rows={n} {dt:.0f}s  elapsed {time.time()-t0:.0f}s', flush=True)
        except Exception as e:
            print('FAILED', futs[f], str(e)[:200], flush=True)
print('done', flush=True)
