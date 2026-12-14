#!/bin/bash
# One line per new event: DECam tracks with 5+ detections or nights (or any in lighter fields), ZTF candidates surviving alert vetting + JPL + missing-nights test, first track of
# each known object, stage ends, errors, and difference-stack detections of shelved DECam tracks.
cd "$(dirname "$0")"; touch vet_seen.txt ev_seen.txt
emit() { if ! grep -qxF "$1" ev_seen.txt; then echo "$1" >> ev_seen.txt; echo "$1"; fi; }
while true; do
  for f in nsc_bulge.log nsc_bulge_r.log nsc_ecl_*.log ztf_bulge_A.log ztf_bulge_B.log ztf_ac.log; do
    [ -f $f ] || continue
    grep -hE "tracks [1-9]|ALL DONE|Traceback|Error|CHAIN DONE" $f | grep -v "^center.*tracks [1-9]" | while read -r l; do emit "$f: $l"; done
  done
  [ -f dt/field.log ] && grep -hE "THREE-NIGHT|FIELD DONE|failed" dt/field.log | while read -r l; do emit "shift-stack: $l"; done
  [ -f stack_queue.log ] && grep -hE "SEEN|QUEUE DONE|Traceback|Error" stack_queue.log | while read -r l; do emit "stack_queue: $l"; done
  for t in nsc_bulge_tracks.csv nsc_bulge_r_tracks.csv nsc_ecl_tracks_*.csv; do [ -f $t ] && ../venv/bin/python -I triage_nsc.py $t 2>> triage_err.log; done
  for t in ztf_bulge_tracks_A.csv ztf_bulge_tracks_B.csv ztf_ac_tracks.csv; do
    [ -f $t ] || continue
    ../venv/bin/python -I ztf_vet_tno.py $t ${t%.csv}_vet.csv > /dev/null 2>&1
    ../venv/bin/python -I triage_ztf.py $t 2>> triage_err.log
  done
  m=$(free -m | awk '/^Mem:/{print $3}'); [ "$m" -gt 12500 ] && echo "MEM HIGH: $m MB used of 16 GB"
  sleep 120
done
