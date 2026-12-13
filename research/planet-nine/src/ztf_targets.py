"""Target pixels for the ZTF-alert search: nside-32 pixels north of Dec -32 where reference Planet Nines bright enough
for ZTF (V < 20.8) and missed by every search so far carry weight >= 2.
usage: ztf_targets.py out.csv"""
import sys, os
import numpy as np, pandas as pd, healpy as hp
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../data')
R = pd.read_csv(f'{D}/refpop/remaining_cov.csv'); R['pix'] = hp.ang2pix(32, R.ra.values, R.dec.values, lonlat=True)
S = pd.read_csv(f'{D}/pixel_summary.csv').set_index('pix'); P = pd.read_csv(f'{D}/rubin_pixel_summary.csv').set_index('pix')
R['w'] = (1 - R.pix.map(S.frac).fillna(0)) * (1 - R.pix.map(P.p_rub).fillna(0))
x = R[(R.V < 20.8) & (R.dec > -32)]
g = x.groupby('pix').agg(w=('w', 'sum'), n=('w', 'size')).query('w >= 2').sort_values('w', ascending=False).reset_index()
g['ra'], g['dec'] = hp.pix2ang(32, g.pix.values, lonlat=True)
g['w_all'] = g.pix.map(R.groupby('pix').w.sum())
g.to_csv(sys.argv[1], index=False)
print(f'{len(g)} pixels; V<20.8 untested weight {g.w.sum():.0f}; all-V untested weight in them {g.w_all.sum():.0f} of {R.w.sum():.0f}')
