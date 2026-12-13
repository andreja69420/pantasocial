#!/bin/bash
# False-positive control for the 1" crowded-field re-search: time-scrambled real detections, no injections.
# usage: run_scramble_v1.sh [seed]
cd "$(dirname "$0")"; D=../data/pix1; S=${1:-1}
export P9_VETO_ARCSEC=1 P9_MAX_DET=150000 P9_MAG_FLOOR=19.0
tail -n +2 ../data/scramble_sample_v1.csv | while IFS=, read p stratum n; do
  f=$(printf "$D/pix%05d.csv.gz" $p); b=${f%.csv.gz}
  [ -f ${b}_scr${S}_tracks.csv ] && continue
  t0=$(date +%s)
  P9_SCRAMBLE=$S timeout 1800 ../venv/bin/python -I search_pixel.py $f ../data/exposures_depth_all.csv 40 > /dev/null 2>&1 || echo "pix $p TIMEOUT/FAIL"
  echo "pix $p seed $S $(( $(date +%s) - t0 ))s"
done
echo SCRAMBLE_V1 DONE
