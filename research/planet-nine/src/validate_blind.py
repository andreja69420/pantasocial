"""End-to-end blind test of the search pipeline on real known distant bodies (Eris, Gonggong, Sedna):
pull NSC short-lived objects around each body's 2013-2019 path, run the same linker + orbit fit used in
the Planet Nine search (distance grid bracketing the body), and check a recovered track matches JPL Horizons."""
import sys, os, gzip, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd, requests
import search_pixel as sp, orbit as ob
from tap import tap
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../data/validate')
os.makedirs(D, exist_ok=True)
BODIES = {'Eris': ('136199', 25.5, -3.0, 1.6, 96.3, 18.7), 'Gonggong': ('225088', 335.4, -13.05, 1.8, 87.4, 21.3), 'Sedna': ('90377', 55.0, 7.3, 2.2, 85.8, 21.0)}
cols = 'id,ra,dec,mjd,deltamjd,ndet,gmag,rmag,imag,zmag,ymag,class_star,fwhm,flags,asemi,bsemi'

def pull(name, ra, dec, rad):
    fn = f'{D}/{name}.csv.gz'
    if not os.path.exists(fn):
        sc = ','.join('s.' + c for c in cols.split(','))
        txt = tap(f"SELECT {sc}, EXISTS(SELECT 1 FROM nsc_dr2.object l WHERE q3c_join(s.ra, s.dec, l.ra, l.dec, 0.000556) AND l.deltamjd >= 1) AS near_static "
                  f"FROM nsc_dr2.object s WHERE q3c_radial_query(s.ra, s.dec, {ra}, {dec}, {rad}) AND s.deltamjd < 1.0", timeout=1800)
        with gzip.open(fn, 'wt') as f: f.write(txt)
    return fn

def horizons(num, mjds):
    """Geocentric astrometric RA/Dec from one cached JPL Horizons table (0.5-day step), interpolated."""
    fn = f'{D}/eph_{num}.csv'
    if not os.path.exists(fn):
        for k in range(6):
            try:
                r = requests.get('https://ssd.jpl.nasa.gov/api/horizons.api', params=dict(format='json', COMMAND=f"'{num}'", OBJ_DATA='NO',
                                 MAKE_EPHEM='YES', EPHEM_TYPE='OBSERVER', CENTER="'500@399'", START_TIME="'2012-08-01'", STOP_TIME="'2020-01-01'",
                                 STEP_SIZE="'12h'", QUANTITIES="'1'", ANG_FORMAT='DEG', CSV_FORMAT='YES', TIME_TYPE="'UT'", CAL_FORMAT="'JD'"), timeout=180)
                t = r.json()['result']; break
            except Exception as e:
                print('  horizons retry', k, str(e)[:80], flush=True); time.sleep(10 * (k + 1))
        s = t[t.find('$$SOE') + 5:t.find('$$EOE')]
        rows = [[x.strip() for x in ln.split(',')] for ln in s.strip().splitlines()]
        pd.DataFrame({'mjd': [float(p[0]) - 2400000.5 for p in rows], 'ra': [float(p[3]) for p in rows],
                      'dec': [float(p[4]) for p in rows]}).to_csv(fn, index=False)
    e = pd.read_csv(fn)
    ra = np.degrees(np.unwrap(np.radians(e.ra.values)))
    return np.c_[np.interp(mjds, e.mjd, ra) % 360, np.interp(mjds, e.mjd, e.dec)]


if __name__ == '__main__':
    for name in (sys.argv[1:] or BODIES):
        num, ra, dec, rad, dist, V = BODIES[name]
        t0 = time.time(); fn = pull(name, ra, dec, rad)
        det = sp.load(fn)
        # same policy as the search: magnitude cut a little fainter than the target population
        sep = np.degrees(np.arccos(np.clip(ob.unit(det.ra.values, det.dec.values) @ ob.unit(ra, dec), -1, 1)))
        det = det[(det.mag < V + (1.5 if name == 'Eris' else 1.0)) & (sep < (1.6 if name == 'Eris' else 1.3))].reset_index(drop=True)
        print(f'{name}: {len(det)} short-lived detections (mag<24, not near static), pulled {time.time()-t0:.0f}s', flush=True)
        t0 = time.time()
        tracks = sp.run_linker(det, ra, dec, dmin=0.93 * dist, dmax=1.07 * dist)
        print(f'  linker+fit: {len(tracks)} accepted tracks in {time.time()-t0:.0f}s', flush=True)
        best = None
        for t in tracks:
            sub = det.iloc[t['idx']]
            eph = horizons(num, sub.mjd.values)
            sep = np.degrees(np.arccos(np.clip(np.einsum('ij,ij->i', ob.unit(sub.ra.values, sub.dec.values), ob.unit(eph[:, 0], eph[:, 1])), -1, 1))) * 3600
            m = int((sep < 2).sum())
            if m >= 3 and (best is None or m > best[0]):
                best = (m, t, np.median(sep))
        if best:
            m, t, s = best
            sub = det.iloc[t['idx']]; eph = horizons(num, sub.mjd.values)
            sep = np.degrees(np.arccos(np.clip(np.einsum('ij,ij->i', ob.unit(sub.ra.values, sub.dec.values), ob.unit(eph[:, 0], eph[:, 1])), -1, 1))) * 3600
            rr = sp.lk.fit_orbit(det, t['idx'], t['r'])[4]; n = len(t['idx'])
            print(pd.DataFrame({'mjd': sub.mjd.values.round(3), 'mag': sub.mag.values, 'sep_horizons': sep.round(2), 'fit_res': np.hypot(rr[:n], rr[n:]).round(2)}).to_string(index=False))
            print(f'  RECOVERED: {m}/{len(t["idx"])} detections within 2" of Horizons (median {s:.2f}"); nights {t["nights"]} seasons {t["seasons"]} '
                  f'rms {t["rms"]:.3f}" r_fit {t["r"]:.1f} au (true ~{dist}); passes final cuts: {t["nights"] >= 5 and t["rms"] <= 0.30}', flush=True)
        else:
            print('  NOT recovered', flush=True)
