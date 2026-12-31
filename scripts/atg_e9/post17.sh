#!/bin/bash
set -euo pipefail
source runs/atg_e9_20261217/env.sh
id=$(cut -c1-8 /proc/sys/kernel/random/boot_id)
exec 8>"$r/post17.lock"
flock -n 8
while systemctl --user is-active --quiet "atg-e9-time17-$id";do sleep 4;done
for stage in long17 repeat17 pilot17 ritual17;do test -s "$r/clocks/$stage/means.csv";done
date -u
python3 -u "$t/active17.py" 36 > "$r/active17-36.log" 2>&1 &
a=$!
python3 -u "$t/active17.py" 37 > "$r/active17-37.log" 2>&1 &
b=$!
rc=0
for handle in "$a" "$b";do
    wait "$handle" || rc=1
    sync -f "$r"
done
test "$rc" -eq 0
date -u
echo "S17 active profiles validated"

