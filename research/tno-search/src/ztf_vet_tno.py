"""Alert-level vetting of ZTF tracks: fetch each alert object's detections from ALeRCE and check
(1) the deep real/bogus score drb of every detection, (2) the motion between detections within one night
(a body at 30-100 au moves 1-5"/h), (3) whether ZTF tagged the alert with a known solar-system object.
usage: ztf_vet_tno.py tracks.csv out.csv"""
import sys, os, json, time
import numpy as np, pandas as pd, requests
S = '/tmp/claude-0/s/059102681848/scratchpad'
CACHE = f'{S}/dl_alerce/trk'
os.makedirs(CACHE, exist_ok=True)


def dets(oid):
    fn = f'{CACHE}/{oid}.json'
    if not os.path.exists(fn):
        for k in range(5):
            try:
                r = requests.get(f'https://api.alerce.online/ztf/v1/objects/{oid}/detections', timeout=120)
                if r.status_code == 200:
                    open(fn, 'w').write(r.text); break
            except Exception:
                pass
            time.sleep(5 * (k + 1))
    try:
        return json.load(open(fn))
    except Exception:
        return []


T = pd.read_csv(sys.argv[1])
rows = []
for t in T.itertuples():
    L = []
    for oid in t.ids.split(';'):
        for d in dets(oid):
            L.append(dict(oid=oid, mjd=d.get('mjd'), fid=d.get('fid'), mag=d.get('magpsf'), rb=d.get('rb'), drb=d.get('drb'),
                          ra=d.get('ra'), dec=d.get('dec'), ss=d.get('ssnamenr'), pos=d.get('isdiffpos')))
    D = pd.DataFrame(L)
    if not len(D):
        rows.append(dict(track=t.Index, verdict='no alert data')); continue
    drb = pd.to_numeric(D.drb, errors='coerce')
    fast = []
    for oid, g in D.groupby('oid'):
        if len(g) > 1:
            g = g.sort_values('mjd')
            dt = (g.mjd.max() - g.mjd.min()) * 24
            dd = np.hypot((g.ra.iloc[-1] - g.ra.iloc[0]) * np.cos(np.radians(g.dec.iloc[0])), g.dec.iloc[-1] - g.dec.iloc[0]) * 3600
            if dt > 0:
                fast.append(dd / dt)
    rate = max(fast) if fast else np.nan
    known = sorted({str(s) for s in D.ss if s not in (None, 'null', '') and str(s) != 'nan'})
    bad = int((drb < 0.5).sum())
    verdict = 'PASS'
    mm = pd.to_numeric(D.mag, errors='coerce'); fid = pd.to_numeric(D.fid, errors='coerce')
    vmag = mm - fid.map({1: 0.62, 2: -0.19, 3: -0.55}).fillna(0)    # rough V for a reddish distant body
    spread = float(vmag.max() - vmag.min()) if vmag.notna().sum() > 1 else 0.0
    if spread > 1.5:
        verdict = f'REJECT: brightness spread {spread:.1f} mag'
    if bad:
        verdict = f'REJECT: {bad} of {len(D)} detections have drb < 0.5'
    if rate == rate and rate > 8:
        verdict = f'REJECT: moves {rate:.0f}"/h within a night'
    if known:
        verdict = 'KNOWN: ' + ','.join(known)
    rows.append(dict(track=t.Index, center=t.center, ra=t.ra, dec=t.dec, mjd0=t.mjd0, nights=t.nights, r=t.r, a=t.a, e=t.e,
                     inc=t.inc, rms=t.rms, ndet_alert=len(D), drb_min=drb.min(), drb_med=drb.median(),
                     intranight_rate=rate, vspread=spread, mag_med=pd.to_numeric(D.mag, errors='coerce').median(),
                     v_med=float(vmag.median()), verdict=verdict))
    print(rows[-1], flush=True)
pd.DataFrame(rows).to_csv(sys.argv[2], index=False)
