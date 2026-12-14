"""Third-night test of candidates that dt_confirm.py found on night B. The night-A and night-B positions, a day
apart, fix the sky motion about 20 times better than one night does, so the night-C position is predicted to
an arcsecond or two. Night C's flux maps are stacked in a +-10 px box around the prediction over motions within
+-0.25"/h, and the S/N is normalised by the same stack over the surrounding 240-px box. A chance match on night B
has no reason to continue to night C; injected movers carried through all three nights calibrate the test.
usage: dt_confirm3.py A_prefix B_prefix C_prefix [min_snr_B]"""
import sys, json
import numpy as np, pandas as pd
from astropy.io import fits
from astropy.wcs import WCS
from astropy.coordinates import SkyCoord
import astropy.units as u

PA, PB, PC = sys.argv[1:4]
SMIN = float(sys.argv[4]) if len(sys.argv) > 4 else 6.0
R = pd.read_csv(f'{PB}_confirm.csv')
R = R[R.snr_B >= SMIN].reset_index(drop=True)
MA, MB, MC = (json.load(open(f'{p}_meta.json')) for p in (PA, PB, PC))
WB = WCS(fits.Header.fromtextfile(f'{PB}_ref.hdr')); WC = WCS(fits.Header.fromtextfile(f'{PC}_ref.hdr'))
AC = np.array(MC['A']); NX, NY = MC['nx'], MC['ny']
SC = pd.read_csv(f'{PC}_sci.csv'); WT = SC.wt.values; DTH = (SC.mjd.values - MC['tref']) * 24
PSI = np.load(f'{PC}_psi.npy', mmap_mode='r'); G = np.load(f'{PC}_g.npy').astype(np.float32)
c0 = WC.pixel_to_world_values(NX / 2, NY / 2)
ec = SkyCoord(c0[0] * u.deg, c0[1] * u.deg).barycentrictrueecliptic
p1 = SkyCoord(ec.lon - 0.05 * u.deg, ec.lat, frame='barycentrictrueecliptic').icrs
p0 = SkyCoord(ec.lon + 0.05 * u.deg, ec.lat, frame='barycentrictrueecliptic').icrs
EU = np.array([(p1.ra.deg - p0.ra.deg) * np.cos(np.radians(c0[1])), p1.dec.deg - p0.dec.deg]); EU /= np.hypot(*EU)
EW = np.array([-EU[1], EU[0]])
H, H2 = 10, 120
dab, dbc = (MB['tref'] - MA['tref']) * 24, (MC['tref'] - MB['tref']) * 24
rows = []
for r in R.itertuples():
    raB, deB = [float(v) for v in WB.pixel_to_world_values(r.xB + r.dx, r.yB + r.dy)]
    cd = np.cos(np.radians(deB))
    mot = np.array([(raB - r.ra) * cd, deB - r.dec]) * 3600 / dab          # arcsec/h east, north
    uu, ww = float(mot @ EU), float(mot @ EW)
    e, n = mot * dbc / 3600
    x0, y0 = [int(round(float(v))) for v in WC.world_to_pixel_values(raB + e / cd, deB + n)]
    d = dict(ra=r.ra, dec=r.dec, raB=raB, decB=deB, u_AB=uu, w_AB=ww, snr_A=r.snr_A, snr_B=r.snr_B,
             injected=r.injected, xC=x0, yC=y0)
    best = (-np.inf, 0, 0, 0, 0)
    for du in (-0.25, 0, 0.25):
        for dw in (-0.25, 0, 0.25):
            vx, vy = AC @ np.array([uu + du, ww + dw])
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
            out = ok.copy(); out[H2 - 4 * H:H2 + 4 * H + 1, H2 - 4 * H:H2 + 4 * H + 1] = False
            if out.sum() < 1000:
                continue
            v = sn[out]; nz = 1.4826 * np.median(np.abs(v - np.median(v)))
            cen = sn[H2 - H:H2 + H + 1, H2 - H:H2 + H + 1] / nz
            j = np.unravel_index(np.argmax(cen), cen.shape)
            if cen[j] > best[0]:
                best = (float(cen[j]), j[1] - H, j[0] - H, du, dw)
    d.update(snr_C=best[0], dxC=best[1], dyC=best[2], offC_arcsec=0.263 * np.hypot(best[1], best[2]), duC=best[3], dwC=best[4])
    rows.append(d)
O = pd.DataFrame(rows)
if len(O):
    O['confirmed3'] = O.snr_C >= 4.0
    O.to_csv(f'{PC}_confirm3.csv', index=False)
    pd.set_option('display.width', 250)
    for nm, s in (('injected', O[O.injected]), ('not injected', O[~O.injected])):
        print(f'{nm}: {len(s)} two-night candidates (S/N_B >= {SMIN}), {int(s.confirmed3.sum())} with S/N >= 4 on night C')
    print(O[~O.injected].round(3).to_string(index=False))
else:
    print(f'no two-night candidates with S/N_B >= {SMIN}')
