#!/bin/bash
# After the DECam bulge search finishes, search the lighter DECam ecliptic patches group by group.
cd "$(dirname "$0")"
until grep -q "ALL DONE" nsc_bulge.log; do sleep 60; done
for k in 0 1 2 3 4; do
  grep -q "ALL DONE" nsc_ecl_$k.log 2>/dev/null && continue
  TNO_SRC=nsc TNO_DMIN=29 TNO_NSC_PIX=$(cat nsc_ecl_${k}_pix.txt) TNO_RMS=0.35 TNO_DTMIN=0.9 \
    ../venv/bin/python -I -u run_ztf_tno.py nsc_ecl_tracks_$k.csv 2 $(cat nsc_ecl_${k}_centers.txt) > nsc_ecl_$k.log 2>&1
done
echo "NSC ECL CHAIN DONE" >> nsc_ecl_chain.log
