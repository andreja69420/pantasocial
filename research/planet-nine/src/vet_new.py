"""Vet every real track in final_real_tracks.csv that is not yet in data/vet_master.csv:
photometry, same-night consistency, bound orbit (vet_summary.py) and known bodies (vet_skybot.py).
usage: vet_new.py"""
import sys, os, subprocess
import pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(H, '../data'); PY = sys.executable
T = pd.read_csv(f'{D}/final_real_tracks.csv')
M = pd.read_csv(f'{D}/vet_master.csv') if os.path.exists(f'{D}/vet_master.csv') else pd.DataFrame(columns=['pix', 'ids'])
done = set(zip(M.pix, M.ids))
N = T[[(p, i) not in done for p, i in zip(T.pix, T.ids)]].reset_index(drop=True)
if not len(N):
    print('nothing new to vet'); sys.exit()
tmp = f'{D}/vet_new_tracks.csv'; N.to_csv(tmp, index=False)
subprocess.run([PY, '-I', os.path.join(H, 'vet_summary.py'), tmp, f'{D}/vet_new_summary.csv'], check=True, stdout=subprocess.DEVNULL)
subprocess.run([PY, '-I', os.path.join(H, 'vet_skybot.py'), tmp], check=True, stdout=subprocess.DEVNULL)
subprocess.run([PY, '-I', os.path.join(H, 'vet_deep.py'), tmp], check=True, stdout=subprocess.DEVNULL)
S = pd.read_csv(f'{D}/vet_new_summary.csv'); K = pd.read_csv(f'{D}/vet_skybot.csv')
S['ids'] = N.ids
kb, nm = [], []
for k in range(len(N)):
    h = K[(K.row == k) & ~K.known_body.isin(['none', 'query failed'])]
    nm.append(len(h)); kb.append(f'{len(h)}/{(K.row == k).sum()} detections match known bodies' + (': ' + '; '.join(h.known_body) if len(h) else ''))
S['known_bodies'] = kb
G = pd.read_csv(f'{D}/vet_deep.csv'); S['p9_orbit'] = G.p9_orbit.values; S['missing_nights'] = G.moving_object.values
# an asteroid-matched detection is not Planet Nine: the track must still span >= 5 nights without it
S['final'] = ['REJECTED' if f == 'REJECTED' or n - m < 5 or 'REJECT' in g + h else 'CANDIDATE' for f, n, m, g, h in zip(S.final, S.nights, nm, S.p9_orbit, S.missing_nights)]
M = pd.concat([M, S], ignore_index=True) if len(M) else S
M.to_csv(f'{D}/vet_master.csv', index=False)
print(S[['pix', 'ra', 'dec', 'nights', 'final']].to_string(index=False))
