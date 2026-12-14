"""Search the prepared ZTF one-night alert objects (bulge pixels) for objects at 25-110 au.
usage: run_ztf_tno.py out.csv [nproc] [center pixels comma list]"""
import sys, os, glob, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd, healpy as hp
from multiprocessing import Pool
import tlink as tl, orbit as ob
S = '/tmp/claude-0/s/059102681848/scratchpad'
OUT = sys.argv[1] if __name__ == '__main__' else None
NP = int(sys.argv[2]) if __name__ == '__main__' and len(sys.argv) > 2 else 4
W, STEP = float(os.environ.get('TNO_W', 60.0)), float(os.environ.get('TNO_STEP', 12.0))
STEP40 = float(os.environ.get('TNO_STEP40', 1.0))
RMS_MAX = float(os.environ.get('TNO_RMS', 0.6)); MIN_N = int(os.environ.get('TNO_MINN', 4))
DT_MIN = float(os.environ.get('TNO_DTMIN', 4.0))
SCREEN = float(os.environ.get('TNO_SCREEN', 1.2))     # arcsec; 0 turns the line screen off
MIN_DET = int(os.environ.get('TNO_MINDET', 0))   # if set, a track needs this many detections or nights (dense DECam fields)
ANCHOR = os.environ.get('TNO_ANCHOR', '0') == '1'   # every pair must include a detection with a same-night companion
TOL_POS = float(os.environ.get('TNO_TOLPOS', 25.0)); TOL_VEL = float(os.environ.get('TNO_TOLVEL', 300.0))
DET = None
NSC_PIX = [int(x) for x in os.environ.get('TNO_NSC_PIX', '').split(',') if x]


SRC = os.environ.get('TNO_SRC', 'ztf')
ZDIR = os.environ.get('TNO_ZTF_DIR', f'{S}/data/ztf')


def load_nsc(f):
    D = pd.read_csv(f, usecols=['id', 'ra', 'dec', 'mjd', 'gmag', 'rmag', 'imag', 'zmag', 'ymag', 'flags', 'fwhm', 'near_static'])
    D = D[(D.near_static.astype(str).str[0] == 'f') & (D['flags'] == 0)]
    m = D[['gmag', 'rmag', 'imag', 'zmag', 'ymag']].replace(99.99, np.nan)
    D = D.assign(mag=m.min(axis=1))
    D = D[D.mag.notna() & (D.fwhm < 4) & (D.fwhm > 0.5)]     # below 0.5" is narrower than any seeing: cosmic rays, hot pixels
    return D[['id', 'ra', 'dec', 'mjd', 'mag']]


def load():
    fs = sorted(glob.glob(f'{ZDIR}/pix?????.csv.gz')) if SRC == 'ztf' else \
        [f'{S}/data/pix/pix{p:05d}.csv.gz' for p in NSC_PIX]
    L = []
    for f in fs:
        D = pd.read_csv(f, usecols=['id', 'ra', 'dec', 'mjd']) if SRC == 'ztf' else load_nsc(f)
        if len(D) == 0:
            continue
        D['pix'] = int(os.path.basename(f)[3:8]); L.append(D)
    D = pd.concat(L, ignore_index=True).drop_duplicates('id')
    for k in ('ra', 'dec', 'mjd'):
        D[k] = D[k].astype(float)
    D['night'] = np.floor(D.mjd - 0.75).astype(int)
    return D


def block(c):
    pixs = set(D_PIX) & ({c} | set(int(p) for p in hp.get_all_neighbours(32, c) if p >= 0))
    return DET[DET.pix.isin(pixs)]


