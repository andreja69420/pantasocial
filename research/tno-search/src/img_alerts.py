"""How many one-night alert objects does each covered image hold near a track? Images with none near the track
probably had their alerts withheld or lost, and should not count as a miss.
usage: img_alerts.py tracks.csv track_index vmag"""
import sys, os, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, '/tmp/claude-0/s/059102681848/scratchpad/p9')
import numpy as np, pandas as pd
import linker as lk
S = '/tmp/claude-0/s/059102681848/scratchpad'
T = pd.read_csv(sys.argv[1]); k = int(sys.argv[2]); V = float(sys.argv[3]); t = T.iloc[k]
zdir = os.environ.get('TNO_ZTF_DIR', f'{S}/data/ztf')
near = lambda f, n: abs(int(n) - int(t.center)) < 400
D = pd.concat([pd.read_csv(f) for f in glob.glob(f'{zdir}/pix?????.csv.gz') if os.path.getsize(f) > 100 and near(f, f[-12:-7])], ignore_index=True)
sub = D[D.id.isin(t.ids.split(';'))].drop_duplicates('id').sort_values('mjd').reset_index(drop=True)
rms, X, Vv, t0, r = lk.fit_orbit(sub, np.arange(len(sub)), t.d0)
EX = pd.concat([pd.read_csv(f) for f in glob.glob(f'{zdir}/pix*_exp.csv') if near(f, f.split('pix')[-1][:5])]).drop_duplicates('exposure')
EX = EX[(EX.mjd > sub.mjd.min() - 0.5) & (EX.mjd < sub.mjd.max() + 0.5)]
pra, pde = lk.predict(X, Vv, t0, EX.mjd.values)
dra = ((pra - EX.ra.values + 180) % 360 - 180) * np.cos(np.radians(pde))
ins = (np.abs(dra) < 0.43) & (np.abs(pde - EX.dec.values) < 0.43)
EX = EX[ins].assign(pra=pra[ins], pde=pde[ins])
EX = EX[EX.depth95 - (V + EX['filter'].map({'g': 0.62, 'r': -0.19, 'i': -0.55}).fillna(0)) > 0.5]
EX['night'] = np.floor(EX.mjd - 0.75).astype(int)
tn = set(np.floor(sub.mjd - 0.75).astype(int))
for e in EX.sort_values('mjd').itertuples():
    m = (np.abs(D.mjd.values - e.mjd) < 0.0005)
    sep = np.hypot((D.ra.values[m] - e.pra) * np.cos(np.radians(e.pde)), D.dec.values[m] - e.pde)
    hit = sub.mjd.sub(e.mjd).abs().min() < 0.0005
    print(f'{e.mjd:.4f} night {e.night} {"TRACK" if e.night in tn else "other"} {e.filter} depth {e.depth95:.1f}  '
          f'one-night alerts from this image: within 0.1 deg {int((sep < 0.1).sum())}, within 0.4 deg {int((sep < 0.4).sum())}'
          f'{"  <- detected" if hit else ""}')
