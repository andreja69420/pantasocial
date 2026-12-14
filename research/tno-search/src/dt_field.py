"""Shift-and-stack search of the whole 2019 bulge field, one DECam CCD at a time: search night A with synthetic
objects, search night B carrying the same synthetic objects, test every night-A candidate on night B, then free
the disk (raw CCD frames ~14 GB and flux maps ~6 GB per CCD) before the next CCD. A CCD with a night-A candidate
that reappears on night B at S/N >= 6 also gets night C searched and the candidate tested there with the motion
fixed by nights A and B (dt_confirm3.py). Night B, and then the next CCD's night A, download in the background
(one stream at a time) while the current night is processed. One summary line per CCD goes to dt/field.log.
usage: [DT_NIGHTS=A,B,C] dt_field.py [ccd,ccd,...]   (default nights 58663,58664,58665)"""
import os, sys, glob, json, time, shutil, subprocess, threading
import pandas as pd

S = '/tmp/claude-0/s/059102681848/scratchpad'
T, PY = f'{S}/tno', f'{S}/venv/bin/python'
DL = os.environ.get('DT_DL', f'{S}/data/dl_dt')   # one download folder per field: cleanup deletes by CCD number
A, B, C = [int(x) for x in os.environ.get('DT_NIGHTS', '58663,58664,58665').split(',')]
NINJ, SMIN_B = 40, 6.0
CCDS = [int(c) for c in sys.argv[1].split(',')] if len(sys.argv) > 1 else [c for c in range(1, 63) if c not in (2, 61)]
LOG = f'{T}/dt/field.log' if A == 58663 else f'{T}/dt/field_{A}.log'


def log(s):
    open(LOG, 'a').write(time.strftime('%m-%d %H:%M ') + s + '\n')


def mem_used_mb():
    m = dict(l.split(':') for l in open('/proc/meminfo'))
    return (int(m['MemTotal'].split()[0]) - int(m['MemAvailable'].split()[0])) // 1024


def free_gb():
    return shutil.disk_usage(S).free / 1e9


def run(args, env, logf, limit_mb=13800, timeout=9000):
    # other searches share the 16 GB container; kill this step rather than let the kernel pick a victim
    for attempt in range(4):
        while mem_used_mb() > 9500:
            time.sleep(30)
        with open(logf, 'a') as fh:
            p = subprocess.Popen(['nice', '-n', '3', PY, '-I'] + args, cwd=T, stdout=fh, stderr=subprocess.STDOUT,
                                 env=dict(os.environ, **env))
            t0, why = time.time(), None
            while p.poll() is None:
                time.sleep(5)
                if mem_used_mb() > limit_mb:
                    why = 'memory'
                elif time.time() - t0 > timeout:
                    why = 'timeout'
                if why:
                    p.kill(); p.wait(); fh.write(f'KILLED ({why})\n'); break
        if why is None:
            return p.returncode
        log(f'  {" ".join(args[:3])} killed ({why}), retry {attempt + 1}')
    return -1


def prefetch(ccd, night):
    if free_gb() > 24:
        run(['dtrack.py', str(night), str(ccd), f'dt/f{night}_{ccd}'], {'DT_FETCH_ONLY': '1'}, f'{T}/dt/f{night}_{ccd}.log')


def prefetch_chain(ccd, nxt, b_ready):
    # one download stream at a time: two in parallel (12 requests) made the cutout service about 6 times slower
    prefetch(ccd, B); b_ready.set()
    if nxt is not None:
        prefetch(nxt, A)


def summary(ccd):
    pa, pb = f'{T}/dt/f{A}_{ccd}', f'{T}/dt/f{B}_{ccd}'
    out = {}
    for tag, p in (('A', pa), ('B', pb)):
        try:
            iv = pd.read_csv(f'{p}_inj_vet.csv'); c = pd.read_csv(f'{p}_cand.csv')
            out[tag] = f'inj {int(iv.good.sum())}/{len(iv)} false {int((c.good & ~c.injected).sum())}'
        except Exception as e:
            out[tag] = f'n/a ({type(e).__name__})'
    try:
        R = pd.read_csv(f'{pb}_confirm.csv')
        ri, rn = R[R.injected], R[~R.injected]
        out['conf'] = (f'night B: injected {int((ri.snr_B >= SMIN_B).sum())}/{len(ri)}, '
                       f'not injected {int((rn.snr_B >= SMIN_B).sum())}/{len(rn)} at S/N >= {SMIN_B:g}')
        out['n_real'] = int((rn.snr_B >= SMIN_B).sum())
    except Exception as e:
        out['conf'], out['n_real'] = f'n/a ({type(e).__name__})', 0
    return out


