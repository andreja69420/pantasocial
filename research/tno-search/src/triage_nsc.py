"""Triage DECam (NSC) tracks. In the dense bulge, 4-detection tracks appear at the chance rate (a control with one
night's timestamps moved 2 days gave 29 such tracks against 23 real, with the same rms and inclinations,
control_window.py), so there only tracks with 5+ detections or 5+ nights are reported; the rest go to nsc_noise.txt.
Tracks from the lighter ecliptic fields are all reported until a control there says otherwise.
Every reported track also gets a pixel-level verdict from a difference-image stack (stack_vet_nsc.py), cached by
its detection set in stack_verdicts.tsv.
usage: triage_nsc.py tracks.csv"""
import sys, os, subprocess
import pandas as pd
os.chdir(os.path.dirname(os.path.abspath(__file__)))
tf = sys.argv[1]
if not os.path.exists(tf):
    sys.exit()
T = pd.read_csv(tf)
seen = set(open('nsc_triage_seen.txt').read().split('\n')) if os.path.exists('nsc_triage_seen.txt') else set()
dense = 'bulge' in tf
VF = 'stack_verdicts.tsv'
verd = dict(l.split('\t', 1) for l in open(VF).read().splitlines() if '\t' in l) if os.path.exists(VF) else {}
for k, r in T.iterrows():
    key = f'{tf} {k} {r.ids[:60]}'
    if key in seen:
        continue
    desc = (f'{tf} {k} ctr {r.center} RA {r.ra:.3f} Dec {r.dec:.3f} mjd0 {r.mjd0:.1f} n {r.n} nights {r.nights} '
            f'r {r.r:.1f} a {r.a:.1f} e {r.e:.2f} i {r.inc:.1f} rms {r.rms:.2f}')
    if dense and r.n < 5 and r.nights < 5:
        open('nsc_noise.txt', 'a').write(desc + '\n')
    else:
        ik = ';'.join(sorted(r.ids.split(';')))
        if ik not in verd:
            try:
                v = subprocess.run([sys.executable, '-I', 'stack_vet_nsc.py', tf, str(k)], capture_output=True, text=True,
                                   timeout=6000).stdout.strip().splitlines()
                verd[ik] = v[-1] if v else 'UNTESTED no output'
            except subprocess.TimeoutExpired:
                verd[ik] = 'UNTESTED timed out'
            open(VF, 'a').write(f'{ik}\t{verd[ik]}\n')
        print(f'DECAM TRACK TO VET: {desc} | stack: {verd[ik]}', flush=True)
    open('nsc_triage_seen.txt', 'a').write(key + '\n'); seen.add(key)
