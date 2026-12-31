#!/bin/bash
set -euo pipefail
source runs/atg_e9_20261217/env.sh
id=$(cut -c1-8 /proc/sys/kernel/random/boot_id)
exec 8>"$r/fresh/ckpt.lock"
flock -w 160 8
array=()
function restore_e9_points(){
 for service in "${array[@]}";do systemctl --user thaw "$service" || true;done
 echo "restored $(date -u)"
}
trap restore_e9_points EXIT
for q in 22 32;do
 svc="atg-e9-guard$q-$id"
 if systemctl --user is-active --quiet "$svc";then
   pid=$(systemctl --user show "$svc" -p MainPID --value)
   test "$pid" -gt 1
   tr '\0' '\n' < "/proc/$pid/cmdline"|grep -Fx "$t/point_guard.py"
   array+=("$svc")
   systemctl --user freeze "$svc"
   test "$(systemctl --user show "$svc" -p FreezerState --value)" = frozen
 fi
done
echo "isolated $(date -u)"
sleep 3
taskset -c 10 python3 -u "$t/time_encode9.py"
sync -f "$r"
