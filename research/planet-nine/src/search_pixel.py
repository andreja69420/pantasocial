"""Search one downloaded sky pixel for distant slow movers, with synthetic-P9 injection.

usage: search_pixel.py pixfile.csv.gz exposures.csv [n_inject]

Real detections = NSC DR2 objects whose detections all fall within one night.
Synthetic Planet Nines from the Brown & Batygin reference population that lie in
this pixel are observed through the real exposure list (centre within 1.0 deg,
90% fill factor for CCD gaps, per-band depth), added to the detection list, and
the linker is run on the combined list. A synthetic body counts as recovered
when one accepted track contains >= 4 of its detections and no more than one
real detection.
"""
import sys, os, time, warnings, signal
warnings.filterwarnings("ignore")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd, healpy as hp
np.seterr(all="ignore")
from multiprocessing import Pool
from astropy.time import Time
import orbit as ob, linker as lk, static_density as sd

MIN_NIGHTS, MIN_SEASONS, RMS_MAX = 4, 2, 0.45
SINGLE_SEASON_NIGHTS, SINGLE_SEASON_RMS = 5, 0.3
MAX_DET = int(os.environ.get('P9_MAX_DET', 80000))
MAG_FLOOR = float(os.environ.get('P9_MAG_FLOOR', 20.5))
VETO = float(os.environ.get('P9_VETO_ARCSEC', 2.0))     # must match the radius used for near_static in pixel_pull.py
AVAIL = float(os.environ.get('P9_AVAIL', 0.9))     # chance a covered, deep-enough exposure yields a usable detection
SCRAMBLE = int(os.environ.get('P9_SCRAMBLE', 0))   # >0: false-positive control, whole nights moved to other nights' epochs, no injections
# linker settings (env overrides only for speed tests)
VFAC = float(os.environ.get('P9_VFAC', 1.05)); DT_MAX = float(os.environ.get('P9_DT_MAX', 150))
DSTEP = float(os.environ.get('P9_DSTEP', 5e-5)); DMIN = float(os.environ.get('P9_DMIN', 280))
SOLAR = {'g': 0.27, 'r': -0.17, 'i': -0.27, 'z': -0.30, 'Y': -0.32, 'y': -0.32}   # band - V for solar colours
FALLBACK_DEPTH = {'g': 23.6, 'r': 23.4, 'i': 22.9, 'z': 22.3, 'Y': 21.0, 'y': 21.0, 'VR': 23.8}


def load(pixfile):
    o = pd.read_csv(pixfile)
    for b in 'grizy':
        o[b + 'mag'] = o[b + 'mag'].where(o[b + 'mag'] < 50)
    o['mag'] = o[['gmag', 'rmag', 'imag', 'zmag', 'ymag']].min(axis=1)
    o = o[o.mag < 24.0].copy()
    if 'near_static' in o:
        o = o[~o.near_static.astype(str).str.lower().isin(['t', 'true', '1'])]
    o['night'] = np.floor(o.mjd - 0.5).astype(int)
    o['src'] = -1
    return o[['id', 'mjd', 'ra', 'dec', 'mag', 'night', 'src']].reset_index(drop=True)


def season(mjd):
    return np.floor((mjd - 51544.5 + 150) / 365.25).astype(int)


def elements_to_state(row, t_epoch_mjd=58270.5):
    """Reference-population heliocentric ecliptic elements -> barycentric-ish ICRS state (au, au/yr)."""
    a, e, inc = row.a, row.e, np.radians(row.inc)
    Om, varpi, M = np.radians(row.Omega), np.radians(row.varpi), np.radians(row.M)
    w = varpi - Om
    E = M
    for _ in range(50):
        E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    nu = 2 * np.arctan2(np.sqrt(1 + e) * np.sin(E / 2), np.sqrt(1 - e) * np.cos(E / 2))
    r = a * (1 - e * np.cos(E))
    p = a * (1 - e * e)
    mu = ob.GM_SUN
    rp = np.array([r * np.cos(nu), r * np.sin(nu), 0.0])
    vp = np.sqrt(mu / p) * np.array([-np.sin(nu), e + np.cos(nu), 0.0])
    cO, sO, ci, si, cw, sw = np.cos(Om), np.sin(Om), np.cos(inc), np.sin(inc), np.cos(w), np.sin(w)
    R = np.array([[cO * cw - sO * sw * ci, -cO * sw - sO * cw * ci, sO * si],
                  [sO * cw + cO * sw * ci, -sO * sw + cO * cw * ci, -cO * si],
                  [sw * si, cw * si, ci]])
    eps = np.radians(23.4392911)
    Q = np.array([[1, 0, 0], [0, np.cos(eps), -np.sin(eps)], [0, np.sin(eps), np.cos(eps)]])
    from astropy.coordinates import get_body_barycentric
    sun = get_body_barycentric('sun', Time(t_epoch_mjd, format='mjd')).xyz.to('au').value
    return Q @ (R @ rp) + sun, Q @ (R @ vp)


