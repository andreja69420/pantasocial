"""Final cuts, completeness and surviving real tracks for the ZTF-alert search (data/ztf), and what it adds: a remaining
reference planet counts as newly caught with probability p_ztf * (1 - p_decam) * (1 - p_rubin).
Real ZTF tracks carry placeholder magnitudes, so the magnitude-scatter cut is applied to them at vetting instead.
usage: ztf_aggregate.py [tag]      (tag: '' for the real search, 'scr1' etc. for a scrambled-time control)"""
import sys, glob, os
import numpy as np, pandas as pd, healpy as hp
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../data')
ZD = f'{D}/ztf'; TAG = sys.argv[1] if len(sys.argv) > 1 else ''
CUT = dict(min_nights=5, rms=0.30, mag_sd=0.8, rmin=230, rmax=1400)
def passes(T):
    return (T.nights >= CUT['min_nights']) & (T.rms <= CUT['rms']) & (T.mag_sd.fillna(0) <= CUT['mag_sd']) & T.r.between(CUT['rmin'], CUT['rmax'])
real, inj = [], []
for f in sorted(glob.glob(f'{ZD}/pix*_v3')):
    pix = int(os.path.basename(f)[3:8]); b = f'{ZD}/pix{pix:05d}'
    tf = b + (f'_{TAG}' if TAG else '') + '_tracks.csv'
    if not os.path.exists(tf): continue
    T = pd.read_csv(tf)
    ok = T[passes(T)] if len(T) else T
    if len(ok): real.append(ok[ok.nsyn == 0].assign(pix=pix))
    if TAG: continue
    I = pd.read_csv(b + '_inject.csv'); I['pix'] = pix
    good = ok[(ok.nsyn >= CUT['min_nights']) & (ok.nreal <= 1)] if len(ok) else ok
    I['recovered'] = I.k.isin(set(good.src)) if len(good) else False
    inj.append(I)
real = pd.concat(real, ignore_index=True) if real else pd.DataFrame()
print(f'{"scrambled " + TAG if TAG else "real"}: tracks passing the final cuts: {len(real)} in {real.pix.nunique() if len(real) else 0} pixels')
if len(real): print(real.drop(columns=[c for c in ('ids', 'X', 'V') if c in real]).to_string(max_rows=60))
if TAG:
    real.to_csv(f'{D}/ztf_{TAG}_tracks.csv', index=False); sys.exit()
real.to_csv(f'{D}/ztf_real_tracks.csv', index=False)
I = pd.concat(inj, ignore_index=True); I.to_csv(f'{D}/ztf_injections.csv', index=False)
print(f'injected {len(I)} in {I.pix.nunique()} pixels; recovered {I.recovered.sum()} ({I.recovered.mean():.1%})')
for lo, hi in ((15, 19), (19, 20), (20, 20.8), (20.8, 21.5), (21.5, 30)):
    m = I.V.between(lo, hi, inclusive='left')
    if m.any(): print(f'  V {lo}-{hi}: {I.recovered[m].mean():.0%} of {m.sum()}')
R = pd.read_csv(f'{D}/refpop/remaining.csv'); R['pix'] = hp.ang2pix(32, R.ra.values, R.dec.values, lonlat=True)
S = pd.read_csv(f'{D}/pixel_summary.csv'); RB = pd.read_csv(f'{D}/rubin_pixel_summary.csv')
R['p_dec'] = R.pix.map(S.set_index('pix').frac).fillna(0); R['p_rub'] = R.pix.map(RB.set_index('pix').p_rub).fillna(0)
P = I.groupby('pix').agg(n_inj=('k', 'size'), n_rec=('recovered', 'sum')); P['p_ztf'] = P.n_rec / P.n_inj.clip(lower=1)
R['p_ztf'] = R.pix.map(P.p_ztf).fillna(0)
new = (R.p_ztf * (1 - R.p_dec) * (1 - R.p_rub)).sum()
pixels = len(glob.glob(f'{ZD}/pix*_v3'))
print(f'ZTF pixels searched {pixels} ({pixels * hp.nside2pixarea(32, degrees=True):.0f} deg2); remaining P9s inside {int(R.pix.isin(P.index).sum())}; '
      f'expected caught {R.p_ztf.sum():.1f}, of which not already caught by DECam or Rubin {new:.1f} = {new / len(R):.2%} of the remaining population')
P.reset_index().to_csv(f'{D}/ztf_pixel_summary.csv', index=False)
