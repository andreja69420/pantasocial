"""How often do chance tracks pass the Planet Nine-like orbit test? Runs vet_deep's p9_fit on scrambled-time tracks
that pass the same final cuts and point-source test as the real search (count_scramble.py), with the scrambled epochs
rebuilt exactly as search_pixel.py made them.
usage: vet_scramble_p9.py sample.csv pixdir seed out.csv     (env P9_VETO_ARCSEC / P9_MAX_DET / P9_MAG_FLOOR as in the run)"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd, healpy as hp
import search_pixel as sp
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'vet_deep.py')).read()
exec(src[:src.index('T = pd.read_csv(sys.argv[1])')], ns := {'__file__': os.path.abspath(__file__)})
p9_fit = ns['p9_fit']
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../data')
SAMPLE, PIXDIR, SEED, OUT = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
CUT = dict(min_nights=5, rms=0.30, mag_sd=0.8, rmin=230, rmax=1400)
EXP = pd.read_csv(f'{D}/exposures_depth_all.csv', usecols=['mjd', 'ra', 'dec', 'fwhm'])
REF = pd.read_csv(f'{D}/refpop/remaining.csv'); REF['pix'] = hp.ang2pix(32, REF.ra.values, REF.dec.values, lonlat=True)

def good_nights(o, ids):
    o = o.loc[ids.split(';')]; nights = set()
    for _, d in o.iterrows():
        m = EXP[(abs(EXP.mjd - d.mjd) < 0.06) & (np.hypot((EXP.ra - d.ra) * np.cos(np.radians(d.dec)), EXP.dec - d.dec) < 1.1)]
        if len(m) and 0.65 <= d.fwhm / m.fwhm.mean() <= 2.4: nights.add(int(np.floor(d.mjd - 0.5)))
    return len(nights)

def scrambled_det(pixfile, pix):
    det = sp.load(pixfile); cand = REF[REF.pix == pix]
    mag_lim = float(np.clip(np.percentile(cand.V, 95) + 0.6, 21.5, 24.0)) if len(cand) >= 5 else 24.0
    det = det[det.mag < mag_lim].reset_index(drop=True)
    if len(det) > sp.MAX_DET:
        mag_lim = float(np.sort(det.mag.values)[sp.MAX_DET - 1]); det = det[det.mag < mag_lim].reset_index(drop=True)
    r2 = np.random.default_rng(1000 * pix + SEED)
    nm = det.groupby('night').mjd.median(); perm = dict(zip(nm.index, r2.permutation(nm.values)))
    det['mjd'] = det.mjd + det.night.map(perm) - det.night.map(nm)
    det['id'] = det.id.astype(str)
    return det.drop_duplicates('id').set_index('id')

res = []
for _, s in pd.read_csv(f'{D}/{SAMPLE}').iterrows():
    f = f'{D}/{PIXDIR}/pix{s.pix:05d}_scr{SEED}_tracks.csv'
    if not os.path.exists(f): continue
    T = pd.read_csv(f)
    ok = T[(T.nights >= CUT['min_nights']) & (T.rms <= CUT['rms']) & (T.mag_sd.fillna(0) <= CUT['mag_sd']) & T.r.between(CUT['rmin'], CUT['rmax'])]
    if not len(ok): continue
    pixfile = f'{D}/{PIXDIR}/pix{s.pix:05d}.csv.gz'
    o = pd.read_csv(pixfile, usecols=['id', 'ra', 'dec', 'mjd', 'fwhm']).assign(id=lambda x: x.id.astype(str)).drop_duplicates('id').set_index('id')
    ok = ok[[good_nights(o, i) >= CUT['min_nights'] for i in ok.ids]]
    if not len(ok): continue
    det_s = scrambled_det(pixfile, int(s.pix)); rng = np.random.default_rng(int(s.pix))
    for _, t in ok.iterrows():
        d = det_s.loc[t.ids.split(';')].reset_index().sort_values('mjd').reset_index(drop=True)
        X = np.array([float(v) for v in t.X.split(';')])
        rms, x, score, pen = p9_fit(d, X, float(t.t), rng)
        passes = bool(pen < 1e-2 and rms <= 0.30)
        res.append(dict(pix=s.pix, ra=round(t.ra, 4), dec=round(t.dec, 4), r=round(t.r, 1), rms_free=round(t.rms, 3),
                        p9_rms=round(rms, 3), p9_penalty=round(pen, 4), p9_like=passes))
        print(res[-1], flush=True)
R = pd.DataFrame(res); R.to_csv(f'{D}/{OUT}', index=False)
if len(R): print(f'{R.p9_like.sum()} of {len(R)} chance tracks pass the Planet Nine-like orbit test')
