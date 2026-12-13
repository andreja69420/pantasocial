"""For a ZTF track: predict its position on the covered nights where no one-night alert was found, and ask ALeRCE
for any alert object there (any number of detections) and its detections near that time.
usage: missed_nights.py tracks.csv track_index [vmag]"""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, '/tmp/claude-0/s/059102681848/scratchpad/p9')
import numpy as np, pandas as pd, requests, glob
import linker as lk, orbit as ob
S = '/tmp/claude-0/s/059102681848/scratchpad'
CACHE = f'{S}/dl_alerce/miss'; os.makedirs(CACHE, exist_ok=True)
ALE = 'https://api.alerce.online/ztf/v1/objects'


def get(url, params, fn):
    if os.path.exists(fn):
        return json.load(open(fn))
    for k in range(4):
        try:
            r = requests.get(url, params=params, timeout=120)
            if r.status_code == 200:
                j = r.json(); json.dump(j, open(fn, 'w')); return j
        except Exception:
            pass
        time.sleep(5 * (k + 1))
    return None


T = pd.read_csv(sys.argv[1]); k = int(sys.argv[2]); V = float(sys.argv[3]) if len(sys.argv) > 3 else 19.0
t = T.iloc[k]; ids = t.ids.split(';')
zdir = os.environ.get('TNO_ZTF_DIR', f'{S}/data/ztf')
D = pd.concat([pd.read_csv(f) for f in glob.glob(f'{zdir}/pix*.csv.gz') if os.path.getsize(f) > 100 and
               abs(int(f[-12:-7]) - int(t.center)) < 400], ignore_index=True)
sub = D[D.id.isin(ids)].drop_duplicates('id').sort_values('mjd').reset_index(drop=True)
rms, X, Vv, t0, r = lk.fit_orbit(sub, np.arange(len(sub)), t.d0)
EX = pd.concat([pd.read_csv(f) for f in glob.glob(f'{zdir}/pix*_exp.csv') if abs(int(f.split('pix')[-1][:5]) - int(t.center)) < 400])
EX = EX[(EX.mjd > sub.mjd.min() - 0.5) & (EX.mjd < sub.mjd.max() + 0.5)].drop_duplicates('exposure')
pra, pde = lk.predict(X, Vv, t0, EX.mjd.values)
dra = ((pra - EX.ra.values + 180) % 360 - 180) * np.cos(np.radians(pde))
ins = (np.abs(dra) < 0.43) & (np.abs(pde - EX.dec.values) < 0.43)
OFF = {'g': 0.62, 'r': -0.19, 'i': -0.55}
EX = EX[ins].assign(pra=pra[ins], pde=pde[ins])
EX = EX[EX.depth95 - (V + EX['filter'].map(OFF).fillna(0)) > 0.5]
EX['night'] = np.floor(EX.mjd - 0.75).astype(int)
tn = set(np.floor(sub.mjd - 0.75).astype(int))
other = EX[~EX.night.isin(tn)].sort_values('mjd')
print(f'track {k}: {len(sub)} dets, fit rms {rms:.2f}", {other.night.nunique()} other covered nights, {len(other)} images')
for n, g in other.groupby('night'):
    e = g.iloc[0]
    objs = get(ALE, {'ra': e.pra, 'dec': e.pde, 'radius': 4, 'page_size': 50}, f'{CACHE}/cone_{e.pra:.5f}_{e.pde:.5f}.json')
    items = (objs or {}).get('items', [])
    found = []
    for o in items:
        dd = get(f'{ALE}/{o["oid"]}/detections', {}, f'{CACHE}/det_{o["oid"]}.json') or []
        near = [x for x in dd if any(abs(x['mjd'] - m) < 0.003 for m in g.mjd.values)]
        for x in near:
            sep = np.hypot((x['ra'] - e.pra) * np.cos(np.radians(e.pde)), x['dec'] - e.pde) * 3600
            found.append(f'{o["oid"]} ndet={o.get("ndet")} span={o.get("lastmjd", 0) - o.get("firstmjd", 0):.1f}d '
                         f'fid={x["fid"]} mag={x["magpsf"]:.2f} drb={x.get("drb")} sep={sep:.1f}"')
    print(f'night {n}: {len(g)} images {"".join(sorted(set(g["filter"])))} depth {g.depth95.max():.1f}; '
          f'{len(items)} ALeRCE objects within 4": ' + ('; '.join(found) if found else 'no detection at these times'))
