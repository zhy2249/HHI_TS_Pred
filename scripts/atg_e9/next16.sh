#!/bin/bash
set -euo pipefail
source runs/atg_e9_20261217/env.sh
id=$(cut -c1-8 /proc/sys/kernel/random/boot_id)
exec 8>"$r/follow16.lock"
flock -n 8
for name in build16 prep16;do
    while systemctl --user is-active --quiet "atg-e9-$name-$id"; do sleep 4;done
done
test -s "$r/versions/S16/identity.json"
test -s "$r/results16/points.csv"
test "$(tail -n1 "$r/prep16.log")" = 'success prepare'
date -u
python3 -u "$t/actual16.py" check > "$r/check16.log" 2>&1 &
proc=$!
while kill -0 "$proc" 2>/dev/null && ! grep -aq 'five short streams OK' "$r/check16.log";do sleep 2;done
grep -aq 'five short streams OK' "$r/check16.log" || { tail -c 520 "$r/check16.log";exit 1; }
date -u
python3 -u "$t/spot16.py" 34 > "$r/spot16-34.log" 2>&1 &
a=$!
python3 -u "$t/spot16.py" 35 > "$r/spot16-35.log" 2>&1 &
b=$!
python3 -u "$t/actual16.py" gates > "$r/gates16.log" 2>&1 &
q=$!
rc=0
for handle in "$proc" "$a" "$b" "$q";do
    wait "$handle" || rc=1
    sync -f "$r"
done
test "$rc" -eq 0
date -u
echo "S16 validated"

