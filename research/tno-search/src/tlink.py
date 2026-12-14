"""Single-season linker for objects at 25-110 au (HelioLinC-style, pair clustering) plus orbit fitting.

For a trial barycentric distance d, detections are moved to distance d along their line of sight, which
removes Earth's reflex motion. Within a 45-day window a body at that distance then moves almost linearly in
ecliptic tangent-plane coordinates. Pairs of detections from different nights give (position at tref,
velocity); pairs of one body agree, so clusters in that 4-D space are candidate tracks. Only prograde motion
within 45 degrees of the ecliptic and speeds between 0.15 and 1.45 times circular at d are paired.
"""
import os, sys
sys.path.insert(0, '/tmp/claude-0/s/059102681848/scratchpad/p9')
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
import linker as lk, orbit as ob

YR = 365.25
MAG_TOL = float(os.environ.get('TNO_MAGTOL', 1.5))
EPS = np.radians(23.4392911)
AS = 206264.806


def to_ecl(u):
    x, y, z = u[:, 0], u[:, 1], u[:, 2]
    return np.c_[x, y * np.cos(EPS) + z * np.sin(EPS), -y * np.sin(EPS) + z * np.cos(EPS)]


def tangent_ecl(hra, hdec, lam0, bet0):
    """Gnomonic projection in ecliptic coordinates around (lam0, bet0) [deg]; x east (+lambda), y north. arcsec."""
    v = to_ecl(ob.unit(hra, hdec))
    lam = np.arctan2(v[:, 1], v[:, 0]); bet = np.arcsin(np.clip(v[:, 2], -1, 1))
    l0, b0 = np.radians(lam0), np.radians(bet0)
    c = np.sin(b0) * np.sin(bet) + np.cos(b0) * np.cos(bet) * np.cos(lam - l0)
    x = np.cos(bet) * np.sin(lam - l0) / c
    y = (np.cos(b0) * np.sin(bet) - np.sin(b0) * np.cos(bet) * np.cos(lam - l0)) / c
    return x * AS, y * AS


def ecl_of(ra, dec):
    v = to_ecl(ob.unit(np.atleast_1d(ra), np.atleast_1d(dec)))
    return np.degrees(np.arctan2(v[:, 1], v[:, 0]))[0] % 360, np.degrees(np.arcsin(v[:, 2]))[0]


def d_grid(dmin=float(os.environ.get('TNO_DMIN', 25.0)), dmax=110.0, step40=0.5):
    g = [dmin]
    while g[-1] < dmax:
        g.append(g[-1] + step40 * (g[-1] / 40.0) ** 2)
    return np.array(g)


def link_window(det, d, lam0, bet0, tref, dt_min=4.0, dt_max=45.0, tol_pos=25.0, tol_vel=300.0,
                min_nights=4, max_pairs=1.2e7, anchor=None):
    """det: DataFrame with mjd, ra, dec, night (all inside one window). Returns list of index arrays.
    anchor: optional boolean array; if given, every pair must include at least one anchor detection."""
    hra, hdec, te = lk.helio_shift(det.mjd.values, det.ra.values, det.dec.values, d)
    x, y = tangent_ecl(hra, hdec, lam0, bet0)
    te = te / YR
    circ = 360.0 * 3600 / d ** 1.5
    slack = 350.0
    vmax, vmin = 1.45 * circ + slack, 0.15 * circ - slack
    nights = det.night.values
    if len(det) < 30000:
        vc = 0
        pr = cKDTree(np.c_[x, y]).query_pairs(vmax * dt_max / YR, output_type='ndarray')
        if len(pr) == 0:
            return []
        i, j = pr[:, 0], pr[:, 1]
        sw = te[j] < te[i]
        i, j = np.where(sw, j, i), np.where(sw, i, j)
        dtd = (te[j] - te[i]) * YR
        ok = (dtd >= dt_min) & (dtd <= dt_max) & (nights[i] != nights[j])
        if anchor is not None:
            ok &= anchor[i] | anchor[j]
        return _cluster(det, x, y, te, i[ok], j[ok], vmin, vmax, slack, tref, tol_pos, tol_vel, min_nights)
    un = np.unique(nights)
    mag = det['mag'].values if 'mag' in det else None
    gidx = {n: np.where(nights == n)[0] for n in un}
    trees = {n: cKDTree(np.c_[x[gidx[n]], y[gidx[n]]]) for n in un}
    if anchor is not None:
        gA = {n: gidx[n][anchor[gidx[n]]] for n in un}
        treesA = {n: cKDTree(np.c_[x[gA[n]], y[gA[n]]]) for n in un if len(gA[n])}
    nmed = {n: np.median(te[gidx[n]]) for n in un}
    vc = 0.5 * (vmax + max(vmin, 0))
    c45 = 0.7071 * vmax
    rfac = max(vmax - vc, np.hypot(c45 - vc, c45), np.hypot(max(vmin, 0) - vc, max(vmin, 0) + slack))
    I, J = [], []
    tot = 0
    for a in un:
        ia = gidx[a]
        for b in un:
            dtn = (nmed[b] - nmed[a]) * YR
            if dtn < dt_min or dtn > dt_max:
                continue
            dt = dtn / YR
            ib = gidx[b]
            if anchor is None:
                parts = [(ia, trees[b], ib)]
            else:      # anchors of a with all of b, and the rest of a with anchors of b
                parts = [(ia[anchor[ia]], trees[b], ib)]
                if b in treesA:
                    parts.append((ia[~anchor[ia]], treesA[b], gA[b]))
            for pa, tb, pb in parts:
                if len(pa) == 0:
                    continue
                ta = cKDTree(np.c_[x[pa] + vc * dt, y[pa]])
                sm = ta.sparse_distance_matrix(tb, rfac * dt, output_type='coo_matrix')
                if sm.nnz == 0:
                    continue
                ii = pa[sm.row].astype(np.int32); jj = pb[sm.col].astype(np.int32)
                del sm
                dtt = te[jj] - te[ii]
                vx = (x[jj] - x[ii]) / dtt; vy = (y[jj] - y[ii]) / dtt
                ok = (vx >= vmin) & (np.hypot(vx, vy) <= vmax) & (np.abs(vy) <= vx + slack)
                if mag is not None:
                    ok &= ~(np.abs(mag[ii] - mag[jj]) >= MAG_TOL)
                I.append(ii[ok]); J.append(jj[ok]); tot += ok.sum()
            if tot > max_pairs:
                break
        if tot > max_pairs:
            print(f'pair cap reached at d={d:.1f}', file=sys.stderr, flush=True)
            break
    if not I:
        return []
    i = np.concatenate(I); j = np.concatenate(J)
    return _cluster(det, x, y, te, i, j, vmin, vmax, slack, tref, tol_pos, tol_vel, min_nights)


