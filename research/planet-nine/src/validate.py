"""Recover known distant TNOs in NSC DR2 as short-lived objects (pipeline sensitivity check)."""
import sys, requests, io; sys.path.insert(0, '.')
import numpy as np, pandas as pd
from tap import tap
from concurrent.futures import ThreadPoolExecutor
from astropy.time import Time
def horizons(des):
    r = requests.get('https://ssd.jpl.nasa.gov/api/horizons.api', params={
        'COMMAND': f"'DES={des};'", 'format': 'text', 'EPHEM_TYPE': 'OBSERVER', 'CENTER': "'807'",
        'START_TIME': "'2013-08-01'", 'STOP_TIME': "'2019-03-01'", 'STEP_SIZE': "'1 d'", 'QUANTITIES': "'1,9'",
        'ANG_FORMAT': 'DEG', 'CSV_FORMAT': 'YES'}, timeout=120).text
    body = r.split('$$SOE')[1].split('$$EOE')[0].strip().split('\n')
    rows = [[x.strip() for x in l.split(',')] for l in body]
    t = Time([x[0] for x in rows], format='iso' if False else None, scale='utc') if False else None
    mjd = Time([pd.Timestamp(x[0]).to_pydatetime() for x in rows]).mjd
    return pd.DataFrame({'mjd': mjd, 'ra': [float(x[3]) for x in rows], 'dec': [float(x[4]) for x in rows], 'V': [float(x[5]) for x in rows]})
out = []
for des in ('2015 BP519', '2014 UZ224'):
    e = horizons(des)
    e['season'] = np.where(Time(e.mjd, format='mjd').datetime64.astype('datetime64[M]').astype(int) % 12 + 1 >= 7,
                           Time(e.mjd, format='mjd').datetime64.astype('datetime64[Y]').astype(int) + 1970,
                           Time(e.mjd, format='mjd').datetime64.astype('datetime64[Y]').astype(int) + 1969)
    boxes = []
    for s, g in e.groupby('season'):
        boxes.append((s, g.ra.min() - 0.05, g.ra.max() + 0.05, g.dec.min() - 0.05, g.dec.max() + 0.05))
    def q(b):
        s, a0, a1, d0, d1 = b
        return s, tap(f"SELECT id, ra, dec, mjd, deltamjd, ndet, gmag, rmag, imag, zmag FROM nsc_dr2.object WHERE ra BETWEEN {a0} AND {a1} AND dec BETWEEN {d0} AND {d1} AND deltamjd < 1.0", timeout=900)
    objs = []
    with ThreadPoolExecutor(2) as ex:
        for s, txt in ex.map(q, boxes):
            objs.append(pd.read_csv(io.StringIO(txt)))
    o = pd.concat(objs, ignore_index=True)
    era = np.interp(o.mjd, e.mjd, e.ra); ede = np.interp(o.mjd, e.mjd, e.dec)
    o['sep'] = np.hypot((o.ra - era) * np.cos(np.radians(o.dec)), o.dec - ede) * 3600
    hit = o[o.sep < 2.0]
    print(f'== {des}: V {e.V.median():.1f}; short-lived objects in track boxes {len(o)}; recovered on {hit.mjd.round().nunique()} nights')
    print(hit[['id', 'ra', 'dec', 'mjd', 'ndet', 'gmag', 'rmag', 'imag', 'zmag', 'sep']].sort_values('mjd').to_string())
    hit.assign(obj=des).to_csv(f'../data/validate_{des.replace(" ", "_")}.csv', index=False)
