#!/bin/bash
# Keep preparing and searching newly downloaded Rubin pixels until both pulls finish; then redo every pixel with the final
# exposure table (injections depend on it), and run the scrambled-time control.
cd "$(dirname "$0")"
while true; do
  done_pull=0; grep -q 'PULL DONE' ../data/fink_pull.log && grep -q 'SPLIT LOOP DONE' ../data/fink_split.log && done_pull=1
  nice ../venv/bin/python -I rubin_prep.py ../dl_fink/rubin ../data/rubin ../data/rubin_exposures.csv > ../data/rubin_prep.log 2>&1
  nice ./run_rubin.sh >> ../data/rubin_search.log 2>&1
  [ $done_pull = 1 ] && break
  sleep 300
done
rm -f ../data/rubin/pix?????_tracks.csv ../data/rubin/pix?????_inject.csv ../data/rubin/pix?????_v3
nice ./run_rubin.sh > ../data/rubin_search_final.log 2>&1
nice ./run_rubin.sh 1 > ../data/rubin_scramble1.log 2>&1
echo RUBIN LOOP DONE >> ../data/rubin_search_final.log
