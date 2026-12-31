#!/bin/bash
set -euo pipefail
source runs/atg_e9_20261217/env.sh
id=$(cut -c1-8 /proc/sys/kernel/random/boot_id);unit="atg-e9-time13-$id"
while systemctl --user is-active --quiet "$unit";do sleep 5;done
test -s "$r/clocks/ritual13/means.csv";test -s "$r/clocks/long13/means.csv"
exec 7>"$r/after13.lock"
flock -n 7
python3 -u "$t/record13.py" >"$r/registration13.log" 2>&1
python3 -u "$t/reduce13.py" >"$r/product13.log" 2>&1
date -u
