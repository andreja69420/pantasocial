#!/bin/bash
# One line per new event: DECam tracks, ZTF tracks that pass alert vetting or match known objects, stage ends, errors.
cd "$(dirname "$0")"; touch vet_seen.txt ev_seen.txt
emit() { if ! grep -qxF "$1" ev_seen.txt; then echo "$1" >> ev_seen.txt; echo "$1"; fi; }
while true; do
  for f in nsc_bulge.log nsc_ecl_*.log ztf_bulge_A.log ztf_bulge_B.log ztf_ac.log; do
    [ -f $f ] || continue
    grep -hE "tracks [1-9]|ALL DONE|Traceback|Error|CHAIN DONE" $f | grep -v "^center.*tracks [1-9]" | while read -r l; do emit "$f: $l"; done
    case $f in nsc*) grep -h "tracks [1-9]" $f | while read -r l; do emit "$f: $l"; done;; esac
  done
  for t in ztf_bulge_tracks_A.csv ztf_bulge_tracks_B.csv ztf_ac_tracks.csv; do
    [ -f $t ] || continue
    ../venv/bin/python -I ztf_vet_tno.py $t ${t%.csv}_vet.csv > /dev/null 2>&1
    ../venv/bin/python -I -c "
import pandas as pd
V=pd.read_csv('${t%.csv}_vet.csv')
for r in V.itertuples():
    print(f'$t {r.track} {r.center} {r.ra:.3f} {r.dec:.3f} mjd0={r.mjd0:.1f} n={r.nights} r={r.r:.1f} a={r.a:.1f} e={r.e:.2f} i={r.inc:.1f} drbmin={r.drb_min:.2f} V={r.mag_med:.1f} :: {r.verdict}')
" 2>/dev/null | while read -r line; do case "$line" in *PASS*|*KNOWN*) emit "$line";; esac; done
  done
  m=$(tail -1 memwatch.log | awk '{split($3,a,"MB"); print a[1]+0}'); [ "$m" -gt 9000 ] && echo "MEM HIGH $m MB"
  sleep 120
done
