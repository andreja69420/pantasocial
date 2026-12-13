#!/bin/bash
# Vet 4-night tracks pixel by pixel as the NSC downloads arrive; one last pass once the download is done.
cd "$(dirname "$0")"
while true; do
  fin=0; grep -q '^done' ../data/pix/pull_n4b.log && fin=1
  nice ../venv/bin/python -I vet_n4_pix.py ../data/n4_gain_pixels.csv ../data/vet_n4 3 2>&1 | grep -v -i 'warning\|c2\[n\]\|s = (x' >> ../data/vet_n4.log
  [ $fin = 1 ] && break
  sleep 120
done
echo 'VET LOOP DONE' >> ../data/vet_n4.log
