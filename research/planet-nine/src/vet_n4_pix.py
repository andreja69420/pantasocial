"""Pixel-level vetting of the 4-night DECam tracks. A pixel adds its 4-night completeness to the search only if every
real 4-night track in it is rejected: by the missing-nights test (vet_n4.py) or, failing that, by the Planet Nine-like
orbit test (vet_n4_p9.py). Tracks are taken in random order and a pixel stops at the first track that passes both,
since one such track already leaves the pixel unresolved. Results are appended pixel by pixel, so the run can resume.
usage: vet_n4_pix.py pixels.csv out_prefix [nproc]"""
import sys, os, zlib; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
from multiprocessing import Pool
import vet_n4 as v4, vet_n4_p9 as v9
D = v4.D
COLS = ['pix', 'ids', 'ra', 'dec', 'r', 'rms', 'mag', 'deep_nights', 'seen', 'p_night', 'pval', 'missing_nights', 'p9_orbit', 'p9_score']


def run(args):
    pix, T = args
    o = pd.read_csv(f'{D}/pix/pix{pix:05d}.csv.gz'); o['id'] = o.id.astype(str); o = o.drop_duplicates('id').set_index('id')
    rows = []; stop = ''
    for d, g in T.groupby('dir', sort=False):
        for v in v4.iter_pixel(d, pix, g):
            t = g[g.ids == v['ids']].iloc[0]
            survive = not (v.get('pval', np.nan) < 1e-3)
            v['missing_nights'] = 'survives' if survive else 'REJECT'
            if survive:
                det = o.loc[t.ids.split(';')].reset_index().sort_values('mjd').reset_index(drop=True)
                X = np.array([float(x) for x in t.X.split(';')]); V = np.array([float(x) for x in t.V.split(';')])
                try:
                    ok, sc, k = v9.p9_test(det, X, V, t.t, np.random.default_rng(zlib.crc32(t.ids.encode())), v9.NR)
                except Exception:
                    ok, sc, k = True, np.nan, -1
                v['p9_orbit'] = 'fits' if ok else 'REJECT'; v['p9_score'] = round(float(sc), 3)
                if ok: stop = t.ids
            rows.append(v)
            if stop: break
        if stop: break
    return pix, len(T), rows, stop


if __name__ == '__main__':
    PX = pd.read_csv(sys.argv[1]).pix.astype(int).tolist(); PRE = sys.argv[2]; NP = int(sys.argv[3]) if len(sys.argv) > 3 else 3
    fpix, ftr = PRE + '_pixels.csv', PRE + '_tracks.csv'
    done = set(pd.read_csv(fpix).pix) if os.path.exists(fpix) else set()
    T = pd.read_csv(f'{D}/final_real_tracks_n4.csv'); T = T[T.nights == 4]
    T['k'] = T.dir.str.rstrip('/').str.endswith('pix1').astype(int)       # prefer the 2" run's row: lower p_night, harder to reject
    T = T.sort_values('k').drop_duplicates('ids')
    jobs = []
    for p in PX:
        if p in done or not os.path.exists(f'{D}/pix/pix{p:05d}.csv.gz'): continue
        g = T[T.pix == p]
        if len(g): jobs.append((p, g.sample(frac=1, random_state=p)))
    print(f'{len(jobs)} pixels to vet ({sum(len(g) for _, g in jobs)} tracks)', flush=True)
    with Pool(NP) as pool:
        for pix, n, rows, stop in pool.imap_unordered(run, jobs):
            R = pd.DataFrame(rows).reindex(columns=COLS)
            R.to_csv(ftr, mode='a', header=not os.path.exists(ftr), index=False)
            pd.DataFrame([dict(pix=pix, n_tracks=n, n_tested=len(rows), resolved=not stop, stop_ids=stop)]).to_csv(
                fpix, mode='a', header=not os.path.exists(fpix), index=False)
            print(f'pix {pix}: {n} tracks, tested {len(rows)}, {"resolved" if not stop else "UNRESOLVED"}', flush=True)
    print('VET N4 DONE', flush=True)
