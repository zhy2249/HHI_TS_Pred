#!/bin/bash
set -eu
source runs/atg_e9_20261217/env.sh
id=$(cut -c1-8 /proc/sys/kernel/random/boot_id)
while systemctl --user is-active --quiet "atg-e9-time14-$id";do sleep 5;done
for panel in pilot14 long14 ritual14 plus14;do test -s "$r/clocks/$panel/means.csv";done
date -u
python3 "$t/check_law14.py" "$r/versions/S14/HHI/source/Lib/CommonLib/Atg9Calibration.h" > "$r/law14.json"
cat "$r/law14.json"
python3 -u "$t/record14.py" build
python3 -u "$t/record14.py" timing
python3 -u "$t/record14.py" recheck
sync -f "$r"
echo "S14 table and price audits passed"
date -u
