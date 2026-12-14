"""Difference-image shift-and-stack test of a DECam track (NOIRLab InstCal cutouts).

For each test night: one stamp per exposure around the night's predicted path, resampled to a common sky grid.
The template is the median of up to NT same-band exposures from nights at least 2 days away, when the object
is arcminutes off the stamp, so subtracting it removes the stars. The differences are then median-stacked
along the predicted motion. The null comes from the same stack along wrong rates (prediction plus a random
2-4"/h drift). An injected source of the track's own magnitude, added to the science stamps before
subtraction, shows how strongly a real object would appear. The track's own detection exposures are left out.
usage: stack_diff.py dets.csv d0 night[,night...] out_prefix [nt]"""
import sys, os, io, time
sys.path.insert(0, '/tmp/claude-0/s/059102681848/scratchpad/p9')
import numpy as np, pandas as pd, requests, warnings
from concurrent.futures import ThreadPoolExecutor
from astropy.io import fits
from astropy.wcs import WCS
from scipy.ndimage import map_coordinates
import linker as lk
from tap import tap
warnings.filterwarnings('ignore')

S = '/tmp/claude-0/s/059102681848/scratchpad'
DL = f'{S}/data/dl_stack'; os.makedirs(DL, exist_ok=True)
D = pd.read_csv(sys.argv[1]); d0 = float(sys.argv[2]); NIGHTS = [int(x) for x in sys.argv[3].split(',')]; OUT = sys.argv[4]
NT = int(sys.argv[5]) if len(sys.argv) > 5 else 20
rms, X, V, t0, r = lk.fit_orbit(D, np.arange(len(D)), d0)
EX = pd.read_csv(f'{S}/data/exposures_depth_all.csv')
EX['night'] = np.floor(EX.mjd - 0.75).astype(int)
EX = EX[EX['filter'].isin(list('grizY')) & (EX.exptime >= 30) & (EX.mjd > D.mjd.min() - 60) & (EX.mjd < D.mjd.max() + 60)].copy()
EX['pra'], EX['pde'] = lk.predict(X, V, t0, EX.mjd.values)
dt = np.abs(EX.mjd.values[:, None] - D.mjd.values[None, :])
OWN = set(EX.exposure.values[np.argmin(dt, axis=0)][dt.min(axis=0) < 1e-4])
MAG = {}
for b, c in (('g', 'gmag'), ('r', 'rmag'), ('i', 'imag'), ('z', 'zmag'), ('Y', 'ymag')):
    v = D[c][D[c] < 50] if c in D else []
    if len(v):
        MAG[b] = float(np.median(v))
HALF, GR, SKY = 4.0, 0.263, 40.0
G = np.arange(-SKY, SKY + 1e-6, GR)


def on_ccd(rows, ra, de, ex):
    vc = ','.join(f'vertex_ra{i},vertex_dec{i}' for i in range(1, 5))
    q = (f"SELECT exposure, ccdnum, {vc} FROM nsc_dr2.chip WHERE q3c_radial_query(ra, dec, {ra:.6f}, {de:.6f}, 0.2) "
         f"AND mjd BETWEEN {rows.mjd.min() - 0.001:.5f} AND {rows.mjd.max() + 0.001:.5f}")
    m = pd.read_csv(io.StringIO(tap(q, retries=3, timeout=600)))
    m = m[m.exposure.isin(set(rows.exposure))]
    out = {}
    for c in m.itertuples():
        x = np.array([((getattr(c, f'vertex_ra{i}') - ra + 180) % 360 - 180) * np.cos(np.radians(de)) for i in range(1, 5)])
        y = np.array([getattr(c, f'vertex_dec{i}') - de for i in range(1, 5)])
        o = np.argsort(np.arctan2(y - y.mean(), x - x.mean())); x, y = x[o], y[o]
        exx, eyy = np.roll(x, -1) - x, np.roll(y, -1) - y
        if ((eyy * x - exx * y) / np.hypot(exx, eyy) > ex).all():
            out[c.exposure] = int(c.ccdnum)
    return out


