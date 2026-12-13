#!/bin/bash
# Pick up patches the main Rubin pull left as FAILED and fetch them in 16 sub-cones, until the main pull is done.
cd "$(dirname "$0")"; L=../data/fink_pull.log; O=../dl_fink/rubin
while true; do
  todo=$(grep -oP '^pix \K[0-9]+(?= FAILED)' $L | sort -u | while read p; do f=$(printf "$O/rubin%05d.csv.gz" $p); [ -f $f ] || echo $p; done)
  if [ -n "$todo" ]; then ../venv/bin/python -I fink_pull_split.py $O $todo; 
  elif grep -q 'PULL DONE' $L; then break; else sleep 60; fi
done
echo SPLIT LOOP DONE
