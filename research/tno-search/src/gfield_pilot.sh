#!/bin/bash
# Pilot of the shift-and-stack search on the 2015 g-band field (RA 135.76, Dec -2.38; 8 nights of ~150 exposures):
# CCD 28, nights 57039 and 57040, synthetic bodies r = 22.5-25.5 (g = r + 0.7), then the cross-night test.
cd "$(dirname "$0")"
export DT_FIELD=135.76,-2.38 DT_BANDS=g:0.7 DT_MINEXP=60 DT_INJ_MAG=22.5,25.5 DT_THREADS=4
DL=../data/dl_dt
waitdisk() { until [ "$(df --output=avail -B1G /tmp | tail -1 | tr -d ' ')" -gt 22 ]; do sleep 60; done; }
run() {   # stop the step rather than let the kernel pick a victim when the container nears 16 GB
  nice -n 3 ../venv/bin/python -I dtrack.py "$@" & local pid=$!
  while kill -0 $pid 2>/dev/null; do
    [ "$(free -m | awk '/^Mem:/{print $3}')" -gt 13800 ] && { kill $pid; echo "KILLED (memory)"; }
    sleep 5
  done
  wait $pid
}
drop() { tail -n +2 dt/$1_sci.csv | cut -d, -f1 | while read e; do rm -f $DL/${e}_28.fits; done; }
waitdisk; run 57039 28 dt/g57039_28 40 > dt/g57039_28.log 2>&1; drop g57039_28
waitdisk; DT_INJ_FROM=dt/g57039_28 run 57040 28 dt/g57040_28 40 > dt/g57040_28.log 2>&1; drop g57040_28
nice -n 3 ../venv/bin/python -I dt_confirm.py dt/g57039_28 dt/g57040_28 > dt/g_confirm_28.log 2>&1
echo "G PILOT DONE" >> dt/g_confirm_28.log
