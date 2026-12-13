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
" 2>/dev/null | while read -r line; do case "$line" in *PASS*|*KNOWN*) if ! grep -qxF "$line" ev_seen.txt; then k=$(echo "$line" | cut -d' ' -f2); v=$(echo "$line" | sed 's/.* V=\([0-9.]*\).*/\1/'); extra=$(./vet_ztf_pass.sh $t $k $v | ../venv/bin/python -I -c "import sys,ast; s=sys.stdin.read().strip(); d=ast.literal_eval(s.replace('np.float64(','(')) if s else {}; print(f\"in-arc nights {d.get('other_nights')} hits {d.get('other_hits')} expected~{d.get('other_nights',0)*d.get('p_night',0):.1f} p={d.get('pval')}\")" 2>/dev/null); echo "$line" >> ev_seen.txt; pv=$(echo "$extra" | sed -n 's/.*p=\([0-9.e-]*\).*/\1/p'); on=$(echo "$extra" | sed -n 's/.*nights \([0-9]*\).*/\1/p'); if [ -z "$pv" ] || [ "${on:-0}" -lt 3 ] || ../venv/bin/python -I -c "import sys; sys.exit(0 if float('$pv')>=1e-3 else 1)"; then echo "$line"; echo "   $extra"; else echo "$line   [auto-rejected: $extra]" >> auto_rejected.txt; fi; fi;; esac; done
  done
  m=$(tail -1 memwatch.log | awk '{split($3,a,"MB"); print a[1]+0}'); [ "$m" -gt 9000 ] && echo "MEM HIGH $m MB"
  sleep 120
done
