"""Digital-tracking (shift-and-stack) search of one DECam CCD over one night of the 2019 bulge time series.

Every science exposure (z, r, VR) is resampled onto the first one's pixel grid and has a same-band template
subtracted. The template is the median of the deepest exposures from nights at least 2 days away. The sharper
of the two images is blurred with a Gaussian to match seeing, and a scale is fitted on bright stars. The
difference is matched-filtered into a flux map with its own robust noise; values beyond 5 sigma in a single
exposure are clipped. Each pixel gets its own variance factor from the scatter of its flux over the night
(crowded-field noise is far from uniform), and pixels significant in the zero-velocity stack against that
noise (variables, residuals of bright stars) are removed, since a body moving 0.6"/h or more never stays put.
Then the inverse-variance weighted flux maps are summed along a grid of motions around the ecliptic direction (0.6-5"/h westward, +-1"/h across), the S/N peaks
are merged, and each candidate gets a light curve along its own trajectory: the S/N from the median, from each
half of the night and from each band. Synthetic movers (r = 21.5-24.5, injected into the raw exposures before
anything else) measure the depth. The per-exposure flux maps live in a float16 memmap on disk, so memory stays
near 1 GB whatever the number of exposures.
usage: dtrack.py night ccd out_prefix [n_inject] [tpl_nights comma list]"""
import sys, os, time, json, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd, requests, warnings
from concurrent.futures import ThreadPoolExecutor
from multiprocessing import Pool
from astropy.io import fits
from astropy.wcs import WCS
from astropy.coordinates import SkyCoord
import astropy.units as u
from scipy.ndimage import map_coordinates, gaussian_filter, maximum_filter, binary_dilation, binary_erosion, zoom
warnings.filterwarnings('ignore')

S = '/tmp/claude-0/s/059102681848/scratchpad'
DL = os.environ.get('DT_DL', f'{S}/data/dl_dt'); os.makedirs(DL, exist_ok=True)   # one folder per field
NIGHT, CCD, OUT = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
NINJ = int(sys.argv[4]) if len(sys.argv) > 4 else 0
# defaults: the 2019 bulge time series; other fields via DT_FIELD=ra,dec DT_BANDS=g:0.7,... DT_MINEXP DT_INJ_MAG=lo,hi
FIELD = tuple(float(x) for x in os.environ.get('DT_FIELD', '277.135,-28.30').split(','))
BANDS = {b.split(':')[0]: float(b.split(':')[1]) for b in os.environ.get('DT_BANDS', 'z:-0.45,r:0,VR:0.05').split(',')}
# BANDS gives each band's injected magnitude offset from r (typical TNO colours)
MINEXP = float(os.environ.get('DT_MINEXP', 100))
INJ_MAG = [float(x) for x in os.environ.get('DT_INJ_MAG', '21.5,24.5').split(',')]
THREADS = int(os.environ.get('DT_THREADS', 6))
NTPL = 15
PEAK = float(os.environ.get('DT_PEAK', 5.5))
EX = pd.read_csv(f'{S}/data/exposures_depth_all.csv')
EX['night'] = np.floor(EX.mjd - 0.75).astype(int)
EX = EX[EX['filter'].isin(list(BANDS)) & (EX.exptime >= MINEXP) &
        (np.hypot((EX.ra - FIELD[0]) * np.cos(np.radians(FIELD[1])), EX.dec - FIELD[1]) < 0.03)]
SCI = EX[EX.night == NIGHT].sort_values('mjd')
# downloads, not computing, set the pace when the cutout service is slow: optionally keep only the deepest
# fraction of the night's exposures (depth for a TNO of the assumed colours); 70% costs ~0.1 mag of stack depth
KEEP = float(os.environ.get('DT_KEEP', 1))
if KEEP < 1:
    SCI = SCI.loc[(SCI.depth95 - SCI['filter'].map(BANDS)).nlargest(int(round(KEEP * len(SCI)))).index].sort_values('mjd')
