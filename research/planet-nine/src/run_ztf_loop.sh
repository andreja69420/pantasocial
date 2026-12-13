#!/bin/bash
# Prepare and search ZTF pixels as their downloads finish; when both downloads are done, finish the search and run the
# scrambled-time control.
cd "$(dirname "$0")"
while true; do
  done_pull=0; grep -q 'ZTF PULL DONE' ../data/ztf_pull.log && grep -q 'ZTF EXP DONE' ../data/ztf_exp.log && done_pull=1
  nice ../venv/bin/python -I ztf_prep.py ../dl_ztf ../data/ztf > ../data/ztf_prep.log 2>&1
  nice ./run_ztf.sh >> ../data/ztf_search.log 2>&1
  [ $done_pull = 1 ] && break
  sleep 120
done
nice ./run_ztf.sh 1 > ../data/ztf_scramble1.log 2>&1
echo ZTF LOOP DONE >> ../data/ztf_search.log