def synth_detections(row, exp, rng, k, pix, p_keep):
    X, V = elements_to_state(row)
    t = Time(exp.mjd.values, format='mjd')
    E = lk.earth_interp(exp.mjd.values)
    dt = (exp.mjd.values - 58270.5) / 365.25
    n = len(exp)
    r = ob.kepler_vec(np.repeat(X[None], n, 0), np.repeat(V[None], n, 0), dt)
    lt = np.linalg.norm(r - E, axis=1) / ob.C_AU_YR
    r = ob.kepler_vec(np.repeat(X[None], n, 0), np.repeat(V[None], n, 0), dt - lt)
    ra, de = ob.radec(r - E)
    sep = np.degrees(np.arccos(np.clip(np.einsum('ij,ij->i', ob.unit(ra, de), ob.unit(exp.ra.values, exp.dec.values)), -1, 1)))
    rr = np.linalg.norm(r, axis=1); dd = np.linalg.norm(r - E, axis=1)
    V_now = row.V + 5 * np.log10(rr * dd / (row.R * row.R))       # reference V is at the 2018 epoch distance
    band = exp['filter'].str[0].values
    mag = V_now + np.array([SOLAR.get(b, 0.0) for b in band])
    depth = exp.depth.values
    seen = (sep < exp.fov.values) & (rng.random(n) < AVAIL) & (mag < depth - 0.3)
    if not seen.any():
        return None
    # centroid noise ~0.6 FWHM/SNR per axis (SNR=5 at the 95% depth) plus a 0.02" floor
    fw = exp['fwhm'].fillna(1.1).values[seen] if 'fwhm' in exp else np.full(seen.sum(), 1.1)
    sig = np.hypot(0.02, 0.6 * fw / (5 * 10 ** (0.4 * (depth[seen] - mag[seen]))))
    s = pd.DataFrame({'mjd': exp.mjd.values[seen], 'ra': ra[seen] + rng.normal(0, 1, seen.sum()) * sig / 3600 / np.cos(np.radians(de[seen])),
                      'dec': de[seen] + rng.normal(0, 1, seen.sum()) * sig / 3600, 'mag': mag[seen]})
    s['night'] = np.floor(s.mjd - 0.5).astype(int)
    s = s.sort_values('mag').groupby('night').first().reset_index()     # one merged NSC object per night
    # real data: only objects inside this pixel, minus those within 2" of a static source (near_static veto)
    s = s[(hp.ang2pix(32, s.ra.values, s.dec.values, lonlat=True) == pix) & (rng.random(len(s)) < p_keep)].reset_index(drop=True)
    if not len(s):
        return None
    s['id'] = [f'syn{k}_{j}' for j in range(len(s))]
    s['src'] = k
    return s[['id', 'mjd', 'ra', 'dec', 'mag', 'night', 'src']]


def run_linker(det, ra0, dec0, dmin=None, dmax=1400.0):
    dmin = dmin or DMIN
    tref = float(np.median(det.mjd))
    grid = 1.0 / np.arange(1 / dmin, 1 / dmax, -DSTEP)
    global _det
    _det = det
    with Pool(4, initializer=_init, initargs=(det, ra0, dec0, tref)) as p:
        res = p.map(_work, grid, chunksize=4)
    seen = {}
    for d, cls in res:
        for c in cls:
            if c not in seen:
                seen[c] = d
    items = list(seen.items())
    with Pool(4, initializer=_init, initargs=(det, ra0, dec0, tref)) as p:
        fits = p.map(_fit, items, chunksize=16)
    return [f for f in fits if f is not None]


def _init(det, ra0, dec0, tref):
    signal.signal(signal.SIGTERM, signal.SIG_DFL)
    global G, NIGHT_MJD
    G = (det, ra0, dec0, tref)
    NIGHT_MJD = det.groupby('night').mjd.median()


def _work(d):
    det, ra0, dec0, tref = G
    return d, [tuple(c) for c in lk.link(det, d, ra0, dec0, tref, dt_max=DT_MAX, vmax=VFAC * np.sqrt(2) * 360 / d**1.5 * 3600, min_nights=MIN_NIGHTS)]


