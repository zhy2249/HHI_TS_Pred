#!/bin/bash
set -euo pipefail
source runs/atg_e9_20261217/env.sh
id=$(cut -c1-8 /proc/sys/kernel/random/boot_id)
exec 7>"$r/watch16.lock"
flock -n 7
while systemctl --user is-active --quiet "atg-e9-time16-$id";do sleep 4;done
for p in long16 pilot16 ritual16 plus16;do test -s "$r/clocks/$p/means.csv";done
date -u
/usr/bin/taskset -c 10 /usr/bin/python3 -u "$t/repeat16.py" repeat16
test -s "$r/clocks/repeat16/means.csv"
date -u
python3 "$t/check_law16.py" "$r/versions/S16/HHI/source/Lib/CommonLib/Atg9Score.h" > "$r/law16.json"
cat "$r/law16.json"
python3 -u "$t/record16.py" build
python3 -u "$t/record16.py" timing
python3 -u "$t/record16.py" recheck
sync -f "$r"
date -u
echo "S16 checked"

