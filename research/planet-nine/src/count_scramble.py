"""Tally the time-scrambled false-positive control: tracks passing the same final cuts and point-source test as the
real search, per sampled pixel, scaled to the whole search by stratum (crowded / uncrowded).
usage: count_scramble.py [sample.csv pixdir seed out.csv]   (defaults: the 2" control in data/pix, seed 1)"""
import sys, os
import numpy as np, pandas as pd
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../data')
CUT = dict(min_nights=5, rms=0.30, mag_sd=0.8, rmin=230, rmax=1400)
Q_LO, Q_HI = 0.65, 2.4
EXP = pd.read_csv(f'{D}/exposures_depth_all.csv', usecols=['mjd', 'ra', 'dec', 'fwhm'])
def good_nights(o, ids):
    o = o.loc[ids.split(';')]; nights = set()
    for _, d in o.iterrows():
        m = EXP[(abs(EXP.mjd - d.mjd) < 0.06) & (np.hypot((EXP.ra - d.ra) * np.cos(np.radians(d.dec)), EXP.dec - d.dec) < 1.1)]
        if len(m) and Q_LO <= d.fwhm / m.fwhm.mean() <= Q_HI: nights.add(int(np.floor(d.mjd - 0.5)))
    return len(nights)
A = sys.argv[1:] + [None] * 4
SAMPLE, PIXDIR, SEED, OUT = A[0] or 'scramble_sample.csv', A[1] or 'pix', int(A[2] or 1), A[3] or 'scramble_counts.csv'
S = pd.read_csv(f'{D}/{SAMPLE}'); res = []
for _, s in S.iterrows():
    f = f'{D}/{PIXDIR}/pix{s.pix:05d}_scr{SEED}_tracks.csv'
    if not os.path.exists(f): continue
    T = pd.read_csv(f)
    ok = T[(T.nights >= CUT['min_nights']) & (T.rms <= CUT['rms']) & (T.mag_sd.fillna(0) <= CUT['mag_sd']) & T.r.between(CUT['rmin'], CUT['rmax'])]
    n_psf = 0
    if len(ok):
        o = pd.read_csv(f'{D}/{PIXDIR}/pix{s.pix:05d}.csv.gz', usecols=['id', 'ra', 'dec', 'mjd', 'fwhm']).assign(id=lambda x: x.id.astype(str)).drop_duplicates('id').set_index('id')
        n_psf = sum(good_nights(o, i) >= CUT['min_nights'] for i in ok.ids)
    res.append(dict(pix=s.pix, stratum=s.stratum, n_stratum=s.n_stratum, tracks=len(T), pass_cuts=len(ok), pass_psf=n_psf))
R = pd.DataFrame(res); print(R.to_string(index=False))
tot = 0
for st, g in R.groupby('stratum'):
    m = g.pass_psf.mean(); n = g.n_stratum.iloc[0]; tot += m * n
    print(f'{st}: {len(g)} pixels sampled, {g.pass_psf.sum()} chance tracks pass all cuts -> {m:.3f} per pixel x {n} pixels = {m * n:.1f} expected')
print(f'expected chance tracks passing the final cuts over the whole search: {tot:.1f}')
R.to_csv(f'{D}/{OUT}', index=False)
