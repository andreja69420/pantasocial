"""Triage ZTF tracks that passed alert vetting: JPL known-object check, then the missing-nights test.
Prints one line per track worth a look (unknown and not ruled out) and the first track of each known object;
the rest go to auto_rejected.txt / known_tracks.txt. State in triage_seen.txt, so each track is handled once.
usage: triage_ztf.py tracks.csv"""
import sys, os, subprocess, ast
import pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); os.chdir(H)
PY = '../venv/bin/python'
P_REJECT = 1e-4      # Quaoar gives p = 0.08 with the alert-producing-image rule; the rejected 257.47/-19.44 object 5e-8
tf = sys.argv[1]; vf = tf[:-4] + '_vet.csv'
if not os.path.exists(vf):
    sys.exit()
V = pd.read_csv(vf); T = pd.read_csv(tf)
seen = set(open('triage_seen.txt').read().split('\n')) if os.path.exists('triage_seen.txt') else set()
known_names = set(l.split()[0] for l in open('known_tracks.txt')) if os.path.exists('known_tracks.txt') else set()
known_ids = dict(l.split() for l in open('known_ids.txt') if l.strip()) if os.path.exists('known_ids.txt') else {}
env = dict(os.environ)
if 'ztf_ac' in tf:
    env['TNO_ZTF_DIR'] = '../data/ztf_ac'
for r in V.itertuples():
    if not str(r.verdict).startswith('PASS'):
        continue
    key = f'{tf} {r.track} {",".join(sorted(T.ids[r.track].split(";")))}'
    if key in seen:
        continue
    desc = (f'{tf} {r.track} ctr {r.center} RA {r.ra:.3f} Dec {r.dec:.3f} mjd0 {r.mjd0:.1f} nights {r.nights} r {r.r:.1f} '
            f'a {r.a:.1f} e {r.e:.2f} i {r.inc:.1f} drbmin {r.drb_min:.2f} V {r.v_med:.1f}')
    ids = T.ids[r.track].split(';')
    prev = [known_ids[i] for i in ids if i in known_ids]
    if len(prev) >= 0.5 * len(ids):       # mostly alerts already matched to a known object: no need to ask JPL again
        jk = f'KNOWN {max(set(prev), key=prev.count)} (shares alerts with an earlier JPL match)'
    else:
        jk = subprocess.run([PY, '-I', 'jpl_known.py', tf, str(r.track)], capture_output=True, text=True, env=env).stdout.strip().split('\n')[-1]
    if jk.startswith('KNOWN-PARTS'):
        open('auto_rejected.txt', 'a').write(f'{desc} :: {jk}\n')
    elif jk.startswith('KNOWN'):
        name = jk.split()[1]
        open('known_tracks.txt', 'a').write(f'{name} {desc}\n')
        with open('known_ids.txt', 'a') as fh:
            for i in ids:
                if i not in known_ids:
                    fh.write(f'{i} {name}\n'); known_ids[i] = name
        if name not in known_names:
            print(f'KNOWN OBJECT RECOVERED: {name} :: {desc}', flush=True); known_names.add(name)
    else:
        one = f'_tri_{os.getpid()}.csv'
        T.iloc[[r.track]].to_csv(one, index=False)
        e2 = dict(env, VET_PAD='0.5', VEST=f'{r.v_med:.2f}')
        out = subprocess.run([PY, '-I', 'vet_tracks.py', one, 'ztf', one + '.vet'], capture_output=True, text=True, env=e2).stdout
        for f in (one, one + '.vet'):
            if os.path.exists(f):
                os.remove(f)
        try:
            d = ast.literal_eval(out.strip().split('\n')[-1].replace('np.float64(', '('))
            on, nh, pv, pn = d['other_nights'], d['other_hits'], float(d['pval']), d['p_night']
            test = f'in-arc nights with alerts {on}, hits {nh}, expected {on * pn:.1f}, p={pv:.2g}'
        except Exception:
            on, pv, test = 0, 1.0, 'missing-nights test failed to run'
        if on >= 3 and pv < P_REJECT:
            open('auto_rejected.txt', 'a').write(f'{desc} :: {jk} :: {test}\n')
        else:
            print(f'CANDIDATE: {desc} :: {jk} :: {test}', flush=True)
    open('triage_seen.txt', 'a').write(key + '\n'); seen.add(key)
