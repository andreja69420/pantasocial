#!/bin/bash
# Parallel-safe runner: walks target lists in priority order, claims a pixel with an atomic mkdir lock.
# usage: run_list.sh pull_log_to_wait_for
cd "$(dirname "$0")"; D=../data/pix
export P9_MAX_DET=100000 P9_MAG_FLOOR=19.0
while true; do
  did=0
  for p in $(tail -q -n +2 ../data/target_pixels.csv ../data/target_pixels2.csv ../data/target_pixels3.csv ../data/target_pixels4.csv | cut -d, -f1); do
    f=$(printf "$D/pix%05d.csv.gz" $p); b=${f%.csv.gz}
    [ -f $f ] || continue
    [ -f ${b}_tracks.csv ] && continue
    mkdir ${b}.lock 2>/dev/null || continue
    timeout 1500 ../venv/bin/python -I search_pixel.py $f ../data/exposures_depth_all.csv 40 2>&1 || echo "pix $p TIMEOUT/FAIL"
    did=1
  done
  if [ $did = 0 ]; then grep -q '^done' $1 2>/dev/null && break; sleep 30; fi
done
echo ALLDONE