if len(sys.argv) > 5:
    TN = [int(x) for x in sys.argv[5].split(',')]
else:
    nn = sorted(set(EX.night) - set(range(NIGHT - 1, NIGHT + 2)), key=lambda n: abs(n - NIGHT))
    TN = nn[:4]
TPL = pd.concat([g.sort_values('depth95', ascending=False).head(NTPL) for b, g in EX[EX.night.isin(TN)].groupby('filter')])


BAD = []
FULL = 2046 * 4094 * 4 + 2880   # a complete single-CCD cutout: float32 pixels plus at least one header block
EXT_SHIFT = [0]   # CCDs 2 and 61 were dead in some years and the processed files then omit them: HDU n is not CCDNUM n


def fetch(expo):
    f = f'{DL}/{expo}_{CCD}.fits'
    if os.path.exists(f) and os.path.getsize(f) >= FULL:
        return f
    ext = CCD - EXT_SHIFT[0]
    for k in range(4):
        try:
            r = requests.get(f'https://datalab.noirlab.edu/svc/cutout?col=&siaRef={expo}.fits.fz&extn={ext}', timeout=300)
            if r.ok and r.content[:6] == b'SIMPLE':
                h = fits.Header.fromstring(r.content[:2880 * 30].decode('ascii', 'replace'), sep='')
                got = h.get('CCDNUM')
                if got == CCD and h.get('NAXIS1') == 2046 and len(r.content) >= FULL:
                    # the night being searched and the next night's prefetch can fetch the same template at once
                    tmp = f'{f}.{os.getpid()}.{threading.get_ident()}.part'
                    open(tmp, 'wb').write(r.content); os.replace(tmp, f); return f
                if isinstance(got, int) and got != CCD and k < 3:
                    ext -= got - CCD; EXT_SHIFT[0] = CCD - ext
                    continue
                if BAD.append(expo) or len(BAD) <= 3:
                    print(f'fetch {expo}: unusable cutout (extn {ext}, CCDNUM {got}, NAXIS1 {h.get("NAXIS1")})', flush=True)
                return None
        except Exception:
            pass
        time.sleep(5 * (k + 1))
    return None


t0 = time.time()
RESUME = os.path.exists(f'{OUT}_sci.csv')
if RESUME:
    SCI = pd.read_csv(f'{OUT}_sci.csv'); H0 = fits.Header.fromtextfile(f'{OUT}_ref.hdr')
    print(f'night {NIGHT} ccd {CCD}: resuming with {len(SCI)} prepared exposures', flush=True)
else:
    with ThreadPoolExecutor(THREADS) as P:
        SCI = SCI.assign(file=list(P.map(fetch, SCI.exposure))).dropna(subset=['file'])
        TPL = TPL.assign(file=list(P.map(fetch, TPL.exposure))).dropna(subset=['file'])
    print(f'night {NIGHT} ccd {CCD}: {len(SCI)} science, {len(TPL)} template exposures (template nights {TN}); download {time.time() - t0:.0f}s', flush=True)
    if os.environ.get('DT_FETCH_ONLY'):
        sys.exit()
    H0 = fits.getheader(SCI.file.iloc[0]); H0.totextfile(f'{OUT}_ref.hdr', overwrite=True)
W0 = WCS(H0)
NY, NX = H0['NAXIS2'], H0['NAXIS1']
TREF = SCI.mjd.median()
c0 = W0.pixel_to_world_values(NX / 2, NY / 2)
J = np.array([np.subtract(W0.pixel_to_world_values(NX / 2 + 1, NY / 2), c0), np.subtract(W0.pixel_to_world_values(NX / 2, NY / 2 + 1), c0)]).T
J[0] *= np.cos(np.radians(c0[1]))                 # rows: east, north (deg); columns: per +x, +y pixel
JI = np.linalg.inv(J)
ec = SkyCoord(c0[0] * u.deg, c0[1] * u.deg).barycentrictrueecliptic
p1 = SkyCoord(ec.lon - 0.05 * u.deg, ec.lat, frame='barycentrictrueecliptic').icrs
p0 = SkyCoord(ec.lon + 0.05 * u.deg, ec.lat, frame='barycentrictrueecliptic').icrs
EU = np.array([(p1.ra.deg - p0.ra.deg) * np.cos(np.radians(c0[1])), p1.dec.deg - p0.dec.deg]); EU /= np.hypot(*EU)
EW = np.array([-EU[1], EU[0]])


