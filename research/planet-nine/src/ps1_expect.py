"""Expected number of PS1 nights for each DECam track, scaled from Sedna (ps1_known.py), and a verdict.
Per band, detection chance is logistic in magnitude (50% at the PS1 single-exposure 5-sigma limit, width 0.3 mag).
Sedna's nights per band divided by its own detection chance give the number of covering epochs; a track's expected
nights are those epochs times its detection chance, for solar colours, times the share of PS1 objects whose epoch
the track predicts to within 20". A track is rejected when at most one PS1 night fits its orbit (ps1_refit.py, or
the plain match count when the prediction is tight) and at least 8 nights are expected (Poisson P(<=1) < 0.3%).
usage: ps1_expect.py ps1_sedna.csv ps1_check.csv ps1_refit.csv out.csv"""
import sys
import numpy as np, pandas as pd
LIM = {'g': 22.0, 'r': 21.8, 'i': 21.5, 'z': 20.9}
SOL = {'g': 0.44, 'r': 0.0, 'i': -0.12, 'z': -0.17}            # band - r for solar colours (DECam-like)
f = lambda m, b: 1 / (1 + np.exp((m - LIM[b]) / 0.3))
Sd = pd.read_csv(sys.argv[1]); C = pd.read_csv(sys.argv[2]); RF = pd.read_csv(sys.argv[3]).set_index('ids'); OUT = sys.argv[4]
Sd['night'] = np.floor(Sd.epochMean - 0.5).astype(int)
epochs, smag = {}, {}
for b in LIM:
    m = Sd[f'{b}MeanPSFMag']; ok = m > 0
    smag[b] = float(m[ok].median()); epochs[b] = Sd[ok].night.nunique() / f(smag[b], b)
n_band = sum(Sd[f'{b}MeanPSFMag'].gt(0).groupby(Sd.night).any().sum() for b in LIM)
extra = Sd.night.nunique() / max(n_band, 1)                     # nights with no band magnitude (single detections) scale up
print('Sedna:', {b: (round(smag[b], 2), round(epochs[b], 1)) for b in LIM}, f'{Sd.night.nunique()} nights')
rows = []
for c in C.itertuples():
    if pd.isna(getattr(c, 'ps1_objects', np.nan)):
        rows.append(dict(pix=c.pix, r=c.r_mag, verdict='not testable (' + str(c.note) + ')')); continue
    frac = c.testable / c.ps1_objects if c.ps1_objects else 0
    exp = extra * frac * sum(epochs[b] * f(c.r_mag + SOL[b], b) for b in LIM)
    if c.ids in RF.index:
        seen = int(RF.loc[c.ids, 'real_kept_nights']); how = 'refit'
    else:
        seen = int(c.matched_nights); how = 'match'
    if exp >= 8 and seen <= 1: v = 'REJECT'
    elif exp < 3: v = 'not testable (too faint or prediction too loose)'
    else: v = 'not excluded'
    rows.append(dict(pix=c.pix, ra=c.ra, dec=c.dec, r=c.r_mag, median_unc=c.median_unc, testable_frac=round(frac, 2),
                     expected_nights=round(exp, 1), seen_nights=seen, test=how, verdict=v))
R = pd.DataFrame(rows); R.to_csv(OUT, index=False); print(R.to_string()); print(R.verdict.value_counts().to_string())
