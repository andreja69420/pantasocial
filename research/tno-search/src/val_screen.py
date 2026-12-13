"""Does screen_line keep real objects? Synthetic DECam objects from the injection test (every 60-day window with 4+
nights, distance off by up to half a grid step) and the real ZTF tracks of Quaoar.
usage: val_screen.py"""
import sys, os, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd, healpy as hp
import tlink as tl

out = []
I = pd.read_csv('inject_nsc_9377_2.csv'); S = pd.read_csv('inject_nsc_9377_2_det.csv')
ra0, dec0 = hp.pix2ang(32, 9377, lonlat=True); lam0, bet0 = tl.ecl_of(ra0, dec0)
S['k'] = S.id.str.split('_').str[0].str[3:].astype(int)
for r in I[I.linkable].itertuples():
    g = S[S.k == r.k].sort_values('mjd').reset_index(drop=True)
    nights = np.unique(g.night)
    for s0 in nights:
        w = g[(g.night >= s0) & (g.night < s0 + 60)].reset_index(drop=True)
        if w.night.nunique() < 4:
            continue
        idx = tl.thin(w, np.arange(len(w)))
        half = 0.5 * (r.r / 40) ** 2 / r.r
        for f in (-2 * half, -half, 0, half, 2 * half):
            out.append(dict(src='DECam synthetic', obj=r.k, r=r.r, win=s0, n=len(idx), dfrac=f,
                            screen=tl.screen_line(w, idx, r.r * (1 + f), lam0, bet0, 4)))
T = pd.read_csv('ztf_bulge_tracks_A.csv')
D = pd.concat([pd.read_csv(f, usecols=['id', 'ra', 'dec', 'mjd']) for f in glob.glob('../data/ztf/pix0[78]???.csv.gz')
               if os.path.getsize(f) > 100], ignore_index=True).drop_duplicates('id')
D['night'] = np.floor(D.mjd - 0.75).astype(int)
for k in [28, 29, 31, 32, 33, 34, 36, 44]:
    t = T.iloc[k]; ra0, dec0 = hp.pix2ang(32, int(t.center), lonlat=True); lam0, bet0 = tl.ecl_of(ra0, dec0)
    w = D[D.id.isin(t.ids.split(';'))].sort_values('mjd').reset_index(drop=True)
    idx = tl.thin(w, np.arange(len(w)))
    out.append(dict(src='ZTF Quaoar', obj=k, r=t.r, win=t.win, n=len(idx), dfrac=0,
                    screen=tl.screen_line(w, idx, t.d0, lam0, bet0, 4)))
O = pd.DataFrame(out)
print(O.groupby('src').screen.describe().to_string())
print('failing (None):'); print(O[O.screen.isna()].to_string())
print(O.sort_values('screen', ascending=False).head(8).to_string())
