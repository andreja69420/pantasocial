"""Triage DECam (NSC) tracks. In the dense bulge, 4-detection tracks appear at the chance rate (a control with one
night's timestamps moved 2 days gave 29 such tracks against 23 real, with the same rms and inclinations,
control_window.py), so there only tracks with 5+ detections or 5+ nights are reported; the rest go to nsc_noise.txt.
Tracks from the lighter ecliptic fields are all reported until a control there says otherwise.
A track whose orbit fit leaves residuals above 0.2" is rejected: the nine DECam tracks matched to known bodies fit to
0.015-0.10" (median 0.044"), while about half of all tracks sit at 0.24-0.34", the mark of unrelated detections.
A track whose detections, put on the r scale with typical TNO colours, span more than 1.5 mag is rejected: a
real body varies by a few tenths, and the linker only compares brightness pair by pair, so chains of unrelated
sources can get through (written to auto_rejected.txt). Every other reported track gets a pixel-level verdict from
a difference-image stack (stack_vet_nsc.py), cached by its detection set in stack_verdicts.tsv. Outside the
bulge, where most nights have too few exposures to stack, a track also gets the missing-nights test
(vet_tracks.py), which also counts the deep exposures of the track's own nights that should have repeated a
single-measurement detection; it is rejected below p = 1e-4 (both parts together), the same rule as for ZTF. Those tracks are first checked against
known TNOs and Centaurs (JPL Small-Body Identification) and reported as recoveries if they match.
usage: triage_nsc.py tracks.csv"""
import sys, os, subprocess
import numpy as np, pandas as pd, healpy as hp
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
tf = sys.argv[1]
if not os.path.exists(tf):
    sys.exit()
T = pd.read_csv(tf)
seen = set(open('nsc_triage_seen.txt').read().split('\n')) if os.path.exists('nsc_triage_seen.txt') else set()
dense = 'bulge' in tf
VF = 'stack_verdicts.tsv'
verd = dict(l.split('\t', 1) for l in open(VF).read().splitlines() if '\t' in l) if os.path.exists(VF) else {}
S = '/tmp/claude-0/s/059102681848/scratchpad'
TO_R = dict(gmag=-0.7, rmag=0.0, imag=0.3, zmag=0.4, ymag=0.45)     # typical TNO colours: r = g - 0.7, etc.
_pix = {}


def r_spread(r):
    ids = set(r.ids.split(';')); L = []
    for p in [int(r.center)] + [int(q) for q in hp.get_all_neighbours(32, int(r.center)) if q >= 0]:
        if p not in _pix:
            f = f'{S}/data/pix/pix{p:05d}.csv.gz'
            _pix[p] = pd.read_csv(f, usecols=['id', 'ra', 'dec', 'mjd'] + list(TO_R)).astype({'id': str}) if os.path.exists(f) else None
        if _pix[p] is not None:
            L.append(_pix[p][_pix[p].id.isin(ids)])
    if not L:
        return np.nan, '', None
    D = pd.concat(L).drop_duplicates('id').sort_values('mjd')
    req = []
    for _, d in D.iterrows():
        v = [d[c] + TO_R[c] for c in TO_R if d[c] < 50]
        if v:
            req.append(v[0])
    return (max(req) - min(req) if len(req) >= 2 else np.nan), ' '.join(f'{x:.1f}' for x in req), D.iloc[0]


def jpl_tno(d):
    # restricted to TNOs and Centaurs: the general query times out for old epochs, and the fit says the body is distant
    import requests
    from known_check import sexa
    p = {'sb-kind': 'a', 'mpc-code': 'W84', 'obs-time': f'{d.mjd + 2400000.5:.6f}', 'fov-ra-center': sexa(d.ra, True),
         'fov-dec-center': sexa(d.dec, False), 'fov-ra-hwidth': 0.05, 'fov-dec-hwidth': 0.05, 'sb-class': 'TNO,CEN',
         'two-pass': 'true', 'suppress-first-pass': 'true'}
    for _ in range(3):
        try:
            j = requests.get('https://ssd-api.jpl.nasa.gov/sb_ident.api', params=p, timeout=400).json()
            rows = j.get('data_second_pass') or []
            near = [(float(x[5]), x[0], x[6]) for x in rows if float(x[5]) < 15]
            return f'{min(near)[1]} ({min(near)[0]:.1f}", V {min(near)[2]})' if near else ''
        except Exception:
            pass
    return None

