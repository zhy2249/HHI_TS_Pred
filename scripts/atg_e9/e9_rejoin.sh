#!/bin/bash
set -euo pipefail
source runs/atg_e9_20261217/env.sh
id=$(cut -c1-8 /proc/sys/kernel/random/boot_id)
systemctl --user list-units --state=running 'atg-e9-*' --no-pager|head -12
function launch_e9_recovery_job(){
    local key="$1"
    shift
    if systemctl --user is-active --quiet "atg-e9-$key-$id";then return;fi
    systemd-run --user --unit="atg-e9-$key-$id" --working-directory="$w" --property=StandardOutput=append:"$r/$key.log" --property=StandardError=append:"$r/$key.log" /usr/bin/env PYTHONPATH="$PYTHONPATH" PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 /usr/bin/python3 -u "$@"
}
for q in "$@";do
 case "$q" in 22|32) ;; *) exit 2 ;; esac
 f="$r/fresh/lowdelay_RitualDance_s256_f8_q$q"
 if [ -s "$f/ok.json" ]|| ! flock -n "$f/lock" true;then continue;fi
 [ "$(cat "$f/recovery-code")" = DMTCP4.1.1 ]
 launch_e9_recovery_job guard$q "$t/point_guard.py" "$q" resume
done
if flock -n "$r/rescue/retain.lock" true;then launch_e9_recovery_job retain "$t/retain_points.py";fi
sync -f "$r";date -u
