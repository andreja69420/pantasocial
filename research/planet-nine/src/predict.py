import sys; sys.path.insert(0, '.')
import numpy as np
from orbit import *
from astropy.time import Time
rng = np.random.default_rng(9)
ira, idec = 35.74075, -48.5125; ara, adec = 35.18379, -49.2135
tI0, tI1 = Time('1983-06-26'), Time('1983-09-01'); tA = Time('2006-12-26T12:00')
def jitter(ra, dec, smaj, smin, pa):
    a, b = rng.normal(0, smaj), rng.normal(0, smin); p = np.radians(pa)
    dn = a * np.cos(p) - b * np.sin(p); de = a * np.sin(p) + b * np.cos(p)
    return ra + de / 3600 / np.cos(np.radians(dec)), dec + dn / 3600
orbits = []
while len(orbits) < 2500:
    tI = Time(rng.uniform(tI0.mjd, tI1.mjd), format='mjd')
    r1, d1 = jitter(ira, idec, 18, 7, 79); r2, d2 = jitter(ara, adec, 10, 10, 0)
    rho1 = rng.uniform(200, 720); rho2 = rho1 + rng.uniform(-10, 10)
    X1, v1, t1e, ok = link(r1, d1, tI, r2, d2, tA, rho1, rho2)
    if not ok: continue
    a, e, inc, q, Q = elements(X1, v1)
    if 0 < a and e < 1: orbits.append((X1, v1, t1e.mjd, np.linalg.norm(X1), a, e, inc))
X = np.array([o[0] for o in orbits]); V = np.array([o[1] for o in orbits]); T = np.array([o[2] for o in orbits])
epochs = Time(np.arange(Time('2006-06-01').mjd, Time('2027-01-01').mjd, 5.0), format='mjd')
pred = np.zeros((len(X), len(epochs), 4))
for j, t in enumerate(epochs):
    pred[:, j] = np.array(observe_vec(X, V, T, t)).T
np.savez('pred.npz', pred=pred, mjd=epochs.mjd, X=X, V=V, T=T,
         r=np.array([o[3] for o in orbits]), a=np.array([o[4] for o in orbits]),
         e=np.array([o[5] for o in orbits]), inc=np.array([o[6] for o in orbits]))
print('bound orbits:', len(X))
for yr in (2006.48, 2013.7, 2016.0, 2019.0, 2024.0, 2026.95):
    j = np.argmin(abs(epochs.decimalyear - yr)); ra, de = pred[:, j, 0], pred[:, j, 1]
    print(f'{epochs[j].iso[:10]}: RA {ra.min():.2f}..{ra.max():.2f}  Dec {de.min():.2f}..{de.max():.2f}')
