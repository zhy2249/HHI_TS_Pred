#!/bin/bash
set -euo pipefail
# Use identical input paths to avoid artificial binary differences from __FILE__.
for i in 0 1 2;do
 v=g$i
 (
  python3 setup.py "$v"
  cmake --build "$v/build" -j2 > "$v/renew.log" 2>&1 || { grep -m3 'error:' "$v/renew.log";exit 1; }
  sync -f "$v"
 ) &
done
wait
for v in g0 g1 g2;do tail -1 "$v/renew.log";done
sha256sum -c control.shas
