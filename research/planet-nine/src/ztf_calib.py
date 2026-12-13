"""Alert efficiency of ZTF for a known distant body: for every ZTF image that IRSA MOST says covered it, was there a
public alert (in ALeRCE) at its predicted position at that time?
usage: ztf_calib.py most.csv out.csv"""
import sys, time, io, json
from concurrent.futures import ThreadPoolExecutor
import numpy as np, pandas as pd, requests
M = pd.read_csv(sys.argv[1]); OUT = sys.argv[2]
M['mjd'] = M.obsjd - 2400000.5
S = requests.Session()


def get(url, params, tries=4):
    for k in range(tries):
        try:
            r = S.get(url, params=params, timeout=120)
            if r.status_code == 200:
                return r
        except Exception:
            pass
        time.sleep(3 * (k + 1))
    return None


# image metadata (depth, program group) by processed-image id
meta = []
pids = M.pid.astype(int).unique()
for i in range(0, len(pids), 300):
    r = get('https://irsa.ipac.caltech.edu/ibe/search/ztf/products/sci',
            {'ct': 'csv', 'where': f'pid IN ({",".join(map(str, pids[i:i + 300]))})', 'COLUMNS': 'pid,maglimit,seeing,ipac_gid,infobits'})
    if r is not None and r.text.startswith('pid'):
        meta.append(pd.read_csv(io.StringIO(r.text)))
meta = pd.concat(meta).drop_duplicates('pid')
M = M.merge(meta, on='pid', how='left')
print(f'{len(M)} images, depth known for {M.maglimit.notna().sum()}', flush=True)

M['night'] = np.floor(M.mjd - 0.5).astype(int)
ALE = 'https://api.alerce.online/ztf/v1/objects/'


def night_dets(g):
    ra, dec = g.ra_obj.mean(), g.dec_obj.mean()
    rad = 3600 * np.hypot((g.ra_obj.max() - g.ra_obj.min()) * np.cos(np.radians(dec)), g.dec_obj.max() - g.dec_obj.min()) / 2 + 10
    r = get(ALE, {'ra': ra, 'dec': dec, 'radius': rad, 'firstmjd': [g.mjd.min() - 0.02, g.mjd.max() + 0.02], 'page_size': 100})
    if r is None:
        return None
    out = []
    for it in r.json().get('items', []):
        d = get(f'https://api.alerce.online/ztf/v1/objects/{it["oid"]}/detections', {})
        if d is None:
            continue
        for x in d.json():
            out.append({'oid': it['oid'], 'mjd': x['mjd'], 'ra': x['ra'], 'dec': x['dec'], 'magpsf': x['magpsf'], 'fid': x['fid'],
                        'rb': x.get('rb'), 'drb': x.get('drb'), 'isdiffpos': x.get('isdiffpos')})
    return pd.DataFrame(out)


groups = [g for _, g in M.groupby('night')]
with ThreadPoolExecutor(4) as ex:
    res = list(ex.map(night_dets, groups))
M['det'] = False; M['magpsf'] = np.nan; M['sep'] = np.nan; failed = 0
for g, D in zip(groups, res):
    if D is None:
        failed += 1; M.loc[g.index, 'det'] = np.nan; continue
    if not len(D):
        continue
    for i, row in g.iterrows():
        m = D[(D.mjd - row.mjd).abs() < 3e-4]
        if not len(m):
            continue
        sep = 3600 * np.hypot((m.ra - row.ra_obj) * np.cos(np.radians(row.dec_obj)), m.dec - row.dec_obj)
        j = sep.idxmin()
        if sep[j] < 3:
            M.loc[i, ['det', 'magpsf', 'sep']] = [True, m.magpsf[j], sep[j]]
print(f'nights {len(groups)}, failed {failed}; images with an alert at the predicted position: {int(M.det.fillna(0).sum())} of {len(M)}', flush=True)
M.drop(columns=[c for c in M if c.startswith(('ra1', 'dec1', 'ra2', 'dec2', 'ra3', 'dec3', 'ra4', 'dec4'))]).to_csv(OUT, index=False)
