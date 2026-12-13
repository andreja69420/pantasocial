"""Apply final track cuts uniformly to real and synthetic tracks across all searched pixels."""
import sys, glob, os
import numpy as np, pandas as pd
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../data/pix')
CUT = dict(min_nights=5, min_seasons=2, rms=0.35, mag_sd=0.6, rmin=230, rmax=1400)
def passes(T):
    return ((T.nights >= CUT['min_nights']) & (T.seasons >= CUT['min_seasons']) & (T.rms <= CUT['rms']) &
            (T.mag_sd.fillna(0) <= CUT['mag_sd']) & T.r.between(CUT['rmin'], CUT['rmax']))
tr, inj = [], []
for f in sorted(glob.glob(f'{D}/pix*_tracks.csv')):
    T = pd.read_csv(f); I = pd.read_csv(f.replace('_tracks', '_inject'))
    pix = int(os.path.basename(f)[3:8]); I['pix'] = pix
    ok = T[passes(T)]
    rec = set(ok[(ok.nsyn >= CUT['min_nights']) & (ok.nreal <= 1)].src)
    I['recovered'] = I.k.isin(rec)
    tr.append(ok[ok.nsyn == 0]); inj.append(I)
real = pd.concat(tr, ignore_index=True) if tr else pd.DataFrame()
I = pd.concat(inj, ignore_index=True)
print(f'pixels searched: {I.pix.nunique()}; final cuts {CUT}')
print(f'real tracks passing final cuts: {len(real)}')
if len(real): print(real.drop(columns=['ids', 'X', 'V']).sort_values('nights', ascending=False).head(30).to_string())
print(f'injected synthetic P9s: {len(I)}; recovered: {I.recovered.sum()} ({I.recovered.mean():.1%})')
for lo, hi in ((15, 21), (21, 22), (22, 22.5), (22.5, 23), (23, 23.5), (23.5, 30)):
    m = I.V.between(lo, hi, inclusive='left')
    if m.any(): print(f'  V {lo}-{hi}: {I.recovered[m].mean():.0%} of {m.sum()}')
for k in (5, 7, 10):
    m = I.nights_visible >= k; print(f'  visible on >= {k} nights: {I.recovered[m].mean():.0%} of {m.sum()}')
real.to_csv(f'{D}/../final_real_tracks.csv', index=False); I.to_csv(f'{D}/../final_injections.csv', index=False)
