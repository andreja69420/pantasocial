#!/bin/bash
# When both anticenter alert pulls are done, prepare the pixels and search them (after the bulge ZTF halves finish).
cd "$(dirname "$0")"
until grep -q "ZTF PULL DONE" ../data/ztf_pull_ac.log && grep -q "ZTF PULL DONE" ../data/ztf_pull_ac2.log; do sleep 60; done
mkdir -p ../data/ztf_ac_in
for f in $(cut -d, -f1 ztf_anticenter_targets.csv | tail -n +2); do
  p=$(printf "%05d" $f)
  for e in .csv.gz _exp.csv _quads.csv; do [ -f ../dl_ztf/ztf$p$e ] && ln -sf ../../dl_ztf/ztf$p$e ../data/ztf_ac_in/ztf$p$e; done
done
grep -h "^pix" ../data/ztf_pull_ac.log ../data/ztf_pull_ac2.log >> ../data/ztf_pull.log
grep -h "^pix" ../data/ztf_exp_ac.log >> ../data/ztf_exp.log
(cd ../p9 && ../venv/bin/python -I ztf_prep.py ../data/ztf_ac_in ../data/ztf_ac > ../data/ztf_prep_ac.log 2>&1)
until grep -q "ALL DONE" ztf_bulge_A.log && grep -q "ALL DONE" ztf_bulge_B.log; do sleep 60; done
TNO_ZTF_DIR=../data/ztf_ac TNO_DTMIN=1.5 ../venv/bin/python -I -u run_ztf_tno.py ztf_ac_tracks.csv 2 > ztf_ac.log 2>&1
echo "ZTF AC CHAIN DONE" >> ztf_ac.log
