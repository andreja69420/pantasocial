#!/bin/bash
# Run the linking search on every prepared Rubin pixel that has no tracks file yet. usage: run_rubin.sh [scramble_seed]
cd "$(dirname "$0")"; D=../data/rubin; S=${1:-0}
export P9_MAX_DET=150000 P9_MAG_FLOOR=19.0
for f in $D/pix?????.csv.gz; do
  b=${f%.csv.gz}
  if [ "$S" = 0 ]; then [ -f ${b}_tracks.csv ] && continue; else [ -f ${b}_scr${S}_tracks.csv ] && continue; fi
  P9_SCRAMBLE=$S timeout 1800 ../venv/bin/python -I search_pixel.py $f ../data/rubin_exposures.csv 40 2>&1 | tail -1 || echo "$f TIMEOUT/FAIL"
done
echo RUBIN SEARCH DONE
