import sys; sys.path.insert(0, '.')
from tap import tap
txt = tap("SELECT id, ra, dec, mjd, deltamjd, ndet FROM nsc_dr2.object WHERE ra BETWEEN 34.6 AND 36.3 AND dec BETWEEN -50.0 AND -49.1 AND deltamjd >= 1.0", timeout=900)
open('../data/nsc_cand/objects_long.csv', 'w').write(txt); print('rows', txt.count('\n') - 1)
