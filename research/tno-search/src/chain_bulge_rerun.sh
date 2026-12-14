#!/bin/bash
# After the DECam ecliptic chain, rerun the first 10 bulge patches with anchors: they ran before the anchor rule
# and hit the 12-million pair limit in 14 windows at 29-32 au. One worker, since bulge workers reach 7.6 GB.
cd "$(dirname "$0")"
until grep -q "NSC ECL CHAIN DONE" nsc_ecl_chain.log 2>/dev/null; do sleep 60; done
TNO_SRC=nsc TNO_DMIN=29 TNO_NSC_PIX=7587,7714,7715,8093,8220,8348,8349,8474,8475,8476,8477,8603,8604,8605,8610,8731,8732,8736,8737,8859,8860,8861,8863,8864,8865,8866,8986,8990,8991,8993,8994,9114,9115,9116,9117,9118,9119,9121,9122,9123,9125,9242,9248,9249,9250,9251,9252,9253,9377,9378,9379,9380,9381,9498,9503,9505,9506,9633,9635,9760,9761,9889 \
TNO_RMS=0.35 TNO_MINDET=5 TNO_ANCHOR=1 TNO_DTMIN=0.9 \
  nice -n 2 ../venv/bin/python -I -u run_ztf_tno.py nsc_bulge_r_tracks.csv 1 9377,8993,9248,9121,9242,9379,9506,8863,8860,9118 > nsc_bulge_r.log 2>&1
