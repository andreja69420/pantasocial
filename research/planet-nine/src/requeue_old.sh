#!/bin/bash
# Re-queue pixels searched with an older injection model (no _v3 marker) that are not running now.
D=/tmp/claude-0/s/059102681848/scratchpad/data/pix
running=$(ps -eo args | grep "search_pixel.py /" | grep -v grep | grep -o "pix[0-9]\{5\}" | sort -u)
n=0
for t in $D/pix*_tracks.csv; do
  b=${t%_tracks.csv}; p=$(basename $b)
  [ -f ${b}_v3 ] && { grep -q "fit-v4\|skipped" ${b}_v3 && continue; }
  echo "$running" | grep -q $p && continue
  rm -f ${b}_tracks.csv ${b}_inject.csv ${b}_v2 ${b}_v3 ${b}_SKIPPED; rmdir ${b}.lock 2>/dev/null; n=$((n+1))
done
echo "requeued $n"
# clear locks of pixels that were killed or failed (lock but no results) and are not running
m=0
for l in $D/pix*.lock; do
  b=${l%.lock}; p=$(basename $b)
  [ -f ${b}_tracks.csv ] && continue
  echo "$running" | grep -q $p && continue
  rmdir $l && m=$((m+1))
done
echo "cleared $m stale locks"
