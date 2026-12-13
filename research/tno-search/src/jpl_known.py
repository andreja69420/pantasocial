"""Is a ZTF track a known small body? Asks the JPL Small-Body Identification API at the first and last alert
(positions from the cached ALeRCE detections) and reports a known object within RAD arcsec of both.
usage: jpl_known.py tracks.csv track_index   -> prints 'KNOWN <name> <sep>"' or 'UNKNOWN <note>'"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pandas as pd
import known_check as kc
S = '/tmp/claude-0/s/059102681848/scratchpad'
RAD = 15.0

T = pd.read_csv(sys.argv[1]); k = int(sys.argv[2])
L = []
for oid in T.ids[k].split(';'):
    fn = f'{S}/dl_alerce/trk/{oid}.json'
    if os.path.exists(fn):
        L += [dict(mjd=d['mjd'], ra=d['ra'], dec=d['dec']) for d in json.load(open(fn)) if d.get('mjd')]
if not L:
    print('UNKNOWN no cached alert positions'); sys.exit()
D = pd.DataFrame(L).sort_values('mjd')
hits = []
for r in (D.iloc[0], D.iloc[-1]):
    res = kc.ident(float(r.ra), float(r.dec), float(r.mjd), 'I41', hw=0.05)
    if not isinstance(res, dict) or ('n_second_pass' not in res and res.get('warning') != 'no matching records'):
        print(f'UNKNOWN JPL query failed: {str(res)[:120]}'); sys.exit()
    hits.append({x[0]: float(x[5]) for x in res.get('data_second_pass') or [] if float(x[5]) <= RAD})
both = set(hits[0]) & set(hits[1])
if both:
    n = min(both, key=lambda x: hits[0][x])
    print(f'KNOWN {n.replace(" ", "_")} {hits[0][n]:.1f}"')
else:
    print(f'UNKNOWN no known object within {RAD:.0f}" at first and last alert')
