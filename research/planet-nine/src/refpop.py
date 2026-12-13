import numpy as np, pandas as pd
from astropy.coordinates import SkyCoord
import astropy.units as u
p = pd.read_csv('../data/refpop/reference_population.csv', comment='#', skipinitialspace=True)
p.columns = [c.strip() for c in p.columns]
c = SkyCoord(p.ra.values * u.deg, p.dec.values * u.deg)
p['b'] = c.galactic.b.deg; p['l'] = c.galactic.l.deg
p['elat'] = c.barycentrictrueecliptic.lat.deg
rem = p[(p.ZTF == 0) & (p.DES == 0) & (p.PS1 == 0)]
print(f'total {len(p)}, remaining after ZTF+DES+PS1: {len(rem)} ({len(rem)/len(p):.1%})')
print('remaining |b|<10: %.1f%%  |b|<20: %.1f%%' % (100*(abs(rem.b) < 10).mean(), 100*(abs(rem.b) < 20).mean()))
print('remaining V quantiles 10/50/90:', np.percentile(rem.V, [10, 50, 90]).round(2), ' full:', np.percentile(p.V, [10, 50, 90]).round(2))
print('remaining R(au) quantiles:', np.percentile(rem.R, [10, 50, 90]).round(0))
print('remaining dec>-30 (PS1 reach): %.1f%%; dec<-30: %.1f%%' % (100*(rem.dec > -30).mean(), 100*(rem.dec <= -30).mean()))
rem = rem.copy()
rem['rabin'] = (rem.ra // 15).astype(int); rem['decbin'] = (rem.dec // 10 * 10).astype(int)
tab = rem.groupby(['rabin', 'decbin']).size().sort_values(ascending=False)
print('\nTop 15 sky cells (RA hour, Dec 10deg band) of remaining population:')
for (h, d), n in tab.head(15).items():
    s = rem[(rem.rabin == h) & (rem.decbin == d)]
    print(f'  RA {h:2d}h  Dec {d:+3d}..{d+10:+3d}: {n:5d} ({n/len(rem):.1%})  median V {s.V.median():.1f}  median |b| {abs(s.b).median():.0f}  med R {s.R.median():.0f}')
# remaining V vs galactic latitude, brighter subset
for lim in (21, 22, 23):
    s = rem[rem.V < lim]; print(f'remaining with V<{lim}: {len(s)} ({len(s)/len(rem):.1%}); of these |b|<15: {(abs(s.b)<15).mean():.0%}')
rem.to_csv('../data/refpop/remaining.csv', index=False)