def _cluster(det, x, y, te, i, j, vmin, vmax, slack, tref, tol_pos, tol_vel, min_nights):
    nights = det.night.values
    dt = te[j] - te[i]
    vx = (x[j] - x[i]) / dt; vy = (y[j] - y[i]) / dt
    sp = np.hypot(vx, vy)
    ok = (vx >= vmin) & (sp <= vmax) & (np.abs(vy) <= vx + slack)
    i, j, dt, vx, vy = i[ok], j[ok], dt[ok], vx[ok], vy[ok]
    if len(i) < 2:
        return []
    tm = 0.5 * (te[i] + te[j]); lever = tref / YR - tm
    x0 = 0.5 * (x[i] + x[j]) + vx * lever; y0 = 0.5 * (y[i] + y[j]) + vy * lever
    feat = np.c_[x0 / tol_pos, y0 / tol_pos, vx / tol_vel, vy / tol_vel].astype(np.float32)
    del x0, y0
    return _groups(np.arange(len(i)), i, j, feat, nights, min_nights, 1.0, 0)


def _groups(sub, i, j, feat, nights, min_nights, rad, depth):
    """Connected components of pairs whose features lie within rad; split oversized groups at a smaller radius."""
    pp = cKDTree(feat[sub]).query_pairs(rad, output_type='ndarray')
    if len(pp) == 0:
        return []
    n = len(sub)
    A = coo_matrix((np.ones(len(pp), np.float32), (pp[:, 0], pp[:, 1])), shape=(n, n))
    _, lab = connected_components(A, directed=False)
    del A, pp
    sizes = np.bincount(lab)
    good = sizes >= max(2, min_nights - 1)
    sel = np.where(good[lab])[0]
    out = []
    if len(sel) == 0:
        return out
    order = sel[np.argsort(lab[sel], kind='stable')]
    cuts = np.flatnonzero(np.diff(lab[order])) + 1
    for grp in np.split(order, cuts):
        g = sub[grp]
        idx = np.unique(np.r_[i[g], j[g]])
        if len(np.unique(nights[idx])) < min_nights:
            continue
        if len(idx) > 40 and depth < 3:
            if len(idx) <= 600:
                out.append(idx)
            out += _groups(g, i, j, feat, nights, min_nights, rad * 0.5, depth + 1)
        else:
            out.append(idx)
    return out
    order = sel[np.argsort(lab[sel], kind='stable')]
    ls = lab[order]
    cuts = np.flatnonzero(np.diff(ls)) + 1
    for grp in np.split(order, cuts):
        idx = np.unique(np.r_[i[grp], j[grp]])
        if len(np.unique(nights[idx])) >= min_nights:
            out.append(idx)
    return out


def thin(det, idx, per_night=3):
    """At most per_night detections per night (first, middle, last in time) to keep fits fast."""
    sub = det.iloc[idx]
    keep = []
    for n, g in sub.groupby('night'):
        o = np.argsort(g.mjd.values)
        pos = np.unique(np.round(np.linspace(0, len(o) - 1, min(per_night, len(o)))).astype(int))
        keep += list(np.asarray(idx)[np.flatnonzero(sub.night.values == n)][o[pos]])
    return np.array(sorted(keep))


