#!/bin/bash
# Run vet_tracks.py (with the same-night test) on chosen rows of a track file, one centre at a time.
cd "$(dirname "$0")"
tf=$1; shift
for k in "$@"; do
  ../venv/bin/python -I - "$tf" "$k" <<'PY'
import sys, pandas as pd, healpy as hp, os
T = pd.read_csv(sys.argv[1]); k = int(sys.argv[2]); r = T.iloc[k]
T.iloc[[k]].to_csv(f'vt_same_{k}.csv', index=False)
S = '/tmp/claude-0/s/059102681848/scratchpad'
pix = [q for q in [int(r.center)] + [int(q) for q in hp.get_all_neighbours(32, int(r.center)) if q >= 0] if os.path.exists(f'{S}/data/pix/pix{q:05d}.csv.gz')]
open(f'vt_same_{k}_pix.txt', 'w').write(','.join(map(str, pix)))
PY
  ../venv/bin/python -I vet_tracks.py vt_same_$k.csv nsc vt_same_${k}_out.csv vt_same_${k}_pix.txt > /dev/null 2>&1
  ../venv/bin/python -I -c "import pandas as pd; o=pd.read_csv('vt_same_${k}_out.csv').iloc[0]; print('track $k', 'other', int(o.other_hits), '/', int(o.other_nights), 'p', '%.2g' % o.pval, '| same night', int(o.same_hits), '/', int(o.same_exp), 'p', '%.2g' % o.p_same, '| all %.2g' % o.pval_all)"
  rm -f vt_same_$k.csv vt_same_${k}_pix.txt vt_same_${k}_out.csv
done
