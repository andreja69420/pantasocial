#!/bin/bash
# Search every prepared ZTF pixel that has no tracks file yet, each against its own image table. usage: run_ztf.sh [scramble_seed]
# The scrambled-time control runs on the pixels in ../data/ztf_scramble_sample.txt (a fixed random sample) when it exists.
cd "$(dirname "$0")"; D=../data/ztf; S=${1:-0}; L=../data/ztf_scramble_sample.txt
export P9_MAX_DET=150000 P9_MAG_FLOOR=19.0 P9_AVAIL=0.40
for f in $D/pix?????.csv.gz; do
  b=${f%.csv.gz}; p=${b: -5}
  if [ "$S" = 0 ]; then [ -f ${b}_tracks.csv ] && continue
  else [ -f ${b}_scr${S}_tracks.csv ] && continue; [ -f $L ] && ! grep -qx $p $L && continue; fi
  P9_SCRAMBLE=$S timeout 1800 ../venv/bin/python -I search_pixel.py $f ${b}_exp.csv 40 2>&1 | tail -1 || echo "$f TIMEOUT/FAIL"
done
echo ZTF SEARCH DONE
