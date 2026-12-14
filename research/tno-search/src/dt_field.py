"""Shift-and-stack search of the whole 2019 bulge field, one DECam CCD at a time: search night A with synthetic
objects, search night B carrying the same synthetic objects, test every night-A candidate on night B, then free
the disk (raw CCD frames ~14 GB and flux maps ~6 GB per CCD) before the next CCD. The next CCD's night-A frames
download in the background meanwhile. One summary line per CCD goes to dt/field.log.
usage: dt_field.py [ccd,ccd,...]"""
import os, sys, glob, json, time, shutil, subprocess, threading
import pandas as pd

S = '/tmp/claude-0/s/059102681848/scratchpad'
T, DL, PY = f'{S}/tno', f'{S}/data/dl_dt', f'{S}/venv/bin/python'
A, B, NINJ = 58663, 58664, 40
CCDS = [int(c) for c in sys.argv[1].split(',')] if len(sys.argv) > 1 else [c for c in range(1, 63) if c not in (2, 61)]
LOG = f'{T}/dt/field.log'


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


def prefetch(ccd):
    if free_gb() > 24:
        run(['dtrack.py', str(A), str(ccd), f'dt/f{A}_{ccd}'], {'DT_FETCH_ONLY': '1'}, f'{T}/dt/f{A}_{ccd}.log')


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
        out['conf'] = f'injected confirmed {int(ri.confirmed.sum())}/{len(ri)}, real confirmed {int(rn.confirmed.sum())}/{len(rn)}'
        out['n_real'] = int(rn.confirmed.sum())
    except Exception as e:
        out['conf'], out['n_real'] = f'n/a ({type(e).__name__})', 0
    return out


def cleanup(ccd, keep_maps):
    for f in glob.glob(f'{DL}/*_{ccd}.fits'):
        os.remove(f)
    if not keep_maps:
        for n in (A, B):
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
log(f'start: {len(todo)} CCDs to search ({len(done)} done before)')
pf = None
for i, ccd in enumerate(todo):
    t0 = time.time()
    if pf:
        pf.join()
    pa, pb = f'dt/f{A}_{ccd}', f'dt/f{B}_{ccd}'
    rc = run(['dtrack.py', str(A), str(ccd), pa, str(NINJ)], {}, f'{T}/{pa}.log')
    if rc != 0 or not os.path.exists(f'{T}/{pa}_cand.csv'):
        log(f'CCD {ccd} failed on night {A} (rc {rc})'); cleanup(ccd, False); continue
    drop_science(ccd, A)
    if i + 1 < len(todo):
        pf = threading.Thread(target=prefetch, args=(todo[i + 1],)); pf.start()
    rc = run(['dtrack.py', str(B), str(ccd), pb, str(NINJ)], {'DT_INJ_FROM': pa}, f'{T}/{pb}.log')
    if rc != 0 or not os.path.exists(f'{T}/{pb}_cand.csv'):
        log(f'CCD {ccd} failed on night {B} (rc {rc})'); cleanup(ccd, False); continue
    drop_science(ccd, B)
    run(['dt_confirm.py', pa, pb], {}, f'{T}/dt/f_confirm_{ccd}.log')
    s = summary(ccd)
    keep = s['n_real'] > 0 and free_gb() > 26
    cleanup(ccd, keep)
    log(f'CCD {ccd} done: A {s["A"]}; B {s["B"]}; {s["conf"]}; {(time.time() - t0) / 60:.0f} min'
        + ('; flux maps kept' if keep else ''))
    if s['n_real'] > 0:
        log(f'  CCD {ccd}: {s["n_real"]} night-A candidates reappear on night B -> see dt/f_confirm_{ccd}.log')
log('FIELD DONE')
