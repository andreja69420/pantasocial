"""Check candidate tracks against known small bodies with the JPL Small-Body Identification API.
For up to 3 detections per track (first, middle, last) it asks for known objects within a small field
around the detection at its epoch, as seen from the given MPC observatory code.
usage: known_check.py tracks.csv det_source(ztf|nsc) out.csv"""
import sys, os, json, time, zlib
import numpy as np, pandas as pd, requests
S = '/tmp/claude-0/s/059102681848/scratchpad'
CACHE = f'{S}/dl_sbid'
URL = 'https://ssd-api.jpl.nasa.gov/sb_ident.api'


def sexa(x, hours):
    v = x / 15.0 if hours else x
    sg = 'M' if v < 0 else ''
    v = abs(v); d = int(v); m = int((v - d) * 60); s = (v - d - m / 60) * 3600
    if s >= 59.995:
        s = 0; m += 1
    if m >= 60:
        m = 0; d += 1
    return f'{sg}{d:02d}-{m:02d}-{s:05.2f}'


def ident(ra, dec, mjd, code, hw=0.02):
    key = f'{code}_{mjd:.6f}_{ra:.5f}_{dec:.5f}_{hw}'
    fn = f'{CACHE}/{zlib.crc32(key.encode()):08x}.json'
    if os.path.exists(fn):
        return json.load(open(fn))
    p = {'sb-kind': 'a', 'mpc-code': code, 'obs-time': f'{mjd + 2400000.5:.6f}', 'fov-ra-center': sexa(ra, True),
         'fov-dec-center': sexa(dec, False), 'fov-ra-hwidth': hw, 'fov-dec-hwidth': hw,
         'two-pass': 'true', 'suppress-first-pass': 'true'}
    for k in range(5):
        try:
            r = requests.get(URL, params=p, timeout=180)
            if r.status_code == 200:
                j = r.json(); json.dump(j, open(fn, 'w')); return j
            err = f'{r.status_code} {r.text[:200]}'
        except Exception as e:
            err = repr(e)
        print('retry', err[:200], file=sys.stderr, flush=True); time.sleep(10 * (k + 1))
    return None


def nearest(j):
    if not j or 'data_second_pass' not in j:
        return None, np.inf, np.nan
    best = (None, np.inf, np.nan)
    for row in j['data_second_pass']:
        d = float(row[5]); v = row[6]
        if d < best[1]:
            best = (row[0], d, v)
    return best


if __name__ == '__main__':
    T = pd.read_csv(sys.argv[1]); src = sys.argv[2]; out = sys.argv[3]
    code = 'I41' if src == 'ztf' else 'W84'
    DET = pd.read_csv(sys.argv[4]) if len(sys.argv) > 4 else None
    rows = []
    for t in T.itertuples():
        ids = t.ids.split(';')
        sub = DET[DET.id.isin(ids)].sort_values('mjd')
        pick = sub.iloc[np.unique([0, len(sub) // 2, len(sub) - 1])]
        names = []; dmin = np.inf
        for p in pick.itertuples():
            nm, d, v = nearest(ident(p.ra, p.dec, p.mjd, code))
            names.append(f'{nm}|{d:.1f}|{v}'); dmin = min(dmin, d)
        rows.append(dict(track=t.Index, ra=t.ra, dec=t.dec, n=t.n, nights=t.nights, r=t.r, a=t.a, e=t.e, inc=t.inc,
                         rms=t.rms, known_min_sep=dmin, known=' / '.join(names)))
        print(rows[-1], flush=True)
    pd.DataFrame(rows).to_csv(out, index=False)
