#!/bin/bash
set -euo pipefail
source runs/atg_e9_20261217/env.sh
id=$(cut -c1-8 /proc/sys/kernel/random/boot_id)
exec 8>"$r/follow17.lock"
flock -n 8
for name in build17 prep17;do
    while systemctl --user is-active --quiet "atg-e9-$name-$id"; do sleep 4;done
done
test -s "$r/versions/S17/identity.json"
test -s "$r/results17/points.csv"
test "$(tail -n1 "$r/prep17.log")" = 'success prepare'
date -u
python3 -u "$t/actual17.py" check > "$r/check17.log" 2>&1 &
proc=$!
while kill -0 "$proc" 2>/dev/null && ! grep -aq 'three short streams OK' "$r/check17.log";do sleep 2;done
grep -aq 'three short streams OK' "$r/check17.log" || { tail -c 520 "$r/check17.log";exit 1; }
date -u
python3 -u "$t/spot17.py" 36 > "$r/spot17-36.log" 2>&1 &
a=$!
python3 -u "$t/spot17.py" 37 > "$r/spot17-37.log" 2>&1 &
b=$!
python3 -u "$t/actual17.py" gates > "$r/gates17.log" 2>&1 &
q=$!
rc=0
for handle in "$proc" "$a" "$b" "$q";do
    wait "$handle" || rc=1
    sync -f "$r"
done
test "$rc" -eq 0
date -u
echo "S17 validated"

