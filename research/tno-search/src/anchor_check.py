"""Anchor rule check: same-night companion with 30 s <= dt <= 4 h and separation <= 1" + 5"/h * dt.
Reports the anchor fraction in a real dense window and whether every linkable synthetic object keeps anchors."""
import sys, pickle
import numpy as np, pandas as pd
from scipy.spatial import cKDTree


def anchors(w, vmax=5.0, slack=1.0, dtmin=0.5 / 1440, dtmax=4 / 24):
    a = np.zeros(len(w), bool)
    ra, dec, t, nights = w.ra.values, w.dec.values, w.mjd.values, w.night.values
    for n in np.unique(nights):
        ix = np.flatnonzero(nights == n)
        x = ra[ix] * np.cos(np.radians(dec[ix])) * 3600; y = dec[ix] * 3600
        pr = cKDTree(np.c_[x, y]).query_pairs(slack + vmax * dtmax * 24, output_type='ndarray')
        if not len(pr):
            continue
        i, j = pr[:, 0], pr[:, 1]
        dt = np.abs(t[ix[i]] - t[ix[j]])
        ok = (dt >= dtmin) & (dt <= dtmax) & (np.hypot(x[i] - x[j], y[i] - y[j]) <= slack + vmax * dt * 24)
        a[ix[i[ok]]] = True; a[ix[j[ok]]] = True
    return a


cand, w = pickle.load(open('bench_cand_8993_58663.pkl', 'rb'))
a = anchors(w)
print(f'dense window: {len(w)} detections, {a.mean():.1%} anchors; pairs kept ~{1 - ((~a).sum() / len(a)) ** 2:.0%}')
I = pd.read_csv('inject_nsc_9377_2.csv'); S = pd.read_csv('inject_nsc_9377_2_det.csv')
S['k'] = S.id.str.split('_').str[0].str[3:].astype(int)
for r in I[I.linkable].itertuples():
    g = S[S.k == r.k].reset_index(drop=True)
    ag = anchors(g)
    print(f'synthetic {r.k}: {len(g)} dets on {g.night.nunique()} nights, anchors {ag.sum()}, nights with an anchor pair '
          f'{g.night[ag].nunique()}')
