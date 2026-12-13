"""Match each detection of the surviving tracks to known solar-system bodies with IMCCE SkyBoT
(observatory W84 = CTIO/DECam; 30" cone). Checked on Eris: recovered 0.07" from the predicted position.
usage: vet_skybot.py final_real_tracks.csv"""
import sys, os, time
import numpy as np, pandas as pd, requests
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../data')
T = pd.read_csv(sys.argv[1]); rows = []
CF = f'{D}/skybot_cache.csv'
cache = dict(pd.read_csv(CF).astype(str).values) if os.path.exists(CF) else {}
for k, t in T.iterrows():
    o = pd.read_csv(f'{D}/pix/pix{t.pix:05d}.csv.gz'); det = o[o.id.astype(str).isin(t.ids.split(';'))].sort_values('mjd')
    for _, d in det.iterrows():
        if str(d.id) in cache:
            rows.append(dict(row=k, pix=t.pix, id=d.id, mjd=round(d.mjd, 4), mag=round(min(v for v in d[['gmag', 'rmag', 'imag', 'zmag', 'ymag']] if v < 50), 2), known_body=cache[str(d.id)]))
            continue
        p = {'-ep': f'{d.mjd + 2400000.5:.6f}', '-ra': f'{d.ra:.6f}', '-dec': f'{d.dec:.6f}', '-rd': '0.0083',
             '-mime': 'text', '-output': 'object', '-loc': 'W84', '-filter': '120'}
        txt = None
        for a in range(4):
            try:
                r = requests.get('https://ssp.imcce.fr/webservices/skybot/api/conesearch.php', params=p, timeout=120)
                if r.ok: txt = r.text; break
            except Exception:
                pass
            time.sleep(5 * (a + 1))
        best = 'query failed' if txt is None else 'none'
        if txt:
            lines = [l for l in txt.splitlines() if l and not l.startswith('#')]
            hits = []
            for l in lines:
                f = [x.strip() for x in l.split('|')]
                try: hits.append((float(f[7]), f'{f[0]} {f[1]} ({f[4]}, V {f[5]}) at {float(f[7]):.1f}"'))
                except Exception: pass
            if hits: best = min(hits)[1]
        rows.append(dict(row=k, pix=t.pix, id=d.id, mjd=round(d.mjd, 4), mag=round(min(v for v in d[['gmag', 'rmag', 'imag', 'zmag', 'ymag']] if v < 50), 2), known_body=best))
        if best != 'query failed':
            cache[str(d.id)] = best; pd.DataFrame(list(cache.items()), columns=['id', 'known_body']).to_csv(CF, index=False)
        time.sleep(0.5)
r = pd.DataFrame(rows); print(r.to_string(index=False)); r.to_csv(f'{D}/vet_skybot.csv', index=False)
