#!/bin/bash
set -euo pipefail
source runs/atg_e9_20261217/env.sh
id=$(cut -c1-8 /proc/sys/kernel/random/boot_id)
while systemctl --user is-active --quiet "atg-e9-finishpanels2-$id";do sleep 5;done
test -s "$r/clocks/ritual10/means.csv"
test -s "$r/clocks/long12/means.csv"
exec 7>"$r/reproduce.lock"
flock -n 7
python3 -u "$t/exposureB.py"
python3 -u "$t/bundleB8.py" test
date -u
echo "verified across all B8 streams"
