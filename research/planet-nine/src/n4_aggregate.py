"""What the 4-night extension adds. In a pixel where every real 4-night track is rejected (or there is none), the DECam
search's completeness rises from the 5-night value to the 4-night value (both from injections). A remaining reference
planet there counts as newly caught with probability (f4 - f5) * (1 - p_rubin) * (1 - p_ztf).
Writes data/pixel_summary_dec.csv, the DECam completeness per pixel after the extension.
usage: n4_aggregate.py"""
import os
import numpy as np, pandas as pd, healpy as hp
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../data')
R = pd.read_csv(f'{D}/refpop/remaining.csv'); R['pix'] = hp.ang2pix(32, R.ra.values, R.dec.values, lonlat=True)
S5 = pd.read_csv(f'{D}/pixel_summary.csv'); S5['frac'] = np.where(S5.skipped, 0, S5.frac); S5 = S5.set_index('pix')
S4 = pd.read_csv(f'{D}/pixel_summary_n4.csv'); S4['frac'] = np.where(S4.skipped, 0, S4.frac); S4 = S4.set_index('pix')
RB = pd.read_csv(f'{D}/rubin_pixel_summary.csv').set_index('pix'); Z = pd.read_csv(f'{D}/ztf_pixel_summary.csv').set_index('pix')
R['f5'] = R.pix.map(S5.frac).fillna(0); R['f4'] = R.pix.map(S4.frac).fillna(0)
R['pr'] = R.pix.map(RB.p_rub).fillna(0); R['pz'] = R.pix.map(Z.p_ztf).fillna(0)
T = pd.read_csv(f'{D}/final_real_tracks_n4.csv'); ntr = T[T.nights == 4].groupby('pix').ids.nunique()
V = pd.read_csv(f'{D}/vet_n4_pixels.csv') if os.path.exists(f'{D}/vet_n4_pixels.csv') else pd.DataFrame(columns=['pix', 'resolved'])
res = set(V[V.resolved.astype(bool)].pix)
if os.path.exists(f'{D}/n4_ps1_resolved.csv'):     # last open track rejected by the PS1 precovery check
    res |= set(pd.read_csv(f'{D}/n4_ps1_resolved.csv').pix)
unres = set(V.pix) - res
R['ntr'] = R.pix.map(ntr).fillna(0).astype(int)
R['clear'] = (R.ntr == 0) | R.pix.isin(res)
R['f'] = np.where(R.clear, np.maximum(R.f4, R.f5), R.f5)
N = len(R)
base = 1 - (1 - R.f5) * (1 - R.pr) * (1 - R.pz); new = 1 - (1 - R.f) * (1 - R.pr) * (1 - R.pz)
gain_pix = R.assign(g=new - base).groupby('pix').agg(g=('g', 'sum'), ntr=('ntr', 'first'), clear=('clear', 'first'))
gp = gain_pix[gain_pix.g > 0]
print(f'pixels gaining: {len(gp)}; with no 4-night track {int((gp.ntr == 0).sum())}, vetted and resolved {int(gp.index.isin(res).sum())}')
print(f'vetted pixels: {len(V)}; resolved {len(res)}, unresolved {len(unres)}')
print(f'newly caught {(new - base).sum():.1f} = {(new - base).sum() / N:.2%} of the remaining population; '
      f'all searches together {new.mean():.2%} of the remaining (before: {base.mean():.2%})')
exc = 1 - 0.217 * (1 - new.mean())
print(f'excluded overall {exc:.1%}; untested {1 - exc:.1%}; from even prior odds: {(1 - exc) / (2 - exc):.1%}')
E = S5.reset_index()[['pix', 'skipped', 'frac']].copy()
E['frac'] = np.where(E.pix.isin(set(R.pix[R.clear])), np.maximum(E.frac, E.pix.map(S4.frac).fillna(0)), E.frac)
E.to_csv(f'{D}/pixel_summary_dec.csv', index=False)          # DECam completeness per pixel after the 4-night extension
pot = R.assign(g=(np.maximum(R.f4, R.f5) - R.f5) * (1 - R.pr) * (1 - R.pz)).g.sum()
print(f'ceiling if every pixel were resolved: {pot:.1f} = {pot / N:.2%}')
