"""Sky map: remaining Planet Nine reference orbits (gray) and searched pixels shaded by injection-measured recovery."""
import sys, os
import numpy as np, pandas as pd, healpy as hp
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import BoundaryNorm, ListedColormap
from matplotlib.collections import PolyCollection
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../data')
out = sys.argv[1]; n_left = int(sys.argv[2]) if len(sys.argv) > 2 else 0
P = pd.read_csv(f'{D}/pixel_summary_dec.csv' if os.path.exists(f'{D}/pixel_summary_dec.csv') else f'{D}/pixel_summary.csv'); R = pd.read_csv(f'{D}/refpop/remaining.csv')
P['frac'] = np.where(P.skipped, 0.0, P.frac)
for f, col in (('rubin_pixel_summary.csv', 'p_rub'), ('ztf_pixel_summary.csv', 'p_ztf')):
    if os.path.exists(f'{D}/{f}'):
        Q = pd.read_csv(f'{D}/{f}')[['pix', col]]
        P = P[['pix', 'frac']].merge(Q, on='pix', how='outer').fillna(0.0)
        P['frac'] = 1 - (1 - P.frac) * (1 - P[col]); P = P[['pix', 'frac']]
R['pix'] = hp.ang2pix(32, R.ra.values, R.dec.values, lonlat=True)

def x_of(ra):            # RA increases to the left, 12h at centre
    return -np.radians((np.asarray(ra) % 360) - 180)

fig = plt.figure(figsize=(11, 6.2), dpi=200)
ax = fig.add_subplot(111, projection='mollweide')
ax.set_facecolor('#ffffff')
ax.scatter(x_of(R.ra), np.radians(R.dec), s=0.6, c='#b4b4b4', linewidths=0, rasterized=True, zorder=1)

steps = ['#cce3fd', '#84b9f3', '#338ced', '#1b64be', '#0e3d7e']           # sequential blue, light -> dark
cmap = ListedColormap(steps); norm = BoundaryNorm([0, 0.2, 0.4, 0.6, 0.8, 1.0], cmap.N)
polys, vals = [], []
for p in P.itertuples():
    v = hp.boundaries(32, int(p.pix), step=2)
    ra, dec = hp.vec2ang(v.T, lonlat=True)
    x = x_of(ra)
    if x.max() - x.min() > np.pi:                       # pixel straddles the map edge
        x = np.where(x > 0, x - 2 * np.pi, x) if np.mean(x) < 0 else np.where(x < 0, x + 2 * np.pi, x)
    polys.append(np.c_[x, np.radians(dec)]); vals.append(p.frac)
pc = PolyCollection(polys, array=np.array(vals), cmap=cmap, norm=norm, edgecolors='none', zorder=2)
ax.add_collection(pc)

l = np.linspace(0, 360, 721); gra, gdec = hp.Rotator(coord=['G', 'C'])(l, np.zeros_like(l), lonlat=True)
gx, gy = x_of(gra), np.radians(gdec)
cut = np.where(np.abs(np.diff(gx)) > np.pi)[0] + 1
for seg_x, seg_y in zip(np.split(gx, cut), np.split(gy, cut)):
    ax.plot(seg_x, seg_y, color='#6b6b6b', lw=1.0, ls=(0, (4, 3)), zorder=3)
ax.grid(color='#e6e6e6', lw=0.6)
ax.set_xticklabels([f'{h}h' for h in (22, 20, 18, 16, 14, 12, 10, 8, 6, 4, 2)], color='#3a3a3a', fontsize=8)
import matplotlib.patheffects as pe
for lab in ax.get_xticklabels(): lab.set_path_effects([pe.withStroke(linewidth=2.5, foreground='white')]); lab.set_zorder(10)
ax.xaxis.set_zorder(10)
ax.set_yticks(np.radians([-60, -30, 0, 30, 60])); ax.tick_params(axis='y', labelsize=8, labelcolor='#5a5a5a')
lra, ldec = hp.Rotator(coord=['G', 'C'])(np.array([45.0]), np.array([0.0]), lonlat=True)
ax.text(float(np.atleast_1d(x_of(lra))[0]) + 0.12, float(np.radians(np.atleast_1d(ldec)[0])), 'Galactic plane', color='#5a5a5a', fontsize=8, ha='left', va='center')

cb = fig.colorbar(pc, ax=ax, orientation='horizontal', fraction=0.04, pad=0.07, aspect=45, ticks=[0, 0.2, 0.4, 0.6, 0.8, 1.0])
cb.ax.set_xticklabels(['0%', '20%', '40%', '60%', '80%', '100%'], fontsize=8, color='#3a3a3a')
cb.outline.set_visible(False)
cb.set_label('Share of the pixel\'s remaining reference Planet Nines recovered by at least one search (injection tests)', fontsize=8.5, color='#3a3a3a')
n_rem = len(R); tested = R.pix.map(P.set_index('pix').frac).fillna(0).sum()
fig.suptitle('Where this search looked for Planet Nine', x=0.06, ha='left', fontsize=13, fontweight='bold', color='#1a1a1a', y=1.02)
fig.text(0.06, 0.985, f'Gray: the {n_rem:,} reference-population orbits not yet excluded by ZTF, DES and Pan-STARRS (Brown & Batygin 2021).  '
         f'Blue: {len(P):,} HEALPix pixels searched in DECam catalogs, Rubin alerts or ZTF alerts.\nExpected catch {tested:,.0f} of {n_rem:,} = {tested / n_rem:.1%} of the remaining parameter space; '
         + (f'no track behind this catch survived vetting.' if n_left == 0 else f'{n_left} candidate track(s) left after vetting.'), fontsize=8.5, color='#3a3a3a', va='top')
fig.savefig(out, bbox_inches='tight', facecolor='#ffffff')
print('wrote', out)
