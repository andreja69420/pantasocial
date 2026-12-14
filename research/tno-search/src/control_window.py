"""False-alarm control for one window: run the search on the real detections, then on altered copies.
  rN: rotate the N-th night (by date) 180 deg about the patch centre. Moves it off the other nights' footprint, so it
      undercounts chance alignments.
  tN: move the N-th night 2 days earlier in time, positions untouched. Density and footprint stay the same, but a
      real body is then 2-3' away from where its track expects it, so only chance alignments survive.
usage: control_window.py center s0 [real] [rN|tN ...]"""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, healpy as hp
c, s0 = int(sys.argv[1]), int(sys.argv[2]); modes = sys.argv[3:]
os.environ['TNO_NSC_PIX'] = ','.join(str(p) for p in sorted({c} | {int(p) for p in hp.get_all_neighbours(32, c) if p >= 0})
                                     if str(p) in open('nsc_bulge_pix.txt').read().strip().split(','))
import run_ztf_tno as rz, tlink as tl, orbit as ob
D = rz.load(); rz.init(D, sorted(D.pix.unique()))
B = rz.block(c)
ra0, dec0 = hp.pix2ang(32, c, lonlat=True); lam0, bet0 = tl.ecl_of(ra0, dec0)
w = B[(B.night >= s0) & (B.night < s0 + rz.W)].reset_index(drop=True)
nights = np.sort(w.night.unique())
print(len(w), 'detections on nights', dict(w.night.value_counts().sort_index()), flush=True)
grid = tl.d_grid(step40=rz.STEP40)
c0 = ob.unit(np.atleast_1d(ra0), np.atleast_1d(dec0))[0]


def rotate(df, m):
    """Rotate rows m by 180 deg about the patch centre (on the sphere)."""
    u = ob.unit(df.ra.values[m], df.dec.values[m])
    u2 = 2 * (u @ c0)[:, None] * c0[None] - u
    ra = np.degrees(np.arctan2(u2[:, 1], u2[:, 0])) % 360; dec = np.degrees(np.arcsin(np.clip(u2[:, 2], -1, 1)))
    df = df.copy(); df.loc[m, 'ra'] = ra; df.loc[m, 'dec'] = dec
    return df


import pandas as pd
for m in modes:
    t = time.time()
    if m == 'real':
        ww, label = w, 'real'
    elif m[0] == 'r':
        k = int(m[1:]); ww, label = rotate(w, (w.night == nights[k]).values), f'night {nights[k]} rotated'
    else:
        k = int(m[1:]); sel = (w.night == nights[k]).values
        ww = w.copy(); ww.loc[sel, 'mjd'] -= 2.0; ww.loc[sel, 'night'] -= 2
        assert not set(ww.night[sel]) & set(w.night[~sel])
        label = f'night {nights[k]} moved 2 d earlier'
    res = rz.search_window(ww, s0, lam0, bet0, c, grid)
    n5 = sum(r['nights'] >= 5 for r in res)
    use = sum(any(i in set(ww.id[(w.night == nights[int(m[1:])]).values]) for i in r['ids'].split(';')) for r in res) if m != 'real' else ''
    pd.DataFrame(res).to_csv(f'control_{c}_{s0}_{m}.csv', index=False)
    print(f'{label}: {len(res)} tracks ({n5} with 5+ nights){f", {use} use the altered night" if m != "real" else ""}, '
          f'{time.time() - t:.0f}s', flush=True)
