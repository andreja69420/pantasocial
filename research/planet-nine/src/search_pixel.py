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
import sys, os, time, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd, healpy as hp
np.seterr(all="ignore")
from multiprocessing import Pool
from astropy.time import Time
import orbit as ob, linker as lk

MIN_NIGHTS, MIN_SEASONS, RMS_MAX = 4, 2, 0.45
SINGLE_SEASON_NIGHTS, SINGLE_SEASON_RMS = 5, 0.3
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


def synth_detections(row, exp, rng, k):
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
    seen = (sep < exp.fov.values) & (rng.random(n) < 0.9) & (mag < depth - 0.3)
    if not seen.any():
        return None
    s = pd.DataFrame({'mjd': exp.mjd.values[seen], 'ra': ra[seen] + rng.normal(0, 0.06, seen.sum()) / 3600 / np.cos(np.radians(de[seen])),
                      'dec': de[seen] + rng.normal(0, 0.06, seen.sum()) / 3600, 'mag': mag[seen]})
    s['night'] = np.floor(s.mjd - 0.5).astype(int)
    s = s.sort_values('mag').groupby('night').first().reset_index()     # one merged NSC object per night
    s['id'] = [f'syn{k}_{j}' for j in range(len(s))]
    s['src'] = k
    return s[['id', 'mjd', 'ra', 'dec', 'mag', 'night', 'src']]


def run_linker(det, ra0, dec0, dmin=230.0, dmax=1400.0):
    tref = float(np.median(det.mjd))
    grid = 1.0 / np.arange(1 / dmin, 1 / dmax, -3.5e-5)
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
    global G, NIGHT_MJD
    G = (det, ra0, dec0, tref)
    NIGHT_MJD = det.groupby('night').mjd.median()


def _work(d):
    det, ra0, dec0, tref = G
    return d, [tuple(c) for c in lk.link(det, d, ra0, dec0, tref, min_nights=MIN_NIGHTS)]


def _fit(item):
    det, *_ = G
    c, d = item
    idx = np.array(c)
    try:
        rms, X, V, t, r = lk.fit_orbit(det, idx, d)
        if not np.isfinite(rms) or rms > 1.0:
            return None
        for rad in (12.0, 12.0):          # attach detections from other seasons, refit
            idx2 = lk.extend(det, idx, X, V, t, radius=rad, night_mjd=NIGHT_MJD)
            if len(idx2) == len(idx):
                break
            rms2, X2, V2, t2, r2 = lk.fit_orbit(det, idx2, float(np.linalg.norm(X)))
            if not np.isfinite(rms2) or rms2 > RMS_MAX:
                break
            idx, rms, X, V, t = idx2, rms2, X2, V2, t2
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
    pixfile, expfile = sys.argv[1], sys.argv[2]
    ninj = int(sys.argv[3]) if len(sys.argv) > 3 else 40
    pix = int(os.path.basename(pixfile)[3:8])
    t0 = time.time()
    det = load(pixfile)
    ra0, dec0 = hp.pix2ang(32, pix, lonlat=True)
    exp = pd.read_csv(expfile)
    exp = exp[(exp.exptime >= 30) & (exp['filter'] != 'u')].copy()
    exp['depth'] = exp['depth95'].fillna(exp['filter'].str[0].map(FALLBACK_DEPTH).fillna(22.5))
    exp['fov'] = exp.instrument.map({'c4d': 1.0, 'k4m': 0.28, 'ksb': 0.5}).fillna(0.3)
    near = np.degrees(np.arccos(np.clip(ob.unit(exp.ra.values, exp.dec.values) @ ob.unit(ra0, dec0), -1, 1))) < 4.0
    exp = exp[near].reset_index(drop=True)
    # synthetic population: remaining reference P9s inside this pixel (reuse with random rotations if few)
    ref = pd.read_csv(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../data/refpop/remaining.csv'))
    ref['pix'] = hp.ang2pix(32, ref.ra.values, ref.dec.values, lonlat=True)
    cand = ref[ref.pix == pix]
    rng = np.random.default_rng(pix)
    syn, used = [], []
    for k, (_, row) in enumerate(cand.sample(min(ninj, len(cand)), random_state=pix).iterrows()):
        s = synth_detections(row, exp, rng, k)
        used.append((k, row.V, row.R, 0 if s is None else s.night.nunique()))
        if s is not None:
            syn.append(s)
    all_det = pd.concat([det] + syn, ignore_index=True)
    tracks = run_linker(all_det, ra0, dec0)
    inj = pd.DataFrame(used, columns=['k', 'V', 'R', 'nights_visible'])
    out = os.path.splitext(os.path.splitext(pixfile)[0])[0]
    inj.to_csv(out + '_inject.csv', index=False)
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
    print(f'pix {pix}: real det {len(det)}, nights {det.night.nunique()}, exposures {len(exp)}; injected {len(inj)} '
          f'({(inj.nights_visible >= 5).sum()} with >=5 visible nights); tracks saved {len(T)} '
          f'(pure-real {(T.nsyn == 0).sum()}); {time.time()-t0:.0f}s', flush=True)


if __name__ == '__main__':
    main()
