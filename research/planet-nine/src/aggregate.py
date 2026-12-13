"""Apply final track cuts uniformly to real and synthetic tracks across all searched pixels."""
import sys, glob, os
import numpy as np, pandas as pd
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../data/pix')
Q_PASS = 0.97
CUT = dict(min_nights=5, min_seasons=1, rms=0.30, mag_sd=0.8, rmin=230, rmax=1400)
def passes(T):
    return ((T.nights >= CUT['min_nights']) & (T.seasons >= CUT['min_seasons']) & (T.rms <= CUT['rms']) &
            (T.mag_sd.fillna(0) <= CUT['mag_sd']) & T.r.between(CUT['rmin'], CUT['rmax']))
tr, inj, pixlist = [], [], []
for f in sorted(glob.glob(f'{D}/pix*_tracks.csv')):
    if not os.path.exists(f.replace('_tracks.csv', '_v3')):
        continue     # searched before the static-veto / pixel-edge injection fix
    T = pd.read_csv(f); I = pd.read_csv(f.replace('_tracks', '_inject'))
    pix = int(os.path.basename(f)[3:8]); I['pix'] = pix
    pixlist.append(pix)
    if not len(T):
        I['recovered'] = False; inj.append(I); continue
    ok = T[passes(T)]
    good = ok[(ok.nsyn >= CUT['min_nights']) & (ok.nreal <= 1)]
    rng = np.random.default_rng(pix)
    nn = good.groupby('src').nights.max()
    rec = set(nn.index[rng.binomial(nn.values, Q_PASS) >= CUT['min_nights']]) if len(nn) else set()
    I['recovered'] = I.k.isin(rec)
    tr.append(ok[ok.nsyn == 0]); inj.append(I)
real = pd.concat(tr, ignore_index=True) if tr else pd.DataFrame()
# point-source test: catalog FWHM / exposure seeing within [0.65, 2.4]. All 58 NSC detections of the known TNOs
# 2015 BP519 and 2014 UZ224 fall in 0.76-2.13 (data/validate/tno_quality.csv); charge an assumed 3% per-detection loss
Q_LO, Q_HI, Q_PASS = 0.65, 2.4, 0.97
EXP = pd.read_csv(f'{D}/../exposures_depth_all.csv', usecols=['mjd', 'ra', 'dec', 'fwhm'])
_pixcache = {}
def good_nights(row):
    if row.pix not in _pixcache:
        _pixcache.clear(); _pixcache[row.pix] = pd.read_csv(f'{D}/pix{row.pix:05d}.csv.gz', usecols=['id', 'ra', 'dec', 'mjd', 'fwhm']).assign(id=lambda x: x.id.astype(str)).drop_duplicates('id').set_index('id')
    o = _pixcache[row.pix].loc[row.ids.split(';')]
    nights = set()
    for _, d in o.iterrows():
        m = EXP[(abs(EXP.mjd - d.mjd) < 0.06) & (np.hypot((EXP.ra - d.ra) * np.cos(np.radians(d.dec)), EXP.dec - d.dec) < 1.1)]
        if len(m) and Q_LO <= d.fwhm / m.fwhm.mean() <= Q_HI:
            nights.add(int(np.floor(d.mjd - 0.5)))
    return len(nights)
if len(real):
    real = real.sort_values('pix').reset_index(drop=True)
    real['good_nights'] = [good_nights(r) for r in real.itertuples()]
    print(f'real tracks before point-source test: {len(real)}; after (>= {CUT["min_nights"]} nights of PSF-like detections): {(real.good_nights >= CUT["min_nights"]).sum()}')
    real = real[real.good_nights >= CUT['min_nights']]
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
# share of the remaining (not-yet-excluded) reference population this search would have caught
import healpy as hp
R = pd.read_csv(f'{D}/../refpop/remaining.csv'); R['pix'] = hp.ang2pix(32, R.ra.values, R.dec.values, lonlat=True)
P = I.groupby('pix').agg(n_inj=('k', 'size'), n_rec=('recovered', 'sum')).reindex(pixlist, fill_value=0).rename_axis('pix').reset_index()
P['n_rem'] = P.pix.map(R.groupby('pix').size()).fillna(0).astype(int)
P['skipped'] = [os.path.exists(f'{D}/pix{p:05d}_SKIPPED') for p in P.pix]
P['frac'] = np.where(P.n_inj > 0, P.n_rec / P.n_inj.clip(lower=1), 0.0)
P['tested'] = P.n_rem * P.frac
P.to_csv(f'{D}/../pixel_summary.csv', index=False)
area = len(P) * hp.nside2pixarea(32, degrees=True)
print(f'pixels {len(P)} ({area:.0f} deg2), skipped crowded {int(P.skipped.sum())}; remaining P9s in them {P.n_rem.sum()} '
      f'({P.n_rem.sum()/len(R):.1%} of {len(R)}); expected caught {P.tested.sum():.0f} = {P.tested.sum()/len(R):.1%} of the remaining population')
