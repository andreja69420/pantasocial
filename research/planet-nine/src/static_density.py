"""Count NSC long-lived (static) objects per nside-32 pixel -> pixNNNNN_static.txt (objects per deg^2).
Synthetic detections must suffer the same 2-arcsec near-static veto as real ones.
usage: static_density.py outdir pix [pix ...]   (or: static_density.py outdir --lists a.csv b.csv --threads 3)"""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd, healpy as hp
from concurrent.futures import ThreadPoolExecutor
from tap import tap
AREA = hp.nside2pixarea(32, degrees=True)
def density(out, p):
    fn = f'{out}/pix{p:05d}_static.txt'
    if os.path.exists(fn):
        return float(open(fn).read())
    pn = hp.ring2nest(32, int(p)); ch = ','.join(map(str, hp.nest2ring(256, np.arange(pn * 64, pn * 64 + 64))))
    n = int(tap(f'SELECT count(*) FROM nsc_dr2.object WHERE ring256 IN ({ch}) AND deltamjd >= 1', timeout=1800).split()[1])
    d = n / AREA
    open(fn + '.tmp', 'w').write(f'{d:.1f}\n'); os.rename(fn + '.tmp', fn)
    return d
if __name__ == '__main__':
    out = sys.argv[1]
    if sys.argv[2] == '--lists':
        i = sys.argv.index('--threads'); thr = int(sys.argv[i + 1])
        pix = pd.concat([pd.read_csv(f) for f in sys.argv[3:i]]).pix.drop_duplicates().values
        t0 = time.time()
        def job(p):
            try:
                d = density(out, p); print(f'pix {p} {d:.0f}/deg2 {time.time()-t0:.0f}s', flush=True)
            except Exception as e:
                print('FAILED', p, str(e)[:150], flush=True)
        with ThreadPoolExecutor(thr) as ex: list(ex.map(job, pix))
        print('done', flush=True)
    else:
        for p in sys.argv[2:]: print(p, density(out, int(p)))
