"""Give every shelved 4-detection DECam bulge track (nsc_noise.txt) a difference-stack verdict, sharing the
stack_verdicts.tsv cache with triage_nsc.py. Prints one line per detection set.
usage: stack_queue.py"""
import os, sys, subprocess
import pandas as pd
os.chdir(os.path.dirname(os.path.abspath(__file__)))
VF = 'stack_verdicts.tsv'
done = dict(l.split('\t', 1) for l in open(VF).read().splitlines() if '\t' in l) if os.path.exists(VF) else {}
cache = {}
for line in open('nsc_noise.txt').read().splitlines():
    tf, k = line.split()[:2]; k = int(k)
    if tf not in cache:
        cache[tf] = pd.read_csv(tf)
    ik = ';'.join(sorted(cache[tf].ids[k].split(';')))
    if ik in done:
        continue
    try:
        v = subprocess.run([sys.executable, '-I', 'stack_vet_nsc.py', tf, str(k)], capture_output=True, text=True,
                           timeout=12000).stdout.strip().splitlines()
        done[ik] = v[-1] if v else 'UNTESTED no output'
    except subprocess.TimeoutExpired:
        done[ik] = 'UNTESTED timed out'
    open(VF, 'a').write(f'{ik}\t{done[ik]}\n')
    print(f'{tf} {k} ctr {cache[tf].center[k]}: {done[ik]}', flush=True)
print('QUEUE DONE', flush=True)
