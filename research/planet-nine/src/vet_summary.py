"""Run all vetting passes on the surviving real tracks and merge verdicts into one table."""
import sys, os, subprocess
import pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(H, '../data'); PY = sys.executable
F = sys.argv[1]; out = sys.argv[2]
T = pd.read_csv(F)
if not len(T):
    pd.DataFrame(columns=['pix', 'ra', 'dec', 'nights', 'rms', 'r', 'mag']).to_csv(out, index=False); print('no tracks to vet'); sys.exit()
for s in ('vet_phot.py', 'vet_cat.py', 'vet_orbit.py'):
    subprocess.run([PY, '-I', os.path.join(H, s), F], check=True, stdout=subprocess.DEVNULL)
P = pd.read_csv(f'{D}/vet_phot.csv'); C = pd.read_csv(f'{D}/vet_cat.csv'); O = pd.read_csv(f'{D}/vet_orbit.csv')
S = T[['pix', 'ra', 'dec', 'nights', 'seasons', 'rms', 'r', 'mag']].reset_index(drop=True).round(4)
S['photometry'] = P.verdict + ': ' + P.why.fillna('')
S['same_night'] = C.verdict + ' (' + C.single_exposure_only.astype(str) + '/' + C.n_det.astype(str) + ' single-exposure)'
S['orbit'] = O.verdict + ' (bound fit RMS ' + O.rms_bound.astype(str) + '", a=' + O.a_bound.astype(str) + ' au, e=' + O.e_bound.astype(str) + ', i=' + O.i_bound.astype(str) + ')'
S['final'] = ['REJECTED' if 'REJECT' in a + b + c else 'CANDIDATE' for a, b, c in zip(S.photometry, S.same_night, S.orbit)]
S.to_csv(out, index=False); print(S[['pix', 'ra', 'dec', 'nights', 'final']].to_string(index=False))
