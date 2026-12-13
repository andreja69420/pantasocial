"""Image-level vetting of a candidate track with Legacy Surveys DR10 single-exposure cutouts.

For every detection of the track, download all DR10 exposures covering that
position and do forced aperture photometry there. A real moving body gives a
significant flux only in exposures from the detection's own night (and in all of
that night's exposures, not just one); a static source gives flux on every
night; an artifact gives flux in a single exposure only.

usage: vet.py tracks.csv row_index pixfile.csv.gz
"""
import sys, os, io, tarfile, glob, warnings
warnings.filterwarnings('ignore')
import numpy as np, pandas as pd, requests
from astropy.io import fits
from astropy.wcs import WCS

CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../data/vet')


def cutouts(ra, dec, size=40):
    d = os.path.join(CACHE, f'{ra:.5f}_{dec:.5f}')
    if not os.path.isdir(d):
        r = requests.get('https://www.legacysurvey.org/viewer/exposures-tgz/',
                         params={'ra': f'{ra:.6f}', 'dec': f'{dec:.6f}', 'size': size, 'layer': 'ls-dr10'}, timeout=300)
        os.makedirs(d, exist_ok=True)
        if r.ok and r.content[:2] == b'\x1f\x8b':
            with tarfile.open(fileobj=io.BytesIO(r.content)) as tf:
                for m in tf.getmembers():
                    if m.isfile() and ('_ooi_' in m.name or '_oow_' in m.name) and '-psfex' not in m.name and 'splinesky' not in m.name:
                        m.name = os.path.basename(m.name)
                        tf.extract(m, d)
    return d


def forced(ra, dec):
    d = cutouts(ra, dec)
    rows = []
    for f in sorted(glob.glob(f'{d}/*_ooi_.fits')):
        try:
            h = fits.open(f); hd = h[0] if h[0].data is not None else h[1]
            img = hd.data.astype(float); w = WCS(hd.header)
            iv = fits.getdata(f.replace('_ooi_', '_oow_')).astype(float)
            x, y = w.world_to_pixel_values(ra, dec)
            yy, xx = np.mgrid[:img.shape[0], :img.shape[1]]
            rr = np.hypot(xx - x, yy - y)
            ap = rr < 4.0; ann = (rr > 8) & (rr < 14) & (iv > 0)
            if ap.sum() < 30 or ann.sum() < 50 or (iv[ap] <= 0).any():
                continue
            bkg = np.median(img[ann])
            flux = (img[ap] - bkg).sum(); err = np.sqrt((1 / iv[ap]).sum())
            mjd = hd.header.get('MJD-OBS') or fits.getheader(f, 0).get('MJD-OBS')
            band = (hd.header.get('FILTER') or fits.getheader(f, 0).get('FILTER') or '?')[0]
            rows.append(dict(file=os.path.basename(f)[:20], mjd=mjd, band=band, snr=flux / err))
        except Exception:
            continue
    return pd.DataFrame(rows)


def vet(track, pixdet):
    ids = track.ids.split(';')
    pixdet = pixdet.assign(key=pixdet.id.astype(str)).drop_duplicates("key")
    det = pixdet.set_index("key").loc[ids].reset_index(drop=True)
    out = []
    for _, dd in det.iterrows():
        fp = forced(dd.ra, dd.dec)
        if fp.empty:
            out.append(dict(id=dd.id, mjd=dd.mjd, own_n=0, own_snr=np.nan, other_n=0, other_max=np.nan)); continue
        own = fp[np.abs(fp.mjd - dd.mjd) < 0.5]; oth = fp[np.abs(fp.mjd - dd.mjd) >= 0.5]
        out.append(dict(id=dd.id, mjd=round(dd.mjd, 3), own_n=len(own), own_snr=own.snr.median() if len(own) else np.nan,
                        own_min=own.snr.min() if len(own) else np.nan, other_n=len(oth),
                        other_med=oth.snr.median() if len(oth) else np.nan, other_max=oth.snr.max() if len(oth) else np.nan))
    return pd.DataFrame(out)


if __name__ == '__main__':
    T = pd.read_csv(sys.argv[1]); k = int(sys.argv[2]); pixdet = pd.read_csv(sys.argv[3])
    res = vet(T.iloc[k], pixdet)
    print(res.to_string())
    if 'own_min' not in res:
        print('no Legacy Surveys DR10 single-exposure imaging at these positions: image vetting not possible'); sys.exit(0)
    real = (res.own_min > 3) & (res.other_med.abs() < 2)
    print(f'detections confirmed as transient point sources: {int(real.sum())}/{len(res)}')