def _clip(det, idx, rms, X, V, t, r):
    """Drop detections far off the orbit (chance background objects picked up by linking or extension), refit."""
    for _ in range(3):
        n = len(idx)
        if n <= 5:
            break
        res = np.hypot(r[:n], r[n:])
        j = int(np.argmax(res))
        if res[j] <= max(1.0, 4 * np.median(res)):
            break
        idx2 = np.delete(idx, j)
        rms2, X2, V2, t2, r2 = lk.fit_orbit(det, idx2, float(np.linalg.norm(X)))
        if not np.isfinite(rms2):
            break
        idx, rms, X, V, t, r = idx2, rms2, X2, V2, t2, r2
    return idx, rms, X, V, t, r


def _fit(item):
    det, *_ = G
    c, d = item
    idx = np.array(c)
    try:
        rms, X, V, t, r = lk.fit_orbit(det, idx, d)
        idx, rms, X, V, t, r = _clip(det, idx, rms, X, V, t, r)
        if not np.isfinite(rms) or rms > 1.0:
            return None
        for rad in (12.0, 12.0, 3.0):     # attach detections from other seasons, refit, clip outliers
            idx2 = lk.extend(det, idx, X, V, t, radius=rad, night_mjd=NIGHT_MJD)
            if len(idx2) == len(idx):
                continue
            rms2, X2, V2, t2, r2 = lk.fit_orbit(det, idx2, float(np.linalg.norm(X)))
            if not np.isfinite(rms2):
                continue
            idx2, rms2, X2, V2, t2, r2 = _clip(det, idx2, rms2, X2, V2, t2, r2)
            # a stray detection in another season can be absorbed by a loose single-season orbit, but only by
            # distorting the fit to the existing detections: refuse extensions that degrade the fit
            if rms2 > min(RMS_MAX, max(1.5 * rms, rms + 0.1)):
                continue
            idx, rms, X, V, t, r = idx2, rms2, X2, V2, t2, r2
    except Exception:
        return None
    sub = det.iloc[idx]
    ns = len(np.unique(season(sub.mjd.values))); nn = sub.night.nunique()
    ok = (ns >= MIN_SEASONS and rms <= RMS_MAX) or (nn >= SINGLE_SEASON_NIGHTS and rms <= SINGLE_SEASON_RMS)
    if not ok:
        return None
    return dict(idx=idx, d=d, rms=rms, r=float(np.linalg.norm(X)), X=X, V=V, t=t, nights=nn, seasons=ns,
                nsyn=int((sub.src.values >= 0).sum()), nreal=int((sub.src.values < 0).sum()),
                src=int(np.bincount(sub.src.values[sub.src.values >= 0]).argmax()) if (sub.src.values >= 0).any() else -1)


