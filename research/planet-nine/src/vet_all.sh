#!/bin/bash
# Image-level vetting of every real track that survives the final cuts (4 in parallel).
cd /tmp/claude-0/s/059102681848/scratchpad/p9
F=../data/final_real_tracks.csv
n=$(($(wc -l < $F) - 1)); mkdir -p ../data/vetlogs
for k in $(seq 0 $((n - 1))); do
  p=$(../venv/bin/python -I -c "import pandas as pd;print('%05d' % pd.read_csv('$F').pix[$k])")
  ../venv/bin/python -I vet.py $F $k ../data/pix/pix$p.csv.gz > ../data/vetlogs/track_$k.log 2>&1 &
  while [ $(jobs -r | wc -l) -ge 4 ]; do sleep 1; done
done
wait; grep -H "confirmed as transient" ../data/vetlogs/track_*.log