def fetch(expo, ccd, ra, de, size):
    f = f'{DL}/{expo}_{ccd}_{ra:.5f}_{de:.5f}_{size}.fits'
    if os.path.exists(f) and os.path.getsize(f) > 20000:
        return f
    for k in range(3):
        try:
            # the service ignores POS when its comma arrives URL-encoded and returns the whole CCD
            r = requests.get(f'https://datalab.noirlab.edu/svc/cutout?col=&siaRef={expo}.fits.fz&extn={ccd}&POS={ra:.6f},{de:.6f}&SIZE={size}', timeout=180)
            if r.ok and r.content[:6] == b'SIMPLE':
                h = fits.Header.fromstring(r.content[:2880 * 20].decode('ascii', 'replace'), sep='')
                if h.get('CCDNUM') == ccd and 100 < h.get('NAXIS1', 0) < 1000 and 100 < h.get('NAXIS2', 0) < 1000:
                    open(f, 'wb').write(r.content); return f
                return None
        except Exception:
            pass
        time.sleep(5 * (k + 1))
    return None


def to_grid(f, ra0, de0, inj=None):
    h = fits.open(f)[0]; img = h.data.astype(float); w = WCS(h.header)
    zp = h.header.get('MAGZERO') or 30.0
    if inj is not None:
        mag, pra, pde = inj
        x0, y0 = w.world_to_pixel_values(pra, pde)
        sig = (h.header.get('FWHM') or 5.0) / 2.355
        yy, xx = np.mgrid[:img.shape[0], :img.shape[1]]
        img = img + 10 ** (-0.4 * (mag - zp)) * np.exp(-((xx - x0) ** 2 + (yy - y0) ** 2) / (2 * sig ** 2)) / (2 * np.pi * sig ** 2)
    img = (img - np.nanmedian(img)) * 10 ** (-0.4 * (zp - 25.0))
    yy, xx = np.meshgrid(G, G, indexing='ij')
    de = de0 + yy / 3600; ra = ra0 + xx / 3600 / np.cos(np.radians(de0))
    px, py = w.world_to_pixel_values(ra, de)
    ok = (px > 1) & (py > 1) & (px < img.shape[1] - 2) & (py < img.shape[0] - 2)
    out = map_coordinates(img, [py, px], order=1, mode='nearest'); out[~ok] = np.nan
    return out, h.header.get('FWHM') or np.nan


def phot(st):
    g = np.arange(-HALF, HALF + 1e-6, GR); yy, xx = np.meshgrid(g, g, indexing='ij'); rr = np.hypot(xx, yy)
    ap = rr < 1.2; an = (rr > 2.5) & (rr < 4.0)
    return np.nansum(st[ap] - np.nanmedian(st[an]))


def stamp(diff, e, ra0, de0, dv, tmid):
    h = (e.mjd - tmid) * 24
    cx = ((e.pra - ra0 + 180) % 360 - 180) * np.cos(np.radians(de0)) * 3600 + dv[0] * h
    cy = (e.pde - de0) * 3600 + dv[1] * h
    g = np.arange(-HALF, HALF + 1e-6, GR); yy, xx = np.meshgrid(g, g, indexing='ij')
    ix = (xx + cx + SKY) / GR; iy = (yy + cy + SKY) / GR
    if ix.min() < 0 or iy.min() < 0 or ix.max() > len(G) - 1 or iy.max() > len(G) - 1:
        return None
    return map_coordinates(diff, [iy, ix], order=1, mode='constant', cval=np.nan)


