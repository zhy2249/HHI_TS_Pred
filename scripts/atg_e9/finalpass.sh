#!/bin/bash
set -euo pipefail
source runs/atg_e9_20261217/env.sh
exec 7>"$r/finalpass.lock"
flock -n 7
test -s "$r/report10/b8_verification.csv"
python3 -u "$t/independent8.py"
python3 -u "$t/report11.py" independent
date -u
if ! test -s "$r/clocks/ritual10/means.csv";then
  taskset -c 10 /usr/bin/python3 -u "$t/time10.py" ritual10
fi
sync -f "$r"
if ! test -s "$r/clocks/long12/means.csv";then
  taskset -c 10 /usr/bin/python3 -u "$t/bench12.py" clock
fi
sync -f "$r"
date -u
echo 'all panels verified'