def missing_nights(k, r):
    tmp = f'vt_tmp_{os.getpid()}'
    T.iloc[[k]].to_csv(tmp + '.csv', index=False)
    pix = [q for q in [int(r.center)] + [int(q) for q in hp.get_all_neighbours(32, int(r.center)) if q >= 0]
           if os.path.exists(f'{S}/data/pix/pix{q:05d}.csv.gz')]
    open(tmp + '_pix.txt', 'w').write(','.join(map(str, pix)))
    try:
        subprocess.run([sys.executable, '-I', 'vet_tracks.py', tmp + '.csv', 'nsc', tmp + '_out.csv', tmp + '_pix.txt'],
                       capture_output=True, text=True, timeout=3000)
        o = pd.read_csv(tmp + '_out.csv').iloc[0]
        return float(o.pval_all), int(o.other_nights), int(o.other_hits), int(o.same_exp), int(o.same_hits)
    except Exception:
        return np.nan, 0, 0, 0, 0
    finally:
        for f in (tmp + '.csv', tmp + '_pix.txt', tmp + '_out.csv'):
            if os.path.exists(f):
                os.remove(f)


for k, r in T.iterrows():
    key = f'{tf} {k} {r.ids[:60]}'
    if key in seen:
        continue
    desc = (f'{tf} {k} ctr {r.center} RA {r.ra:.3f} Dec {r.dec:.3f} mjd0 {r.mjd0:.1f} n {r.n} nights {r.nights} '
            f'r {r.r:.1f} a {r.a:.1f} e {r.e:.2f} i {r.inc:.1f} rms {r.rms:.2f}')
    if dense and r.n < 5 and r.nights < 5:
        open('nsc_noise.txt', 'a').write(desc + '\n')
    elif r.rms > 0.2:
        open('auto_rejected.txt', 'a').write(f'{desc} :: fit residuals {r.rms:.2f}" (known bodies recovered: 0.015-0.10")\n')
    elif (sp := r_spread(r))[0] > 1.5:
        open('auto_rejected.txt', 'a').write(f'{desc} :: brightness spread {sp[0]:.1f} mag on the r scale ({sp[1]})\n')
    elif not dense and sp[2] is not None and (kn := jpl_tno(sp[2])):
        name = kn.split(' (')[0] if kn.startswith('(') else kn.split(' ')[0]
        known = set(open('nsc_known_seen.txt').read().split('\n')) if os.path.exists('nsc_known_seen.txt') else set()
        if name not in known:
            print(f'KNOWN OBJECT RECOVERED: {kn} :: {desc}', flush=True)
            open('nsc_known_seen.txt', 'a').write(name + '\n')
    elif not dense and (mn := missing_nights(k, r))[0] < 1e-4:
        open('auto_rejected.txt', 'a').write(f'{desc} :: missing nights: seen on {mn[2]} of {mn[1]} other covered nights and '
                                             f'{mn[4]} of {mn[3]} same-night exposures, p = {mn[0]:.1e}\n')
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
        mtxt = (f' | missing nights: seen on {mn[2]} of {mn[1]} other covered nights and {mn[4]} of {mn[3]} same-night '
                f'exposures, p = {mn[0]:.2g}') if not dense else ''
        print(f'DECAM TRACK TO VET: {desc} | stack: {verd[ik]}{mtxt}', flush=True)
    open('nsc_triage_seen.txt', 'a').write(key + '\n'); seen.add(key)
