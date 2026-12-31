#!/bin/bash
set -euo pipefail
source runs/atg_e9_20261217/env.sh
id=$(cut -c1-8 /proc/sys/kernel/random/boot_id)
while systemctl --user is-active --quiet "atg-e9-follow17-$id";do sleep 5;done
test "$(tail -n1 "$r/follow17.log")" = 'S17 validated'
test "$(wc -l < "$r/results17/checks.csv")" -eq 184
test "$(wc -l < "$r/gates17.csv")" -eq 406
test -s "$r/QA/S16/proof.txt"
date -u
/usr/bin/taskset -c 10 /usr/bin/python3 -u "$t/panel17.py" long17 pilot17 ritual17 repeat17
date -u
echo "S17 timing complete"
