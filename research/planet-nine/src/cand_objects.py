import sys, time; sys.path.insert(0, '.')
from tap import tap
t0 = time.time()
q = ("SELECT id, ra, dec, mjd, deltamjd, ndet, ndetg, ndetr, ndeti, ndetz, ndety, gmag, rmag, imag, zmag, ymag, "
     "class_star, fwhm, flags, asemi, bsemi FROM nsc_dr2.object "
     "WHERE ra BETWEEN 34.6 AND 36.3 AND dec BETWEEN -50.0 AND -49.1 AND deltamjd < 1.0")
txt = tap(q, timeout=900)
open('../data/nsc_cand/objects_short.csv', 'w').write(txt)
print('rows', txt.count('\n') - 1, f'{time.time()-t0:.0f}s')
q2 = ("SELECT COUNT(*) FROM nsc_dr2.object WHERE ra BETWEEN 34.6 AND 36.3 AND dec BETWEEN -50.0 AND -49.1")
print('all objects in box:', tap(q2).split()[-1], f'{time.time()-t0:.0f}s')
