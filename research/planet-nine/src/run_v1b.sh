#!/bin/bash
# Re-search of crowded pixels (later pixels, 150k cap) with a 1" near-static veto (data/pix1). usage: run_v1.sh pull_log_to_wait_for
cd "$(dirname "$0")"; D=../data/pix1
export P9_VETO_ARCSEC=1 P9_MAX_DET=150000 P9_MAG_FLOOR=19.0
while true; do
  did=0
  for p in $(tail -n +2 ../data/target_pixels_v1.csv | cut -d, -f1); do
    f=$(printf "$D/pix%05d.csv.gz" $p); b=${f%.csv.gz}
    [ -f $f ] || continue
    [ -f ${b}_tracks.csv ] && continue
    mkdir ${b}.lock 2>/dev/null || continue
    timeout 1800 ../venv/bin/python -I search_pixel.py $f ../data/exposures_depth_all.csv 40 2>&1 || echo "pix $p TIMEOUT/FAIL"
    did=1
  done
  if [ $did = 0 ]; then grep -q '^done' $1 2>/dev/null && break; sleep 30; fi
done
echo ALLDONE
