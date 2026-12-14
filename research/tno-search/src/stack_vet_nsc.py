"""Pixel-level verdict on one DECam track with stack_diff.py: test the track's detection nights with the most
same-band exposures, leaving its own exposures out. On a night where an injected source of the track's own
brightness stands at 8 sigma or more, a real object cannot hide below 2 sigma (it would have to be over a
magnitude fainter than its own detections), so that night rejects the track; 5 sigma or more on the real
stack is a pixel-level confirmation.
Nights are tested one at a time and the test stops at the first decisive one.
usage: stack_vet_nsc.py tracks.csv row  -> prints 'REJECTED ...', 'SEEN ...' or 'UNTESTED ...'"""
import sys, os, subprocess
import numpy as np, pandas as pd, healpy as hp
HERE = os.path.dirname(os.path.abspath(__file__))
S = '/tmp/claude-0/s/059102681848/scratchpad'
T = pd.read_csv(sys.argv[1]); k = int(sys.argv[2]); t = T.iloc[k]
ids = t.ids.split(';')
pixs = [t.center] + [int(p) for p in hp.get_all_neighbours(32, int(t.center)) if p >= 0]
L = []
for p in pixs:
    f = f'{S}/data/pix/pix{p:05d}.csv.gz'
    if os.path.exists(f):
        d = pd.read_csv(f); d['id'] = d.id.astype(str); L.append(d[d.id.isin(ids)])
D = pd.concat(L).drop_duplicates('id').sort_values('mjd')
if len(D) < len(ids):
    print(f'UNTESTED only {len(D)} of {len(ids)} detections found'); sys.exit()
os.makedirs(f'{HERE}/stackvet', exist_ok=True)
tag = f'{HERE}/stackvet/{t.center}_{k}'
D.to_csv(f'{tag}_dets.csv', index=False)
EX = pd.read_csv(f'{S}/data/exposures_depth_all.csv')
D['night'] = np.floor(D.mjd - 0.75).astype(int)
EX['night'] = np.floor(EX.mjd - 0.75).astype(int)
cnt = []
for n in D.night.unique():
    e = EX[(EX.night == n) & (np.hypot(((EX.ra - t.ra + 180) % 360 - 180) * np.cos(np.radians(t.dec)), EX.dec - t.dec) < 1.5)]
    cnt.append((e['filter'].value_counts().max() if len(e) else 0, n))
nights = [n for c, n in sorted(cnt, reverse=True)[:2] if c >= 8]
if not nights:
    print('UNTESTED no detection night with 8+ exposures in one band'); sys.exit()
notes, seen, rej = [], False, False
for n in nights:
    tg = f'{tag}_{n}'
    if not os.path.exists(f'{tg}_diff.csv'):
        subprocess.run([sys.executable, '-I', f'{HERE}/stack_diff.py', f'{tag}_dets.csv', str(t.d0), str(n), tg],
                       stdout=open(f'{tg}_diff.log', 'w'), stderr=subprocess.STDOUT, timeout=5400)
    if not os.path.exists(f'{tg}_diff.csv') or os.path.getsize(f'{tg}_diff.csv') < 5:
        notes.append(f'{n}: no result'); continue
    R = pd.read_csv(f'{tg}_diff.csv')
    real = R[R.kind == 'diff stack'].set_index(['night', 'band'])
    inj = R[R.kind.str.startswith('diff stack + injected')].set_index(['night', 'band'])
    for i in real.index:
        if i in inj.index:
            notes.append(f'{i[0]}{i[1]}: z {real.z[i]:+.1f} (inj {inj.z[i]:+.1f}, N {real.n[i]})')
            seen |= real.z[i] >= 5
            rej |= inj.z[i] >= 8 and real.z[i] < 2
    if seen or rej:
        break
note = '; '.join(notes)
if seen:
    print(f'SEEN in a difference stack: {note}')
elif rej:
    print(f'REJECTED {note}')
else:
    print(f'UNTESTED stacks not deep enough: {note}')
