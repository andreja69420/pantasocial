#!/bin/bash
# False-positive control: re-run the search on time-scrambled real detections (no injections) for a random pixel sample.
cd "$(dirname "$0")"; D=../data/pix
tail -n +2 ../data/scramble_sample.csv | while IFS=, read p stratum t4 n; do
  f=$(printf "$D/pix%05d.csv.gz" $p); b=${f%.csv.gz}
  [ -f ${b}_scr1_tracks.csv ] && continue
  if [ "$t4" = "True" ]; then export P9_MAX_DET=100000 P9_MAG_FLOOR=19.0; else export P9_MAX_DET=80000 P9_MAG_FLOOR=20.5; fi
  P9_SCRAMBLE=1 timeout 1800 ../venv/bin/python -I search_pixel.py $f ../data/exposures_depth_all.csv 40 2>&1 || echo "pix $p TIMEOUT/FAIL"
done
echo SCRAMBLE DONE