def main():
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(1))     # let Pool's context manager reap workers on timeout
    pixfile, expfile = sys.argv[1], sys.argv[2]
    ninj = int(sys.argv[3]) if len(sys.argv) > 3 else 40
    pix = int(os.path.basename(pixfile)[3:8])
    t0 = time.time()
    det = load(pixfile)
    ra0, dec0 = hp.pix2ang(32, pix, lonlat=True)
    exp = pd.read_csv(expfile)
    exp = exp[(exp.exptime >= 30) & (exp['filter'] != 'u')].copy()
    exp['depth'] = exp['depth95'].fillna(exp['filter'].str[0].map(FALLBACK_DEPTH).fillna(22.5))
    exp['fov'] = exp.instrument.map({'c4d': 1.0, 'k4m': 0.28, 'ksb': 0.5, 'lsst': 1.75, 'ztf': 0.485}).fillna(0.3)
    near = np.degrees(np.arccos(np.clip(ob.unit(exp.ra.values, exp.dec.values) @ ob.unit(ra0, dec0), -1, 1))) < 4.0
    exp = exp[near].reset_index(drop=True)
    # synthetic population: remaining reference P9s inside this pixel (reuse with random rotations if few)
    ref = pd.read_csv(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../data/refpop/remaining.csv'))
    ref['pix'] = hp.ang2pix(32, ref.ra.values, ref.dec.values, lonlat=True)
    cand = ref[ref.pix == pix]
    mag_lim = float(np.clip(np.percentile(cand.V, 95) + 0.6, 21.5, 24.0)) if len(cand) >= 5 else 24.0
    det = det[det.mag < mag_lim].reset_index(drop=True)
    if len(det) > MAX_DET:
        # crowded field: brighter cut keeps linking tractable; injections below use the same cut, so completeness stays honest
        mag_lim = float(np.sort(det.mag.values)[MAX_DET - 1])
        det = det[det.mag < mag_lim].reset_index(drop=True)
    exp['depth'] = np.minimum(exp['depth'], mag_lim)
    out = os.path.splitext(os.path.splitext(pixfile)[0])[0]
    if mag_lim < MAG_FLOOR:
        if SCRAMBLE:     # the real run skipped this pixel too; don't touch its output files
            print(f'pix {pix}: SKIPPED crowded (mag_lim would be {mag_lim:.2f})', flush=True); return
        pd.DataFrame(columns=['pix', 'n', 'nights', 'seasons', 'rms', 'r', 'nsyn', 'nreal', 'src']).to_csv(out + '_tracks.csv', index=False)
        pd.DataFrame({'k': [], 'V': [], 'R': [], 'nights_visible': []}).to_csv(out + '_inject.csv', index=False)
        open(out + '_SKIPPED', 'w').write(f'crowded: mag_lim {mag_lim:.2f}\n')
        open(out + '_v3', 'w').write('skipped\n')
        print(f'pix {pix}: SKIPPED crowded (mag_lim would be {mag_lim:.2f})', flush=True)
        return
    if SCRAMBLE:
        r2 = np.random.default_rng(1000 * pix + SCRAMBLE)
        nm = det.groupby('night').mjd.median(); perm = dict(zip(nm.index, r2.permutation(nm.values)))
        det['mjd'] = det.mjd + det.night.map(perm) - det.night.map(nm); det['night'] = np.floor(det.mjd - 0.5).astype(int)
        ninj = 0
    dens = sd.density(os.path.dirname(os.path.abspath(pixfile)), pix)
    p_keep = float(np.exp(-dens * np.pi * (VETO / 3600) ** 2))
    rng = np.random.default_rng(pix)
    syn, used = [], []
    for k, (_, row) in enumerate(cand.sample(min(ninj, len(cand)), random_state=pix).iterrows()):
        s = synth_detections(row, exp, rng, k, pix, p_keep)
        used.append((k, row.V, row.R, 0 if s is None else s.night.nunique()))
        if s is not None:
            syn.append(s)
    all_det = pd.concat([det] + syn, ignore_index=True)
    # mask 1-arcmin cells where real one-night detections pile up (bright-star halos, ghosts): they carry most
    # chance pairs. Synthetic detections there are dropped too, so the lost area is charged to completeness.
    x, y = lk.tangent(all_det.ra.values, all_det.dec.values, ra0, dec0)
    cell = np.floor(x / 60).astype(np.int64) * 100000 + np.floor(y / 60).astype(np.int64)
    real_cells, cnt = np.unique(cell[all_det.src.values < 0], return_counts=True)
    hot = real_cells[cnt > max(5 * np.median(cnt), 15)]
    keep = ~np.isin(cell, hot)
    hot_frac = 1 - keep[all_det.src.values < 0].mean()
    all_det = all_det[keep].reset_index(drop=True)
    tracks = run_linker(all_det, ra0, dec0)
    inj = pd.DataFrame(used, columns=['k', 'V', 'R', 'nights_visible'])
    out = os.path.splitext(os.path.splitext(pixfile)[0])[0]
    if SCRAMBLE: out += f'_scr{SCRAMBLE}'
    else: inj.to_csv(out + '_inject.csv', index=False)
    rows = []
    for t in tracks:
        sub = all_det.iloc[t['idx']]
        rows.append(dict(pix=pix, n=len(sub), nights=t['nights'], seasons=t['seasons'], rms=t['rms'], r=t['r'],
                         nsyn=t['nsyn'], nreal=t['nreal'], src=t['src'],
                         ra=sub.ra.mean(), dec=sub.dec.mean(), mag=sub.mag.median(), mag_sd=sub.mag.std(),
                         arc_d=sub.mjd.max() - sub.mjd.min(),
                         ids=';'.join(sub.id.astype(str)), X=';'.join(f'{v:.6f}' for v in t['X']),
                         V=';'.join(f'{v:.6f}' for v in t['V']), t=t['t']))
    T = pd.DataFrame(rows, columns=['pix', 'n', 'nights', 'seasons', 'rms', 'r', 'nsyn', 'nreal', 'src', 'ra', 'dec', 'mag',
                                    'mag_sd', 'arc_d', 'ids', 'X', 'V', 't'])
    T.to_csv(out + '_tracks.csv', index=False)
    if not SCRAMBLE: open(out + '_v3', 'w').write(f'{p_keep:.4f} fit-v4 veto{VETO:g}\n')
    print(f'pix {pix}: v3 p_keep {p_keep:.2f} hot {len(hot)} cells/{hot_frac:.0%} det; mag<{mag_lim:.2f} real det {len(det)}, nights {det.night.nunique()}, exposures {len(exp)}; injected {len(inj)} '
          f'({(inj.nights_visible >= 5).sum()} with >=5 visible nights); tracks saved {len(T)} '
          f'(pure-real {(T.nsyn == 0).sum()}); {time.time()-t0:.0f}s', flush=True)


if __name__ == '__main__':
    main()