def vel_px(uu, ww):
    """sky motion (arcsec/h along the westward ecliptic, across it) -> pixel/h on the reference grid"""
    return JI @ ((uu * EU + ww * EW) / 3600)


rng = np.random.default_rng(NIGHT * 100 + CCD)
INJF = os.environ.get('DT_INJ_FROM')
if INJF:
    # the same synthetic objects as an earlier night's run, carried forward on straight sky tracks
    I0 = pd.read_csv(f'{INJF}_inj.csv'); M0 = json.load(open(f'{INJF}_meta.json'))
    ra0, de0 = WCS(fits.Header.fromtextfile(f'{INJF}_ref.hdr')).pixel_to_world_values(I0.x0.values, I0.y0.values)
    INJ = pd.DataFrame(dict(ra0=ra0, de0=de0, t0=M0['tref'], u=I0.u, w=I0.w, mag=I0.mag)); NINJ = len(INJ)
else:
    x0, y0 = rng.uniform(300, NX - 300, NINJ), rng.uniform(300, NY - 300, NINJ)
    ra0, de0 = W0.pixel_to_world_values(x0, y0)
    INJ = pd.DataFrame(dict(ra0=ra0, de0=de0, t0=TREF, u=rng.uniform(0.8, 4.8, NINJ), w=rng.uniform(-0.8, 0.8, NINJ),
                            mag=rng.uniform(INJ_MAG[0], INJ_MAG[1], NINJ)))


def inj_pos(t):
    dt = (t - INJ.t0.values) * 24
    e = (INJ.u.values * EU[0] + INJ.w.values * EW[0]) * dt / 3600; n = (INJ.u.values * EU[1] + INJ.w.values * EW[1]) * dt / 3600
    return INJ.ra0.values + e / np.cos(np.radians(INJ.de0.values)), INJ.de0.values + n


if NINJ:
    INJ['x0'], INJ['y0'] = W0.world_to_pixel_values(*inj_pos(TREF))


def grid_map(w):
    """pixel coordinates in image w of every reference pixel (from a coarse grid, the mapping is smooth)"""
    ys, xs = np.linspace(0, NY - 1, 65), np.linspace(0, NX - 1, 33)
    X, Y = np.meshgrid(xs, ys)
    ra, de = W0.pixel_to_world_values(X, Y)
    px, py = w.world_to_pixel_values(ra, de)
    fy = (NY - 1) / 64; fx = (NX - 1) / 32
    YY, XX = np.mgrid[0:NY, 0:NX].astype(np.float32)
    PX = map_coordinates(px, [YY / fy, XX / fx], order=1); PY = map_coordinates(py, [YY / fy, XX / fx], order=1)
    return PX, PY


def load(f, band, mjd, inject):
    h = fits.open(f)[0]; img = h.data.astype(np.float32); w = WCS(h.header)
    zp = h.header.get('MAGZERO') or 30.0; fw = h.header.get('FWHM') or 5.0; sat = h.header.get('SATURATA') or 4e4
    bad = ~np.isfinite(img) | (img > 0.8 * sat)
    if inject and NINJ:
        s = fw / 2.355
        px, py = w.world_to_pixel_values(*inj_pos(mjd))
        yy, xx = np.mgrid[-12:13, -12:13]
        for x, y, m in zip(px, py, INJ.mag + BANDS[band]):
            ix, iy = int(round(x)), int(round(y))
            if 12 <= ix < img.shape[1] - 12 and 12 <= iy < img.shape[0] - 12:
                g = np.exp(-((xx + ix - x) ** 2 + (yy + iy - y) ** 2) / (2 * s * s)) / (2 * np.pi * s * s)
                img[iy - 12:iy + 13, ix - 12:ix + 13] += 10 ** (-0.4 * (m - zp)) * g
    img = (img - np.nanmedian(img[~bad])) * 10 ** (-0.4 * (zp - 25.0)); img[bad] = np.nan
    PX, PY = grid_map(w)
    out = map_coordinates(img, [PY, PX], order=1, cval=np.nan)
    out[(PX < 2) | (PY < 2) | (PX > img.shape[1] - 3) | (PY > img.shape[0] - 3)] = np.nan
    return out, fw


