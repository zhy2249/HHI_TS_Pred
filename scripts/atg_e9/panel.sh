#!/bin/bash
set -euo pipefail
source runs/atg_e9_20261217/env.sh
mode=$1
unit=$2
case "$unit" in atg-e9-fresh*) ;; idle) ;; *) exit 1 ;; esac
relax() { if [[ "$unit" != idle ]]; then systemctl --user thaw "$unit"; fi; }
if [[ "$unit" != idle ]]; then
    pid=$(systemctl --user show "$unit" -p MainPID --value)
    test "$pid" -gt 1
    tr '\0' '\n' <"/proc/$pid/cmdline" |grep -Fx "$t/fresh.py"
    # Only this session's RitualDance batch may be suspended between checkpoints.
    exec 8>"$r/fresh/ckpt.lock"
    flock -w 100 8
    trap relax EXIT
    systemctl --user freeze "$unit"
    test "$(systemctl --user show "$unit" -p FreezerState --value)" = frozen
    echo "frozen $(date -u)"
fi
sleep 3
taskset -c 10 python3 -u "$t/timeS2.py" "$mode"
echo "end $(date -u)"
sync -f "$r"