rows = []; rng = np.random.default_rng(1); stacks = {}
for n in NIGHTS:
    gn = EX[EX.night == n]
    if gn.empty:
        continue
    ra0, de0 = gn.pra.mean(), gn.pde.mean()
    span = np.hypot((gn.pra.max() - gn.pra.min()) * np.cos(np.radians(de0)), gn.pde.max() - gn.pde.min()) * 3600
    if span > 2 * (SKY - 15):
        print(f'night {n}: path {span:.0f}" too long for the stamp'); continue
    for b in sorted(set(gn['filter'])):
        sci = gn[gn['filter'] == b]
        tpl = EX[(EX['filter'] == b) & (np.abs(EX.night - n) >= 2)]
        tpl = tpl[np.hypot(((tpl.ra - ra0 + 180) % 360 - 180) * np.cos(np.radians(de0)), tpl.dec - de0) < 1.1]
        if len(sci) < 4 or len(tpl) < 4:
            continue
        cs = on_ccd(sci, ra0, de0, SKY / 3600 + 10 / 3600)
        tpl = tpl.sort_values('depth95', ascending=False).head(4 * NT)
        ct = on_ccd(tpl, ra0, de0, SKY / 3600 + 10 / 3600)
        tpl = tpl[tpl.exposure.isin(ct)].head(NT); sci = sci[sci.exposure.isin(cs)]
        size = round(2.4 * SKY / 3600, 4)
        with ThreadPoolExecutor(6) as P:
            fs = list(P.map(lambda e: fetch(e.exposure, cs[e.exposure], ra0, de0, size), sci.itertuples()))
            ft = list(P.map(lambda e: fetch(e.exposure, ct[e.exposure], ra0, de0, size), tpl.itertuples()))
        sci = sci.assign(file=fs).dropna(subset=['file']); tpl = tpl.assign(file=ft).dropna(subset=['file'])
        print(f'night {n} {b}: {len(sci)} science stamps, {len(tpl)} template stamps', flush=True)
        if len(sci) < 4 or len(tpl) < 4:
            continue
        T = np.nanmedian([to_grid(e.file, ra0, de0)[0] for e in tpl.itertuples()], axis=0)
        tmid = sci.mjd.median()
        for inj in ([None, MAG.get(b)] if b in MAG else [None]):
            diffs = [(e, to_grid(e.file, ra0, de0, None if inj is None else (inj, e.pra, e.pde))[0] - T) for e in sci.itertuples()]
            for e, df in diffs:
                if e.exposure in OWN and inj is None:
                    s = stamp(df, e, ra0, de0, (0, 0), tmid)
                    f = phot(s) if s is not None else np.nan
                    rows.append(dict(night=n, band=b, kind='own detection, diff', n=1, flux=f, mag=25 - 2.5 * np.log10(f) if f > 0 else np.nan))
            diffs = [(e, df) for e, df in diffs if e.exposure not in OWN]
            def stk(dv):
                L = [stamp(df, e, ra0, de0, dv, tmid) for e, df in diffs]
                L = [x for x in L if x is not None]
                return np.nanmedian(L, axis=0), len(L)
            st, k = stk((0, 0)); f = phot(st)
            nul = []
            for _ in range(40):
                a = rng.uniform(0, 2 * np.pi); v = rng.uniform(2, 4)
                nul.append(phot(stk((v * np.cos(a), v * np.sin(a)))[0]))
            nul = np.array(nul); sd = 1.4826 * np.median(np.abs(nul - np.median(nul)))
            rows.append(dict(night=n, band=b, kind='diff stack' if inj is None else f'diff stack + injected {inj:.2f}', n=k,
                             span_h=round((sci.mjd.max() - sci.mjd.min()) * 24, 2), flux=f, mag=25 - 2.5 * np.log10(f) if f > 0 else np.nan,
                             null_sd=sd, z=(f - np.median(nul)) / sd, lim5=25 - 2.5 * np.log10(5 * sd)))
            if inj is None:
                stacks[f'{n}_{b}'] = st
            print(rows[-1], flush=True)
R = pd.DataFrame(rows)
pd.set_option('display.width', 250)
print(R.round(3).to_string(index=False))
R.to_csv(f'{OUT}_diff.csv', index=False)
np.savez_compressed(f'{OUT}_diffstacks.npz', **stacks)
