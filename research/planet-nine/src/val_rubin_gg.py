"""End-to-end check of the Rubin-alert search on a real distant body: add Gonggong's 2026 Rubin detections (one per
night, as a one-night diaObject would look) to the real one-night detections of the two pixels it crossed, run
search_pixel.py with the distance grid reaching down to 50 au, and report whether a track made of Gonggong's
detections comes out and passes the final orbit cuts.
usage: val_rubin_gg.py sso_gonggong.csv rubin_prep_dir valdir"""
import sys, os, subprocess
import numpy as np, pandas as pd
SSO, PREP, VAL = sys.argv[1:4]; os.makedirs(VAL, exist_ok=True)
P = os.path.dirname(os.path.abspath(__file__))
g = pd.read_csv(SSO); g.columns = [c.split(':')[-1] for c in g.columns]
g['mjd'] = g.midpointMjdTai - 37 / 86400; g['night'] = np.floor(g.mjd - 0.5).astype(int)
g = g.sort_values('mjd').groupby('night').first().reset_index()
o = pd.concat([pd.read_csv(f'{PREP}/pix07352.csv.gz'), pd.read_csv(f'{PREP}/pix07224.csv.gz')], ignore_index=True)
add = pd.DataFrame({'id': [f'gg_{n}' for n in g.night], 'ra': g.ra, 'dec': g.dec, 'mjd': g.mjd, 'deltamjd': 0.0, 'ndet': 2})
mag = 31.4 - 2.5 * np.log10(g.psfFlux.values)
for b in 'grizy': add[b + 'mag'] = np.where(g.band.values == b, mag, 99.99)
add['umag'] = 99.99
for c in o.columns:
    if c not in add: add[c] = np.nan if c not in ('flags', 'near_static') else (0 if c == 'flags' else False)
o = pd.concat([o, add[o.columns]], ignore_index=True)
o.to_csv(f'{VAL}/pix07352.csv.gz', index=False); open(f'{VAL}/pix07352_static.txt', 'w').write('0.0\n')
print(f'{len(o)} one-night detections, {len(add)} of them Gonggong on {add.mjd.round().nunique()} nights', flush=True)
env = dict(os.environ, P9_DMIN='50')
out = subprocess.run([sys.executable, '-I', f'{P}/search_pixel.py', f'{VAL}/pix07352.csv.gz', f'{PREP}/../rubin_gg_exposures.csv', '0'],
                     env=env, capture_output=True, text=True)
print(out.stdout.strip()[-400:], out.stderr.strip()[-400:])
T = pd.read_csv(f'{VAL}/pix07352_tracks.csv')
T['n_gg'] = T.ids.fillna('').str.count('gg_')
best = T.sort_values(['n_gg', 'nights'], ascending=False).head(5)
print(best[['n', 'nights', 'seasons', 'rms', 'r', 'n_gg']].to_string(index=False))
hit = T[(T.n_gg >= 5) & (T.n_gg == T.n)]
print('Gonggong recovered as a pure track:' if len(hit) else 'Gonggong NOT recovered as a pure track',
      hit[['n', 'nights', 'rms', 'r']].to_string(index=False) if len(hit) else '')