T, TFW = {}, {}


def prep_tpl(a):
    i, r, path = a
    img, fw = load(r['file'], r['filter'], r['mjd'], False)
    out = np.load(path, mmap_mode='r+'); out[i] = img; out.flush(); del out
    return fw


def robust_sd(a):
    a = a[np.isfinite(a)]
    a = a[::max(1, len(a) // 400000)]
    return 1.4826 * np.median(np.abs(a - np.median(a)))


def prep_sci(a):
    i, r = a
    img, fw = load(r['file'], r['filter'], r['mjd'], True)
    tp, tfw = T[r['filter']], TFW[r['filter']]
    ok = binary_erosion(np.isfinite(img) & np.isfinite(tp), iterations=6)
    img, tp = np.nan_to_num(img), np.nan_to_num(tp)
    s_s, s_t = fw / 2.355, tfw / 2.355
    if s_s > s_t:
        tp = gaussian_filter(tp, np.sqrt(s_s ** 2 - s_t ** 2)); s_eff = s_s
    else:
        img = gaussian_filter(img, np.sqrt(s_t ** 2 - s_s ** 2)); s_eff = s_t
    hi = ok & (tp > np.percentile(tp[ok], 95)) & (tp < np.percentile(tp[ok], 99.5))
    a = np.median(img[hi] / tp[hi])
    d = img - a * tp
    d[~ok] = 0
    bk = zoom(np.nan_to_num(np.array([[np.median(d[i:i + 128, j:j + 128]) for j in range(0, NX, 128)] for i in range(0, NY, 128)])),
              (NY / np.ceil(NY / 128), NX / np.ceil(NX / 128)), order=1)[:NY, :NX]
    d -= bk
    f = gaussian_filter(d, s_eff) * (4 * np.pi * s_eff ** 2)       # matched-filter flux estimate of a point source
    bright = binary_dilation(tp > np.percentile(tp[ok], 99.7), iterations=4)
    f[~ok | bright] = np.nan
    sd = robust_sd(f)
    f = np.clip(np.nan_to_num(f), -5 * sd, 5 * sd)
    out = np.load(PSIF, mmap_mode='r+'); out[i] = (f / sd ** 2).astype(np.float16); out.flush(); del out
    return 1 / sd ** 2, a, sd


PSIF = f'{OUT}_psi.npy'
if not RESUME:
    t1 = time.time()
    for b, g in TPL.groupby('filter'):
        tf = f'{OUT}_tpl_{b}.npy'
        np.lib.format.open_memmap(tf, mode='w+', dtype=np.float32, shape=(len(g), NY, NX)).flush()
        with Pool(2) as P:
            fws = P.map(prep_tpl, [(i, r, tf) for i, r in enumerate(g.to_dict('records'))])
        TFW[b] = float(np.median(fws))
        st = np.load(tf, mmap_mode='r')
        T[b] = np.empty((NY, NX), np.float32)
        for y in range(0, NY, 256):
            T[b][y:y + 256] = np.nanmedian(st[:, y:y + 256], axis=0)
        del st; os.remove(tf)
    SCI = SCI[SCI['filter'].isin(T)].reset_index(drop=True)
    np.lib.format.open_memmap(PSIF, mode='w+', dtype=np.float16, shape=(len(SCI), NY, NX)).flush()
    print(f'templates built {time.time() - t1:.0f}s', flush=True)
    t1 = time.time()
    with Pool(2) as P:
        res = P.map(prep_sci, list(enumerate(SCI.to_dict('records'))), chunksize=4)
    SCI = SCI.assign(wt=[x[0] for x in res], scale=[x[1] for x in res], sd=[x[2] for x in res])
    SCI[['exposure', 'filter', 'mjd', 'exptime', 'wt', 'scale', 'sd']].to_csv(f'{OUT}_sci.csv', index=False)
    del res, T
    print(f'science prepared {time.time() - t1:.0f}s; flux-map noise median {SCI.sd.median():.2f} (ZP 25), '
          f'5-sigma single exposure {25 - 2.5 * np.log10(5 * SCI.sd.median()):.2f}', flush=True)
WT = SCI.wt.values; DTH = (SCI.mjd.values - TREF) * 24
A = np.column_stack([vel_px(1, 0), vel_px(0, 1)])         # pixel/h per unit of (u, w)
json.dump(dict(night=NIGHT, ccd=CCD, tref=TREF, A=A.tolist(), nx=NX, ny=NY), open(f'{OUT}_meta.json', 'w'))
PSI = np.load(PSIF, mmap_mode='r+')


def stack(vx, vy, idx=None):
    acc = np.zeros((NY, NX), np.float32); wsum = 0.0
    for k in (range(len(PSI)) if idx is None else idx):
        dx, dy = int(round(vx * DTH[k])), int(round(vy * DTH[k]))
        ya, yb, xa, xb = max(0, -dy), min(NY, NY - dy), max(0, -dx), min(NX, NX - dx)
        acc[ya:yb, xa:xb] += PSI[k][ya + dy:yb + dy, xa + dx:xb + dx]
        wsum += WT[k]
    return acc / np.sqrt(wsum)


GF = f'{OUT}_g.npy'
if not os.path.exists(GF):
    # In a crowded field the difference images scatter several times more near stars than on sky, so one noise
    # level per exposure is wrong for most pixels. Each pixel gets a variance factor: the median over 6 time bins
    # of its mean-square per-exposure S/N. A body moving 0.6"/h or faster crosses a pixel within 2 bins, so it
    # cannot raise the median. Pixels then carry inverse-variance weight instead of being masked outright;
    # only residuals significant in the zero-velocity stack against their own noise are removed.
    # a flux-map value of exactly 0 means no data (outside that exposure's footprint, or a bright-star core),
    # so the mean square is over valid samples only; otherwise half-covered pixels would look quiet and get
    # twice their proper weight
    tb = np.minimum((np.argsort(np.argsort(DTH)) * 6) // len(DTH), 5)
    msq = np.zeros((6, NY, NX), np.float32); nv = np.zeros((NY, NX), np.float32)
    for b in range(6):
        kk = np.nonzero(tb == b)[0]; nb = np.zeros((NY, NX), np.float32)
        for k in kk:
            p = PSI[k].astype(np.float32); a = np.clip(p * SCI.sd.values[k], -5, 5); msq[b] += a * a; nb += p != 0
        msq[b] /= np.maximum(nb, 1); nv += nb
    v = gaussian_filter(np.median(msq, axis=0), 1.5); del msq, nb
    st0 = stack(0, 0); n0 = robust_sd(st0[400:-400, 400:-400])
    static = binary_dilation(np.abs(st0) > 4 * n0 * np.sqrt(np.clip(v, 0.7, None)), iterations=3)
    g = 1 / np.clip(v, 0.7, None)
    g[static | (v > 30) | (nv < 0.25 * len(PSI))] = 0
    np.save(GF, g.astype(np.float16))
    print(f'weights: {np.mean(g == 0) * 100:.1f}% of pixels removed (static {np.mean(static) * 100:.1f}%); variance factor '
          f'median {np.median(v):.2f}, >2 for {np.mean(v > 2) * 100:.0f}%, >5 for {np.mean(v > 5) * 100:.0f}% of pixels; '
          f'mean weight {g.mean():.2f}', flush=True)
    del st0, static, v
PSI = np.load(PSIF, mmap_mode='r')
G = np.load(GF).astype(np.float32)
NY2, NX2 = NY // 2, NX // 2
PBF = f'{OUT}_psibw.npy'
if not os.path.exists(PBF):
    PB = np.lib.format.open_memmap(PBF + '.part', mode='w+', dtype=np.float16, shape=(len(PSI), NY2, NX2))
    for k in range(len(PSI)):
        PB[k] = (PSI[k] * G)[:NY2 * 2, :NX2 * 2].astype(np.float32).reshape(NY2, 2, NX2, 2).mean(axis=(1, 3))
    PB.flush(); del PB; os.replace(PBF + '.part', PBF)
PB = np.load(PBF, mmap_mode='r')
KB = G[:NY2 * 2, :NX2 * 2].reshape(NY2, 2, NX2, 2).mean(axis=(1, 3))


def stack_b(vx, vy):
    # inverse-variance stack: psi * g = flux / variance, and aw is the summed inverse variance at each pixel
    acc = np.zeros((NY2, NX2), np.float32); aw = np.zeros((NY2, NX2), np.float32)
    for k in range(len(PB)):
        dx, dy = int(round(vx * DTH[k] / 2)), int(round(vy * DTH[k] / 2))
        ya, yb, xa, xb = max(0, -dy), min(NY2, NY2 - dy), max(0, -dx), min(NX2, NX2 - dx)
        acc[ya:yb, xa:xb] += PB[k][ya + dy:yb + dy, xa + dx:xb + dx]
        aw[ya:yb, xa:xb] += WT[k] * KB[ya + dy:yb + dy, xa + dx:xb + dx]
    ok = aw > 0.1 * WT.sum()
    sn = np.zeros_like(acc); sn[ok] = acc[ok] / np.sqrt(aw[ok])
    return sn, ok


MARG = 100
UU = np.arange(0.6, 5.01, 0.25); WW = np.arange(-1.0, 1.01, 0.25)
if not os.path.exists(f'{OUT}_peaks.csv'):
    cand = []
    t1 = time.time()
    for uu in UU:
        for ww in WW:
            vx, vy = vel_px(uu, ww)
            sn, ok = stack_b(vx, vy)
            sub, oks = sn[MARG:-MARG, MARG:-MARG], ok[MARG:-MARG, MARG:-MARG]
            nz = robust_sd(sub[oks]); sub = sub / nz
            pk = (sub == maximum_filter(sub, 4)) & (sub > PEAK)
            for y, x in zip(*np.nonzero(pk)):
                cand.append((2 * (x + MARG) + 0.5, 2 * (y + MARG) + 0.5, uu, ww, vx, vy, float(sub[y, x]), nz))
    print(f'{len(UU) * len(WW)} motions searched {time.time() - t1:.0f}s; {len(cand)} raw peaks', flush=True)
    C = pd.DataFrame(cand, columns=['x', 'y', 'u', 'w', 'vx', 'vy', 'snr', 'norm']).sort_values('snr', ascending=False)
    keep, cells = [], {}
    for r in C.itertuples(index=False):
        cx, cy = int(r.x // 6), int(r.y // 6)
        near = [k for i in (-1, 0, 1) for j in (-1, 0, 1) for k in cells.get((cx + i, cy + j), [])]
        if all(np.hypot(r.x - k.x, r.y - k.y) > 6 for k in near):
            keep.append(r); cells.setdefault((cx, cy), []).append(r)
    pd.DataFrame(keep, columns=C.columns).to_csv(f'{OUT}_peaks.csv', index=False)
    if NINJ:
        INJ.to_csv(f'{OUT}_inj.csv', index=False)
import dt_vet
dt_vet.vet(OUT)
print(f'total {time.time() - t0:.0f}s')
