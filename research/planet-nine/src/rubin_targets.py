"""Where has Rubin observed on enough nights? Fink's tag queries (alerts selected by Fink's science filters, per month of
2026) give alert positions and visit ids; a visit's position is the median of its alerts. A HEALPix nside-32 pixel is a
target when visits on at least 5 distinct nights lie within 1.75 deg (the LSSTCam field radius) of its centre.
usage: rubin_targets.py tagdir visits_out.csv targets_out.csv"""
import sys, os, io, time, glob
import numpy as np, pandas as pd, healpy as hp, requests
from scipy.spatial import cKDTree
TAGDIR, VOUT, TOUT = sys.argv[1:4]; os.makedirs(TAGDIR, exist_ok=True)
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../data')
URL = 'https://api.lsst.fink-portal.org/api/v1/tags'
TAGS = ['extragalactic_new_candidate', 'most_likely_sn', 'mdwarf_flare', 'faint_trails', 'sn_near_galaxy_candidate',
        'extragalactic_lt20mag_candidate', 'in_tns', 'hostless_candidate']
for tag in TAGS:
    for m in range(1, 13):
        f = f'{TAGDIR}/{tag}_{m:02d}.csv'
        if os.path.exists(f) and os.path.getsize(f) > 0: continue
        stop = f'2026-{m + 1:02d}-01' if m < 12 else '2026-12-13'
        payload = {'tag': tag, 'n': 100000, 'startdate': f'2026-{m:02d}-01', 'stopdate': stop,
                   'columns': 'r:ra,r:dec,r:midpointMjdTai,r:visit,r:band', 'output-format': 'csv'}
        try:
            r = requests.post(URL, json=payload, timeout=300)
            open(f, 'w').write(r.text if r.status_code == 200 else '')
        except Exception:
            open(f, 'w').write('')
        time.sleep(1)
L = []
for f in glob.glob(f'{TAGDIR}/*.csv'):
    try:
        d = pd.read_csv(f)
        if 'r:ra' in d: L.append(d)
    except Exception:
        pass
A = pd.concat(L, ignore_index=True); A.columns = [c.split(':')[1] for c in A.columns]; A = A.drop_duplicates()
A['night'] = A.visit.astype(str).str[:8]
V = A.groupby('visit').agg(ra=('ra', 'median'), dec=('dec', 'median'), n=('ra', 'size'), night=('night', 'first'),
                           band=('band', 'first'), mjd=('midpointMjdTai', 'median')).reset_index()
V.to_csv(VOUT, index=False)
V = V[V.n >= 2]
def xyz(ra, dec):
    ra, dec = np.radians(ra), np.radians(dec); return np.c_[np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)]
ra, dec = hp.pix2ang(32, np.arange(hp.nside2npix(32)), lonlat=True)
nb = cKDTree(xyz(V.ra.values, V.dec.values)).query_ball_point(xyz(ra, dec), 2 * np.sin(np.radians(1.75) / 2))
nights = np.array([len(set(V.night.values[b])) if b else 0 for b in nb])
R = pd.read_csv(f'{D}/refpop/remaining.csv'); S = pd.read_csv(f'{D}/pixel_summary.csv')
R['pix'] = hp.ang2pix(32, R.ra.values, R.dec.values, lonlat=True)
R = R.merge(S[['pix', 'frac']], on='pix', how='left'); R['w'] = 1 - R.frac.fillna(0)
G = pd.DataFrame({'pix': np.arange(len(ra)), 'ra': ra, 'dec': dec, 'rubin_nights': nights})
G['n_rem'] = G.pix.map(R.groupby('pix').size()).fillna(0); G['w'] = G.pix.map(R.groupby('pix').w.sum()).fillna(0)
T = G[G.rubin_nights >= 5].sort_values(['w', 'rubin_nights'], ascending=False)
T.to_csv(TOUT, index=False)
print(f'{len(A)} tagged alerts, {len(V)} visits; {len(T)} target pixels, {int((T.n_rem > 0).sum())} with remaining reference planets')
