#!/bin/bash
# Search every prepared ZTF pixel that has no tracks file yet, each against its own image table. usage: run_ztf.sh [scramble_seed]
cd "$(dirname "$0")"; D=../data/ztf; S=${1:-0}
export P9_MAX_DET=150000 P9_MAG_FLOOR=19.0 P9_AVAIL=0.40
for f in $D/pix?????.csv.gz; do
  b=${f%.csv.gz}
  if [ "$S" = 0 ]; then [ -f ${b}_tracks.csv ] && continue; else [ -f ${b}_scr${S}_tracks.csv ] && continue; fi
  P9_SCRAMBLE=$S timeout 1800 ../venv/bin/python -I search_pixel.py $f ${b}_exp.csv 40 2>&1 | tail -1 || echo "$f TIMEOUT/FAIL"
done
echo ZTF SEARCH DONE