def night_c(ccd):
    pa, pb, pc = f'dt/f{A}_{ccd}', f'dt/f{B}_{ccd}', f'dt/f{C}_{ccd}'
    rc = run(['dtrack.py', str(C), str(ccd), pc, str(NINJ)], {'DT_INJ_FROM': pa}, f'{T}/{pc}.log')
    if rc != 0 or not os.path.exists(f'{T}/{pc}_sci.csv'):
        return f'night {C} failed (rc {rc})', 0
    drop_science(ccd, C)
    run(['dt_confirm3.py', pa, pb, pc, str(SMIN_B)], {}, f'{T}/dt/f_confirm3_{A}_{ccd}.log')
    try:
        O = pd.read_csv(f'{T}/{pc}_confirm3.csv')
        oi, on = O[O.injected], O[~O.injected]
        return (f'night C: injected {int(oi.confirmed3.sum())}/{len(oi)}, not injected {int(on.confirmed3.sum())}/{len(on)}',
                int(on.confirmed3.sum()))
    except Exception as e:
        return f'night C n/a ({type(e).__name__})', 0


def cleanup(ccd, keep_maps):
    for f in glob.glob(f'{DL}/*_{ccd}.fits'):
        os.remove(f)
    if not keep_maps:
        for n in (A, B, C):
            for f in glob.glob(f'{T}/dt/f{n}_{ccd}_*.npy'):
                os.remove(f)


def drop_science(ccd, night):
    try:
        for e in pd.read_csv(f'{T}/dt/f{night}_{ccd}_sci.csv').exposure:
            f = f'{DL}/{e}_{ccd}.fits'
            if os.path.exists(f):
                os.remove(f)
    except FileNotFoundError:
        pass


done = set()
if os.path.exists(LOG):
    done = {int(l.split()[3]) for l in open(LOG) if ' CCD ' in l and ' done:' in l}
todo = [c for c in CCDS if c not in done]
log(f'start: {len(todo)} CCDs to search ({len(done)} done before); deepest {float(os.environ.get("DT_KEEP", 1)):.0%} of exposures used')
pf = None
for i, ccd in enumerate(todo):
    t0 = time.time()
    if pf:
        pf.join()
    # night B, then the next CCD's night A, download while this CCD is processed
    b_ready = threading.Event()
    pf = threading.Thread(target=prefetch_chain, args=(ccd, todo[i + 1] if i + 1 < len(todo) else None, b_ready))
    pf.start()
    pa, pb = f'dt/f{A}_{ccd}', f'dt/f{B}_{ccd}'
    rc = run(['dtrack.py', str(A), str(ccd), pa, str(NINJ)], {}, f'{T}/{pa}.log')
    if rc != 0 or not os.path.exists(f'{T}/{pa}_cand.csv'):
        pf.join(); log(f'CCD {ccd} failed on night {A} (rc {rc})'); cleanup(ccd, False); continue
    drop_science(ccd, A)
    b_ready.wait()
    rc = run(['dtrack.py', str(B), str(ccd), pb, str(NINJ)], {'DT_INJ_FROM': pa}, f'{T}/{pb}.log')
    if rc != 0 or not os.path.exists(f'{T}/{pb}_cand.csv'):
        log(f'CCD {ccd} failed on night {B} (rc {rc})'); cleanup(ccd, False); continue
    drop_science(ccd, B)
    run(['dt_confirm.py', pa, pb], {}, f'{T}/dt/f_confirm_{A}_{ccd}.log')
    s = summary(ccd)
    c_txt, n3 = '', 0
    if s['n_real'] > 0:
        c_txt, n3 = night_c(ccd)
        c_txt = '; ' + c_txt
    keep = n3 > 0 and free_gb() > 26
    cleanup(ccd, keep)
    log(f'CCD {ccd} done: A {s["A"]}; B {s["B"]}; {s["conf"]}{c_txt}; {(time.time() - t0) / 60:.0f} min'
        + ('; flux maps kept' if keep else ''))
    if n3 > 0:
        log(f'  THREE-NIGHT CANDIDATE: CCD {ccd}: {n3} -> see dt/f_confirm3_{A}_{ccd}.log')
log('FIELD DONE')
