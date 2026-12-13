#!/bin/bash
# Search every downloaded pixel (each search uses 4 processes); loops until no new pixel files appear.
D=/tmp/claude-0/s/059102681848/scratchpad/data/pix
cd /tmp/claude-0/s/059102681848/scratchpad/p9
while true; do
  did=0
  for f in $(ls $D/pix*.csv.gz | sort); do
    b=${f%.csv.gz}
    [ -f ${b}_tracks.csv ] && [ ${b}_tracks.csv -nt search_pixel.py ] && continue
    ../venv/bin/python -I search_pixel.py $f ../data/exposures_depth.csv 40 2>&1
    did=1
  done
  if [ $did = 0 ]; then grep -q '^done' $D/pull2.log && break; sleep 30; fi
done
echo ALLDONE