def fit_clip(det, idx, d0, rms_max, min_nights, max_iter=40, warm=True):
    """Orbit fit with iterative removal of the worst detection (one per night kept at most twice).
    warm: refit from the previous solution after each removal, which needs far fewer evaluations."""
    idx = thin(det, np.array(idx))
    start = ts = None
    for _ in range(max_iter):
        if len(np.unique(det.night.values[idx])) < min_nights:
            return None
        try:
            rms, X, V, t0, r = lk.fit_orbit(det, idx, d0, start=start, t0=ts)
        except Exception:
            return None
        if warm:
            start, ts = np.r_[X, V], t0
        n = len(idx)
        rr = np.hypot(r[:n], r[n:])
        if rms <= rms_max and rr.max() <= 3 * rms_max:
            return rms, X, V, t0, idx, rr
        idx = np.delete(idx, np.argmax(rr))
    return None


def prefit(det, idx, d, lam0, bet0, min_nights, tol=4.0):
    """Cheap check before the orbit fit: straight-line motion in the shifted frame, clipping outliers."""
    idx = np.array(idx)
    sub = det.iloc[idx]
    hra, hdec, te = lk.helio_shift(sub.mjd.values, sub.ra.values, sub.dec.values, d)
    x, y = tangent_ecl(hra, hdec, lam0, bet0)
    t = (te - te.mean()) / YR
    keep = np.ones(len(idx), bool)
    for _ in range(len(idx)):
        if keep.sum() < 3:
            return None
        A = np.c_[np.ones(keep.sum()), t[keep]]
        cx = np.linalg.lstsq(A, x[keep], rcond=None)[0]; cy = np.linalg.lstsq(A, y[keep], rcond=None)[0]
        rr = np.hypot(x - (cx[0] + cx[1] * t), y - (cy[0] + cy[1] * t))
        rk = np.where(keep, rr, -1)
        if rk.max() <= tol:
            break
        keep[np.argmax(rk)] = False
    out = idx[keep]
    if len(np.unique(det.night.values[out])) < min_nights:
        return None
    return out


def screen_line(det, idx, d0, lam0, bet0, min_nights, tol=1.2, span=0.06, step=0.005):
    """Tighter cheap check between prefit and the orbit fit: straight line in the shifted frame with the distance free
    within +-span of d0, clipping to tol arcsec. Returns the best max residual, or None if no distance keeps
    min_nights nights. Over a 60-day window a real object at the right distance deviates from a line by well under 1"."""
    idx = np.asarray(idx); sub = det.iloc[idx]; nights = sub.night.values
    mjd, ra, dec = sub.mjd.values, sub.ra.values, sub.dec.values
    best = None
    for d in d0 * (1 + step * np.arange(-round(span / step), round(span / step) + 1)):
        hra, hdec, te = lk.helio_shift(mjd, ra, dec, d)
        x, y = tangent_ecl(hra, hdec, lam0, bet0)
        t = (te - te.mean()) / YR
        keep = np.ones(len(idx), bool)
        while keep.sum() >= 3:
            A = np.c_[np.ones(keep.sum()), t[keep]]
            cx = np.linalg.lstsq(A, x[keep], rcond=None)[0]; cy = np.linalg.lstsq(A, y[keep], rcond=None)[0]
            rr = np.hypot(x - (cx[0] + cx[1] * t), y - (cy[0] + cy[1] * t))
            rk = np.where(keep, rr, -1)
            if rk.max() <= tol:
                break
            keep[np.argmax(rk)] = False
        if keep.sum() >= 3 and len(np.unique(nights[keep])) >= min_nights:
            m = rr[keep].max()
            best = m if best is None or m < best else best
    return best


def anchors(det, vmax=5.0, slack=1.0, dtmin=0.5 / 1440, dtmax=4 / 24):
    """Detections with a same-night companion that could be the same slow body: 30 s to 4 h apart and at most
    slack + vmax("/h) * dt away. In dense DECam windows ~8% of detections qualify, while every linkable synthetic
    body has them on 3+ nights (it is seen in several exposures a night)."""
    a = np.zeros(len(det), bool)
    ra, dec, t, nights = det.ra.values, det.dec.values, det.mjd.values, det.night.values
    for n in np.unique(nights):
        ix = np.flatnonzero(nights == n)
        x = ra[ix] * np.cos(np.radians(dec[ix])) * 3600; y = dec[ix] * 3600
        pr = cKDTree(np.c_[x, y]).query_pairs(slack + vmax * dtmax * 24, output_type='ndarray')
        if not len(pr):
            continue
        i, j = pr[:, 0], pr[:, 1]
        dt = np.abs(t[ix[i]] - t[ix[j]])
        ok = (dt >= dtmin) & (dt <= dtmax) & (np.hypot(x[i] - x[j], y[i] - y[j]) <= slack + vmax * dt * 24)
        a[ix[i[ok]]] = True; a[ix[j[ok]]] = True
    return a
