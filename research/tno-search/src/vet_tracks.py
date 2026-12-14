"""Vet single-season tracks from run_ztf_tno.py.
For each track: refit the orbit, predict it at every image of the source survey within 60 days of the track,
and count images that covered the predicted position deeply enough but have no detection there (missing),
versus images where a detection sits on the prediction (extra nights picked up outside the track). For NSC, also
the other exposures of the track's own nights that should have repeated a single-measurement detection (p_same);
pval_all = pval * p_same.
usage: vet_tracks.py tracks.csv src(ztf|nsc) out.csv [pixlist for nsc]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd, healpy as hp
from scipy.stats import binom
import tlink as tl, linker as lk, orbit as ob

S = '/tmp/claude-0/s/059102681848/scratchpad'
T = pd.read_csv(sys.argv[1]); SRC = sys.argv[2]; OUT = sys.argv[3]
os.environ['TNO_SRC'] = SRC
if len(sys.argv) > 4:
    os.environ['TNO_NSC_PIX'] = open(sys.argv[4]).read().strip()
import run_ztf_tno as R
D = R.load().reset_index(drop=True)
if SRC == 'ztf':
    import glob
    EX = pd.concat([pd.read_csv(f) for f in glob.glob(f'{R.ZDIR}/pix?????_exp.csv')]).drop_duplicates('exposure')
    HALF, AV, MARG, BOX = 0.43, 0.40, 0.5, True
else:
    EX = pd.read_csv(f'{S}/data/exposures_depth_all.csv')
    EX = EX[(EX.exptime >= 30) & EX['filter'].isin(list('grizY'))]
    HALF, AV, MARG, BOX = 1.0, 0.65, 0.5, False
for k in ('mjd', 'ra', 'dec', 'depth95'):
    EX[k] = pd.to_numeric(EX[k], errors='coerce')
EX = EX.dropna(subset=['mjd', 'ra', 'dec', 'depth95'])
EX['night'] = np.floor(EX.mjd - 0.75).astype(int)
OFF = {'g': 0.62, 'r': -0.19, 'i': -0.55, 'z': -0.65, 'Y': -0.7}
tree = None
from scipy.spatial import cKDTree
U = ob.unit(D.ra.values, D.dec.values); tree = cKDTree(U)
DO = np.argsort(D.mjd.values, kind='stable'); DM = D.mjd.values[DO]
if SRC == 'nsc':
    # all short-lived NSC objects, unfiltered: a moving body's measurements on one night are split into chunks of
    # 1-4 consecutive exposures, each listed at its mean time with deltamjd its time span
    NDET = pd.concat([pd.read_csv(f'{S}/data/pix/pix{p:05d}.csv.gz', usecols=['id', 'ra', 'dec', 'mjd', 'deltamjd', 'ndet', 'gmag',
                                                                             'rmag', 'imag', 'zmag', 'ymag'])
                      for p in R.NSC_PIX]).astype({'id': str}).drop_duplicates('id').set_index('id')
    NTREE = cKDTree(ob.unit(NDET.ra.values, NDET.dec.values)); NM, NDM = NDET.mjd.values, NDET.deltamjd.values

rows = []
for t in T.itertuples():
    ids = t.ids.split(';')
    sub = D[D.id.isin(ids)].sort_values('mjd').reset_index(drop=True)
    sub['night'] = np.floor(sub.mjd - 0.75).astype(int)
    rms, X, V, t0, r = lk.fit_orbit(sub, np.arange(len(sub)), t.d0)
    pad = float(os.environ.get('VET_PAD', 60)); m0, m1 = sub.mjd.min() - pad, sub.mjd.max() + pad
    E = EX[(EX.mjd > m0) & (EX.mjd < m1)]
    pra, pde = lk.predict(X, V, t0, E.mjd.values)
    dra = ((pra - E.ra.values + 180) % 360 - 180) * np.cos(np.radians(pde))
    inside = (np.abs(dra) < HALF) & (np.abs(pde - E.dec.values) < HALF) if BOX else np.hypot(dra, pde - E.dec.values) < HALF
    E = E[inside].assign(pra=pra[inside], pde=pde[inside])
    Vest = np.nanmedian(sub.mag.values) + 0.2 if 'mag' in sub and sub.mag.notna().any() else float(os.environ.get('VEST', 19.0))
    E = E[E.depth95.values - (Vest + E['filter'].map(OFF).fillna(0).values) > MARG]
    track_nights = set(sub.night)
    other = E[~E.night.isin(track_nights)]
    if SRC == 'ztf' and len(other):
        # ZTF issues no alerts at all from some crowded quadrants; count an image only if it produced another
        # one-night alert in the same quadrant (Quaoar, V=18.9, went unseen on 7 such alert-free nights in July 2026)
        tid = set(ids); live = []
        for e in other.itertuples():
            a, b = np.searchsorted(DM, [e.mjd - 0.0005, e.mjd + 0.0005]); kk = DO[a:b]
            box = (np.abs(((D.ra.values[kk] - e.ra + 180) % 360 - 180) * np.cos(np.radians(e.dec))) < HALF) & \
                  (np.abs(D.dec.values[kk] - e.dec) < HALF)
            live.append(any(i not in tid for i in D.id.values[kk][box]))
        other = other[np.array(live, bool)]
    # detections near the prediction on the other covered nights
    hits = set()
    if len(other):
        q = tree.query_ball_point(ob.unit(other.pra.values, other.pde.values), np.radians(3.0 / 3600))
        for (n, mj), lst in zip(other[['night', 'mjd']].values, q):
            for k in lst:
                if abs(D.mjd.values[k] - mj) < 0.01:
                    hits.add(n)
    on = other.night.nunique()
    nh = len(hits)
    p_night = 1 - (1 - AV) ** other.groupby('night').size().clip(upper=3).mean() if on else 0
    pval = binom.cdf(nh, on, p_night) if on else 1.0
    # Same night (NSC): a detection made of a single measurement (ndet 1) should repeat on the other exposures of
    # that night, within 3 h, that covered it with depth to spare; NSC would have merged those measurements with it
    # or listed them beside it. A brightness of the detection itself or the track median, whichever is fainter.
    same_n = same_h = 0
    if SRC == 'nsc':
        for d in sub.itertuples():
            if d.id not in NDET.index or NDET.at[d.id, 'ndet'] != 1:
                continue
            m = NDET.loc[d.id, ['gmag', 'rmag', 'imag', 'zmag', 'ymag']].astype(float)
            b = m.idxmin()[0].replace('y', 'Y')
            vd = max(m.min() - OFF[b], Vest)
            W = E[(np.abs(E.mjd - d.mjd) < 0.125) &
                  ~((E.mjd - 0.0005 <= d.mjd) & (d.mjd <= E.mjd + E.exptime / 86400 + 0.0005))]
            W = W[W.depth95.values - (vd + W['filter'].map(OFF).fillna(0).values) > 0.5]
            if not len(W):
                continue
            q = NTREE.query_ball_point(ob.unit(W.pra.values, W.pde.values), np.radians(3.0 / 3600))
            for (mj, ex), lst in zip(W[['mjd', 'exptime']].values, q):
                same_n += 1
                same_h += any(NM[k] - NDM[k] - 0.0005 <= mj + ex / 86400 and mj - 0.0005 <= NM[k] + NDM[k] for k in lst)
    p_same = binom.cdf(same_h, same_n, AV) if same_n else 1.0
    el = ob.elements(X, V)
    rows.append(dict(track=t.Index, center=t.center, win=t.win, ra=sub.ra.mean(), dec=sub.dec.mean(), mjd0=sub.mjd.min(),
                     n=len(sub), nights=sub.night.nunique(), arc=sub.mjd.max() - sub.mjd.min(), rms=rms, r=np.linalg.norm(X),
                     a=el[0], e=el[1], inc=el[2], mag=Vest, other_nights=on, other_hits=nh, p_night=p_night, pval=pval,
                     same_exp=same_n, same_hits=same_h, p_same=p_same, pval_all=pval * p_same,
                     ids=t.ids))
    print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in rows[-1].items() if k != 'ids'}, flush=True)
pd.DataFrame(rows).to_csv(OUT, index=False)
