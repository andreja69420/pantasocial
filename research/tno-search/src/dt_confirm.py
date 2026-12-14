"""Second-night test of dtrack.py candidates: carry each night-A candidate forward on its measured sky motion to
night B's reference time, then stack night B's flux maps in a small box around the prediction (+-20 px) over motions
within +-0.5"/h of the night-A motion. The S/N is normalised by the robust scatter of the same stack over a
240-px box. A real body shows up near the prediction with the same motion; a noise peak of night A does not.
Night-B injections carried from night A (DT_INJ_FROM) calibrate the test.
usage: dt_confirm.py A_prefix B_prefix"""
import sys, json
import numpy as np, pandas as pd
from astropy.io import fits
from astropy.wcs import WCS
from astropy.coordinates import SkyCoord
import astropy.units as u

PA, PB = sys.argv[1], sys.argv[2]
C = pd.read_csv(f'{PA}_cand.csv')
C = C[(C.snr >= 6.5) & (C.hmin > 0.3) & (~C.ghost if 'ghost' in C else True)].reset_index(drop=True)
MA, MB = json.load(open(f'{PA}_meta.json')), json.load(open(f'{PB}_meta.json'))
AB = np.array(MB['A']); NX, NY = MB['nx'], MB['ny']
SB = pd.read_csv(f'{PB}_sci.csv'); WT = SB.wt.values; DTH = (SB.mjd.values - MB['tref']) * 24
PSI = np.load(f'{PB}_psi.npy', mmap_mode='r'); G = np.load(f'{PB}_g.npy').astype(np.float32)
WB = WCS(fits.Header.fromtextfile(f'{PB}_ref.hdr'))
c0 = WB.pixel_to_world_values(NX / 2, NY / 2)
ec = SkyCoord(c0[0] * u.deg, c0[1] * u.deg).barycentrictrueecliptic
p1 = SkyCoord(ec.lon - 0.05 * u.deg, ec.lat, frame='barycentrictrueecliptic').icrs
p0 = SkyCoord(ec.lon + 0.05 * u.deg, ec.lat, frame='barycentrictrueecliptic').icrs
EU = np.array([(p1.ra.deg - p0.ra.deg) * np.cos(np.radians(c0[1])), p1.dec.deg - p0.dec.deg]); EU /= np.hypot(*EU)
EW = np.array([-EU[1], EU[0]])
H, H2 = 20, 120
dt = (MB['tref'] - MA['tref']) * 24
rows = []
for r in C.itertuples():
    e, n = (r.u * EU + r.w * EW) * dt / 3600
    ra, de = r.ra + e / np.cos(np.radians(r.dec)), r.dec + n
    x0, y0 = [int(round(float(v))) for v in WB.world_to_pixel_values(ra, de)]
    d = dict(ra=r.ra, dec=r.dec, u=r.u, w=r.w, snr_A=r.snr, good_A=r.good, injected=r.injected, xB=x0, yB=y0)
    best = (-np.inf, 0, 0, 0, 0)
    for du in np.arange(-0.5, 0.51, 0.25):
        for dw in np.arange(-0.5, 0.51, 0.25):
            vx, vy = AB @ np.array([r.u + du, r.w + dw])
            acc = np.zeros((2 * H2 + 1, 2 * H2 + 1), np.float32); aw = np.zeros_like(acc); ws = 0.0
            for k in range(len(PSI)):
                xs, ys = x0 + int(round(vx * DTH[k])), y0 + int(round(vy * DTH[k]))
                if H2 <= xs < NX - H2 and H2 <= ys < NY - H2:
                    kp = G[ys - H2:ys + H2 + 1, xs - H2:xs + H2 + 1]
                    acc += PSI[k][ys - H2:ys + H2 + 1, xs - H2:xs + H2 + 1] * kp; aw += WT[k] * kp; ws += WT[k]
            if ws == 0:
                continue
            ok = aw > 0.1 * ws
            sn = np.zeros_like(acc); sn[ok] = acc[ok] / np.sqrt(aw[ok])
            out = ok.copy(); out[H2 - 2 * H:H2 + 2 * H + 1, H2 - 2 * H:H2 + 2 * H + 1] = False
            if out.sum() < 1000:
                continue
            v = sn[out]; nz = 1.4826 * np.median(np.abs(v - np.median(v)))
            cen = sn[H2 - H:H2 + H + 1, H2 - H:H2 + H + 1] / nz
            j = np.unravel_index(np.argmax(cen), cen.shape)
            if cen[j] > best[0]:
                best = (float(cen[j]), j[1] - H, j[0] - H, du, dw)
    d.update(snr_B=best[0], dx=best[1], dy=best[2], off_arcsec=0.263 * np.hypot(best[1], best[2]), du=best[3], dw=best[4])
    rows.append(d)
R = pd.DataFrame(rows)
R['confirmed'] = R.snr_B >= 5.0
R.to_csv(f'{PB}_confirm.csv', index=False)
pd.set_option('display.width', 250)
for nm, s in (('injected', R[R.injected]), ('not injected', R[~R.injected])):
    print(f'{nm}: {len(s)} night-A candidates, {int(s.confirmed.sum())} with S/N >= 5 on night B '
          f'({int((s.good_A & s.confirmed).sum())} of {int(s.good_A.sum())} that passed all night-A cuts)')
print(R[~R.injected].sort_values('snr_B', ascending=False).round(2).head(20).to_string(index=False))
