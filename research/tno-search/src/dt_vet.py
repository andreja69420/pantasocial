"""Light-curve vetting of dtrack.py peaks on full-resolution flux maps.

For each merged peak: the per-exposure S/N along its trajectory (best of the 3x3 pixel offsets around the binned
peak), the S/N from the exposures actually used, a chi-square of six time bins against constant flux (a variable
star crossed by the trajectory puts its flux in one or two bins), and the motion specificity: the best S/N at
motions 0.75"/h off in u or w, over the S/N at the peak's own motion. A moving point source loses most of its
signal there; a fixed source crossed by the trajectory does not. Injected movers calibrate the cuts.
usage: dt_vet.py out_prefix   (dtrack.py calls vet() at the end)"""
import sys, os, json
import numpy as np, pandas as pd
from astropy.io import fits
from astropy.wcs import WCS

CUT = dict(snr=7.0, chi2r=3.0, chi2f=0.05, vspec=0.7, hmin=0.45)


def vet(OUT):
    M = json.load(open(f'{OUT}_meta.json')); A = np.array(M['A']); NX, NY = M['nx'], M['ny']
    SCI = pd.read_csv(f'{OUT}_sci.csv'); WT = SCI.wt.values; DTH = (SCI.mjd.values - M['tref']) * 24
    PSI = np.load(f'{OUT}_psi.npy', mmap_mode='r'); E = np.arange(len(PSI))
    G = np.load(f'{OUT}_g.npy').astype(np.float32)
    W0 = WCS(fits.Header.fromtextfile(f'{OUT}_ref.hdr'))
    P = pd.read_csv(f'{OUT}_peaks.csv')
    P = P[P.snr >= CUT['snr'] - 1.0].reset_index(drop=True)
    tb = np.minimum((np.argsort(np.argsort(DTH)) * 6) // len(DTH), 5)
    half = DTH < np.median(DTH)

    def lc(x, y, vx, vy):
        X = np.rint(x + vx * DTH).astype(int); Y = np.rint(y + vy * DTH).astype(int)
        ok = (X >= 0) & (X < NX) & (Y >= 0) & (Y < NY)
        v, w = np.zeros(len(E), np.float32), np.zeros(len(E), np.float32)
        g = G[Y[ok], X[ok]]
        v[ok] = PSI[E[ok], Y[ok], X[ok]] * g                # flux / variance
        w[ok] = WT[ok] * g                                  # inverse variance
        return v, w

    def snr(vw, sel=None):
        v, w = vw
        used = w > 0 if sel is None else (w > 0) & sel
        return v[used].sum() / np.sqrt(w[used].sum()) if used.sum() > 5 else np.nan

    rows = []
    for r in P.itertuples():
        best = None
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                vw = lc(r.x + dx, r.y + dy, r.vx, r.vy); s = snr(vw)
                if best is None or (np.isfinite(s) and s > best[0]):
                    best = (s, r.x + dx, r.y + dy, vw)
        s, x, y, vw = best
        v, w = vw
        used = w > 0
        if not np.isfinite(s) or used.sum() < 20:
            continue
        F = v[used].sum() / w[used].sum()
        chi = 0.0
        for k in range(6):
            m = used & (tb == k)
            if m.sum() >= 3:
                chi += (v[m].sum() / w[m].sum() - F) ** 2 * w[m].sum()
        off = []
        for du, dw in ((0.75, 0), (-0.75, 0), (0, 0.75), (0, -0.75)):
            vx2, vy2 = np.array([r.vx, r.vy]) + A @ np.array([du, dw])
            off.append(snr(lc(x, y, vx2, vy2)))
        h1, h2 = snr(vw, half), snr(vw, ~half)
        d = dict(x=x, y=y, u=r.u, w=r.w, vx=r.vx, vy=r.vy, snr_search=r.snr, snr=s / r.norm, n_used=int(used.sum()),
                 chi2r=chi / 5 / r.norm ** 2, vspec=np.nanmax(off) / s if np.isfinite(off).any() else np.nan,
                 h1=h1 / r.norm, h2=h2 / r.norm, mag=25 - 2.5 * np.log10(F) if F > 0 else np.nan, norm=r.norm)
        for b in ('z', 'r', 'VR'):
            d[f'snr_{b}'] = snr(vw, SCI['filter'].values == b) / r.norm
        ra, de = W0.pixel_to_world_values(x, y); d['ra'], d['dec'] = float(ra), float(de)
        rows.append(d)
    R = pd.DataFrame(rows)
    R['hmin'] = np.minimum(R.h1, R.h2) / (R.snr / np.sqrt(2))
    # a bright mover also peaks, more weakly, at neighbouring motions a few arcsec away; keep only the strongest
    # peak within 40 px so those side-lobes neither pass as candidates nor match each other between nights
    R = R.sort_values('snr', ascending=False).reset_index(drop=True)
    ghost, kept = np.zeros(len(R), bool), []
    for i in range(len(R)):
        if any(np.hypot(R.x[i] - R.x[j], R.y[i] - R.y[j]) < 40 for j in kept):
            ghost[i] = True
        else:
            kept.append(i)
    R['ghost'] = ghost
    # the per-exposure 5-sigma clip flattens a bright mover's profile, which adds bin scatter and keeps more signal at
    # neighbouring motions, so the chi-square and motion-specificity allowances grow with S/N
    vlim = np.minimum(CUT['vspec'] + 0.01 * np.maximum(R.snr - 12, 0), 0.85)
    R['good'] = (R.snr >= CUT['snr']) & (R.chi2r < CUT['chi2r'] + CUT['chi2f'] * R.snr ** 2) & (R.vspec < vlim) & (R.hmin > CUT['hmin']) & ~R.ghost
    R['night'], R['ccd'], R['tref'] = M['night'], M['ccd'], M['tref']
    R['injected'] = False
    if os.path.exists(f'{OUT}_inj.csv'):
        I = pd.read_csv(f'{OUT}_inj.csv')
        I['snr'] = np.nan; I['good'] = False
        for i, j in I.iterrows():
            m = (np.hypot(R.x - j.x0, R.y - j.y0) < 5) & (np.abs(R.u - j.u) < 0.5) & (np.abs(R.w - j.w) < 0.5)
            R.loc[m, 'injected'] = True
            if m.any():
                I.loc[i, 'snr'] = R.snr[m].max(); I.loc[i, 'good'] = bool(R.good[m].any())
        I.to_csv(f'{OUT}_inj_vet.csv', index=False)
        for lo in np.arange(np.floor(I.mag.min() * 2) / 2, I.mag.max(), 0.5):
            q = I[(I.mag >= lo) & (I.mag < lo + 0.5)]
            print(f'injected r {lo:.1f}-{lo + 0.5:.1f}: {int(q.good.sum())}/{len(q)} pass all cuts', flush=True)
    R.to_csv(f'{OUT}_cand.csv', index=False)
    G = R[R.good & ~R.injected]
    pd.set_option('display.width', 250)
    print(f'{len(R)} peaks vetted; {int(R.good.sum())} pass all cuts, {len(G)} of them not injected', flush=True)
    if len(G):
        print(G.sort_values('snr', ascending=False).round(2).head(25).to_string(index=False), flush=True)
    return R


if __name__ == '__main__':
    vet(sys.argv[1])
