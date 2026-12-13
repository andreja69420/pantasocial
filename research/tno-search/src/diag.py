"""Why was an injected object missed? Re-generate the injection set, then for chosen objects run each stage."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd, healpy as hp
import inject_ztf as I, tlink as tl, run_ztf_tno as R
c, nobj, seed = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]); ks = [int(x) for x in sys.argv[4].split(',')]
T, Syn, D, pixs = I.gen(c, nobj, seed)
D2 = pd.concat([D, Syn], ignore_index=True); R.init(D2, pixs)
B = R.block(c)
ra0, dec0 = hp.pix2ang(32, c, lonlat=True); lam0, bet0 = tl.ecl_of(ra0, dec0)
grid = tl.d_grid()
for k in ks:
    s = Syn[Syn.id.str.startswith(f'syn{k}_')].sort_values('mjd')
    row = T[T.k == k].iloc[0]
    print(f'--- k={k} r={row.r:.1f} V={row.V:.2f} nights={sorted(s.night.unique())}')
    nights = np.sort(B.night.unique())
    for s0 in nights[(nights >= s.night.min() - 44) & (nights <= s.night.max())]:
        if s0 not in set(nights): continue
        w = B[(B.night >= s0) & (B.night < s0 + R.W)].reset_index(drop=True)
        mine = set(np.where(w.id.str.startswith(f'syn{k}_'))[0])
        if len(set(w.night.values[list(mine)])) < R.MIN_N: continue
        best = None
        for d in grid[np.abs(grid - row.r) < 6]:
            for idx in tl.link_window(w, d, lam0, bet0, s0 + R.W / 2, min_nights=R.MIN_N, dt_min=R.DT_MIN, tol_pos=R.TOL_POS, tol_vel=R.TOL_VEL):
                ov = len(mine & set(idx))
                if best is None or ov > best[0]:
                    best = (ov, d, len(idx), idx)
        msg = f' win {s0}: own nights in window {len(set(w.night.values[list(mine)]))}'
        if best is None:
            print(msg + ' -> no cluster'); continue
        ov, d, n, idx = best
        pf = tl.prefit(w, idx, d, lam0, bet0, R.MIN_N)
        fit = tl.fit_clip(w, pf, d, R.RMS_MAX, R.MIN_N) if pf is not None else None
        print(msg + f' -> cluster at d={d:.1f}: {ov} own of {n}; prefit {None if pf is None else len(pf)}; fit {None if fit is None else (round(fit[0],3), len(fit[4]))}')
        break