def search_window(w, s0, lam0, bet0, c, grid):
    """Every accepted track in one window w (detections on nights s0 .. s0+W, index reset)."""
    tref = s0 + W / 2
    seen = {}
    anc = tl.anchors(w) if ANCHOR else None
    if anc is not None and anc.sum() == 0:
        return []
    for d in grid:
        for idx in tl.link_window(w, d, lam0, bet0, tref, min_nights=MIN_N, dt_min=DT_MIN, dt_max=W,
                                  tol_pos=TOL_POS, tol_vel=TOL_VEL, anchor=anc):
            key = tuple(np.sort(idx).tolist())     # ids are unique, so row positions identify the cluster
            seen.setdefault(key, []).append(d)
    kept = sorted(seen, key=len, reverse=True)
    found = []; tried = set(); res = []
    for kk in kept:
        if MIN_DET and len(kk) < MIN_DET:      # prefit only removes detections, so this cluster can't reach MIN_DET
            continue
        ds = seen[kk]; d0 = float(np.median(ds))
        idx = np.array(kk)
        idx = tl.prefit(w, idx, d0, lam0, bet0, MIN_N)
        if idx is None:
            continue
        if MIN_DET and len(idx) < MIN_DET and len(np.unique(w.night.values[idx])) < MIN_DET:
            continue
        # many clusters reduce to the same detections; the line screen removes most chance alignments before the
        # slow orbit fit (synthetic DECam objects and Quaoar in ZTF stay below 0.5")
        key = (tuple(tl.thin(w, idx).tolist()), round(d0, 1))
        if key in tried:
            continue
        tried.add(key)
        if SCREEN and tl.screen_line(w, idx, d0, lam0, bet0, MIN_N, tol=SCREEN) is None:
            continue
        f = tl.fit_clip(w, idx, d0, RMS_MAX, MIN_N)
        if f is None:
            continue
        rms, X, V, t0f, idx2, rr = f
        if MIN_DET and len(idx2) < MIN_DET and len(np.unique(w.night.values[idx2])) < MIN_DET:
            continue
        r = np.linalg.norm(X); v2 = (V ** 2).sum()
        energy = v2 / 2 - ob.GM / r
        if not (20 < r < 160) or energy >= 0:
            continue
        el = ob.elements(X, V)
        sub = w.iloc[idx2]
        sid = set(sub.id)
        if any(len(sid & f) >= 0.5 * len(sid) for f in found):
            continue
        found.append(sid)
        res.append(dict(center=c, win=int(s0), d0=d0, nd=len(ds), r=r, rms=rms, n=len(idx2),
                        nights=sub.night.nunique(), arc=sub.mjd.max() - sub.mjd.min(),
                        ra=sub.ra.mean(), dec=sub.dec.mean(), mjd0=sub.mjd.min(),
                        a=el[0], e=el[1], inc=el[2], ids=';'.join(sub.id.values)))
    return res


def run_center(c):
    t0 = time.time()
    B = block(c)
    ra0, dec0 = hp.pix2ang(32, c, lonlat=True)
    lam0, bet0 = tl.ecl_of(ra0, dec0)
    nights = np.sort(B.night.unique())
    res = []; nwin = 0
    k = 0
    grid = tl.d_grid(step40=STEP40)
    while k < len(nights):
        s0 = nights[k]
        inw = nights[(nights >= s0) & (nights < s0 + W)]
        if len(inw) < MIN_N:
            k += 1; continue
        nwin += 1
        w = B[(B.night >= s0) & (B.night < s0 + W)].reset_index(drop=True)
        res += search_window(w, s0, lam0, bet0, c, grid)
        k = np.searchsorted(nights, s0 + STEP)
    return c, res, nwin, time.time() - t0


def init(D, pixs):
    global DET, D_PIX
    DET, D_PIX = D, pixs


if __name__ == '__main__':
    D = load()
    pixs = sorted(D.pix.unique())
    if len(sys.argv) > 3:
        centers = [int(x) for x in sys.argv[3].split(',') if x]
    else:
        T = pd.DataFrame({'pix': pixs})
        ra, dec = hp.pix2ang(32, T.pix.values, lonlat=True)
        T['beta'] = [tl.ecl_of(a, b)[1] for a, b in zip(ra, dec)]
        centers = T[T.beta.abs() < 12].pix.tolist()
    done = set()
    if os.path.exists(OUT + '.done'):
        done = {int(x) for x in open(OUT + '.done').read().split()}
    centers = [c for c in centers if c not in done]
    print(f'{len(D)} detections, {len(centers)} centers', flush=True)
    with Pool(NP, initializer=init, initargs=(D, pixs)) as P:
        for c, res, nwin, dt in P.imap_unordered(run_center, centers):
            if res:
                pd.DataFrame(res).to_csv(OUT, mode='a', header=not os.path.exists(OUT), index=False)
            open(OUT + '.done', 'a').write(f'{c}\n')
            print(f'center {c}: windows {nwin}, tracks {len(res)}, {dt:.0f}s', flush=True)
    print('ALL DONE', flush=True)
