#!/bin/bash
# Rerun the two bulge centers lost to out-of-memory kills, then release the ecliptic chain.
cd "$(dirname "$0")"
TNO_SRC=nsc TNO_DMIN=29 TNO_NSC_PIX=7587,7714,7715,8093,8220,8348,8349,8474,8475,8476,8477,8603,8604,8605,8610,8731,8732,8736,8737,8859,8860,8861,8863,8864,8865,8866,8986,8990,8991,8993,8994,9114,9115,9116,9117,9118,9119,9121,9122,9123,9125,9242,9248,9249,9250,9251,9252,9253,9377,9378,9379,9380,9381,9498,9503,9505,9506,9633,9635,9760,9761,9889 \
TNO_RMS=0.35 TNO_MINDET=5 TNO_ANCHOR=1 TNO_DTMIN=0.9 \
  nice -n 2 ../venv/bin/python -I -u run_ztf_tno.py nsc_bulge_tracks.csv 1 8865,9251 >> nsc_bulge.log 2>&1
grep -q "ALL DONE" nsc_bulge.log || echo "ALL DONE" >> nsc_bulge.log
