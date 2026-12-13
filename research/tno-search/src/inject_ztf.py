"""Injection test for run_ztf_tno: plant synthetic objects at 30-70 au into one ZTF block and count recoveries.
usage: inject_ztf.py center n_obj seed"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd, healpy as hp
import tlink as tl, orbit as ob, linker as lk
import run_ztf_tno as R

S = '/tmp/claude-0/s/059102681848/scratchpad'
EPS = np.radians(23.4392911)
Rq = np.array([[1, 0, 0], [0, np.cos(EPS), -np.sin(EPS)], [0, np.sin(EPS), np.cos(EPS)]])   # ecliptic -> ICRS


def synth_state(ra, dec, tref, r, rng):
    E = lk.earth_interp(np.array([tref]))[0]
    u = ob.unit(np.array([ra]), np.array([dec]))[0]
    eu = E @ u
    rho = -eu + np.sqrt(eu ** 2 - E @ E + r * r)
    X = E + rho * u
    xe = Rq.T @ X; xh = xe / np.linalg.norm(xe)
    p1 = np.cross(xh, [0, 0, 1.0]); p1 /= np.linalg.norm(p1); p2 = np.cross(xh, p1)
    beta = np.arcsin(xh[2])
    inc = max(rng.uniform(0, np.radians(25)), abs(beta) + 1e-3)
    best = None
    for a in np.linspace(0, 2 * np.pi, 3601):
        n = np.cos(a) * p1 + np.sin(a) * p2
        if n[2] > 0:
            dd = abs(n[2] - np.cos(inc))
            if best is None or dd < best[0]:
                best = (dd, n)
    n = best[1]
    vt = np.cross(n, xh) * np.sqrt(ob.GM / r) * rng.uniform(0.85, 1.12)
    vr = xh * rng.normal(0, 0.08) * np.sqrt(ob.GM / r)
    return X, Rq @ (vt + vr)


def main():
    c, nobj, seed = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
    T, Syn, D, pixs = gen(c, nobj, seed)
    search(c, seed, T, Syn, D, pixs)


def gen(c, nobj, seed):
    rng = np.random.default_rng(seed)
    D = R.load(); pixs = sorted(D.pix.unique())
    blk = set(pixs) & ({c} | set(int(p) for p in hp.get_all_neighbours(32, c) if p >= 0))
    if R.SRC == 'ztf':
        EX = pd.concat([pd.read_csv(f'{S}/data/ztf/pix{p:05d}_exp.csv') for p in blk]).drop_duplicates('exposure')
        HALF, AV, SIG, MARG = 0.43, 0.40, 0.15, 0.3
    else:
        EX = pd.read_csv(f'{S}/data/exposures_depth_all.csv')
        EX = EX[(EX.exptime >= 30) & EX['filter'].isin(list('grizY'))]
        ra0, de0 = hp.pix2ang(32, c, lonlat=True)
        sep = np.degrees(np.arccos(np.clip(ob.unit(EX.ra.values, EX.dec.values) @ ob.unit(np.array([ra0]), np.array([de0])).T, -1, 1)))[:, 0]
        EX = EX[sep < 4.5].copy()
        HALF, AV, SIG, MARG = 1.0, 0.65, 0.06, 0.3     # 0.65: near_static veto and chip gaps in crowded fields
    EX['night'] = np.floor(EX.mjd - 0.75).astype(int)
    B = D[D.pix.isin(blk)]
    nights = np.sort(B.night.unique())
    rows = []
    syn = []
    for k in range(nobj):
        tref = rng.choice(nights) + rng.uniform(-15, 15)
        th, ph = hp.pix2ang(32, c)
        # random point in the centre pixel
        while True:
            ra = np.degrees(ph) + rng.uniform(-1.5, 1.5); dec = 90 - np.degrees(th) + rng.uniform(-1.5, 1.5)
            if hp.ang2pix(32, ra, dec, lonlat=True) == c:
                break
        r = rng.uniform(30, 70)
        X, V = synth_state(ra, dec, tref, r, rng)
        Vmag = rng.uniform(16.5, 20.5) if R.SRC == 'ztf' else rng.uniform(17.5, 22.5)
        sel = EX[(EX.mjd > tref - 60) & (EX.mjd < tref + 60)]
        if not len(sel):
            continue
        mjd = sel.mjd.values; n = len(mjd)
        Ee = lk.earth_interp(mjd); dt = (mjd - tref) / 365.25
        rr = ob.kepler_vec(np.repeat(X[None], n, 0), np.repeat(V[None], n, 0), dt)
        lt = np.linalg.norm(rr - Ee, axis=1) / ob.C_AU_YR
        rr = ob.kepler_vec(np.repeat(X[None], n, 0), np.repeat(V[None], n, 0), dt - lt)
        pra, pde = ob.radec(rr - Ee)
        dra = ((pra - sel.ra.values + 180) % 360 - 180) * np.cos(np.radians(pde))
        if R.SRC == 'ztf':
            inside = (np.abs(dra) < HALF) & (np.abs(pde - sel.dec.values) < HALF)
            mag = Vmag + np.where(sel['filter'].values == 'g', 0.62, -0.19)
        else:
            inside = np.hypot(dra, pde - sel.dec.values) < HALF
            mag = Vmag + sel['filter'].map({'g': 0.62, 'r': -0.19, 'i': -0.55, 'z': -0.65, 'Y': -0.7}).values
        seen = inside & (mag < sel.depth95.values - MARG) & (rng.random(n) < AV)
        s = pd.DataFrame({'id': [f'syn{k}_{j}' for j in range(seen.sum())], 'ra': pra[seen] + rng.normal(0, SIG, seen.sum()) / 3600 / np.cos(np.radians(pde[seen])),
                          'dec': pde[seen] + rng.normal(0, SIG, seen.sum()) / 3600, 'mjd': mjd[seen], 'mag': mag[seen]})
        s['pix'] = hp.ang2pix(32, s.ra.values, s.dec.values, lonlat=True)
        s = s[s.pix.isin(blk)]
        s['night'] = np.floor(s.mjd - 0.75).astype(int)
        rows.append(dict(k=k, tref=tref, r=r, V=Vmag, ndet=len(s), nnights=s.night.nunique(),
                         maxn45=max([((s.night >= a) & (s.night < a + R.W)).groupby(s.night).any().sum() for a in s.night] or [0])))
        syn.append(s)
    Syn = pd.concat(syn, ignore_index=True)
    Syn.to_csv(f'{S}/tno/inject_{R.SRC}_{c}_{seed}_det.csv', index=False)
    return pd.DataFrame(rows), Syn, D, pixs


def search(c, seed, T, Syn, D, pixs):
    D2 = pd.concat([D, Syn], ignore_index=True)
    R.init(D2, pixs)
    _, res, nwin, dt = R.run_center(c)
    rec = {}
    for t in res:
        ids = t['ids'].split(';')
        ks = [int(i.split('_')[0][3:]) for i in ids if i.startswith('syn')]
        if ks:
            kk = max(set(ks), key=ks.count)
            if ks.count(kk) >= R.MIN_N and ks.count(kk) >= 0.75 * len(ids):
                rec[kk] = max(rec.get(kk, 0), ks.count(kk))
    T['rec'] = T.k.map(lambda k: k in rec)
    T['linkable'] = T.maxn45 >= R.MIN_N
    T.to_csv(f'{S}/tno/inject_{R.SRC}_{c}_{seed}.csv', index=False)
    nreal = sum(1 for t in res if not any(i.startswith('syn') for i in t['ids'].split(';')))
    print(f'center {c}: windows {nwin}, {dt:.0f}s, injected {len(T)}, linkable {T.linkable.sum()}, '
          f'recovered {T.rec.sum()} ({T[T.linkable].rec.mean():.2f} of linkable); real-only tracks {nreal}')
    print(T.groupby(pd.cut(T.V, [16, 18, 19, 19.5, 20, 20.5, 21, 21.5, 22, 23]), observed=True).agg(n=('k', 'size'), linkable=('linkable', 'sum'), rec=('rec', 'sum')).to_string())


if __name__ == '__main__':
    main()
