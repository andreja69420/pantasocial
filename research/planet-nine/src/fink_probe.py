"""Probe Fink/LSST for any 2026 Rubin alerts in small cones on a grid. usage: fink_probe.py outcsv"""
import sys, io, requests, pandas as pd
from concurrent.futures import ThreadPoolExecutor
URL = 'https://api.lsst.fink-portal.org/api/v1/conesearch'
def one(p):
    ra, dec = p
    try:
        r = requests.post(URL, json={'ra': ra, 'dec': dec, 'radius': 3600, 'n': 100, 'output-format': 'csv',
                                     'columns': 'r:ra,r:dec,r:midpointMjdTai,r:visit'}, timeout=300)
        if r.status_code != 200: return ra, dec, -1, None, None
        t = r.text.strip(); df = pd.read_csv(io.StringIO(t)) if t else pd.DataFrame()
        if not len(df): return ra, dec, 0, None, None
        df.columns = [c.split(':')[1] for c in df.columns]
        return ra, dec, len(df), df.midpointMjdTai.max(), df.visit.nunique()
    except Exception:
        return ra, dec, -1, None, None
G = [(ra, dec) for dec in (5, 15, 25) for ra in range(30, 125, 10)]
with ThreadPoolExecutor(3) as ex: R = list(ex.map(one, G))
out = pd.DataFrame(R, columns=['ra', 'dec', 'n', 'last_mjd', 'visits']); out.to_csv(sys.argv[1], index=False)
print(out.to_string())
