#!/bin/bash
if test -d runs/atg_e9_20261217/retired_411;then echo "Legacy checkpoint runner retired. Use direct9.py only for remaining points.";exit 2;fi
set -euo pipefail
source runs/atg_e9_20261217/env.sh
id=$(cut -c1-8 /proc/sys/kernel/random/boot_id)
systemctl --user list-units --state=running 'atg-e9-*' --no-pager
ps -eo pid,ppid,comm,pcpu,etimes|grep -E 'EncoderApp|DMTCP|gzip|dmtcp|mix3|cc1plus'|head||:
function e9_job(){
   local name=$1
   shift
   if systemctl --user is-active --quiet "atg-e9-$name-$id";then return;fi
   systemd-run --user --unit="atg-e9-$name-$id" --working-directory="$w" --property=StandardOutput=append:"$r/$name.log" --property=StandardError=append:"$r/$name.log" /usr/bin/env PYTHONPATH="$PYTHONPATH" PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 /usr/bin/python3 -u "$@"
}
for q in 22 27 32;do
 f="$r/fresh/lowdelay_RitualDance_s256_f8_q$q"
 if [ -s "$f/ok.json" ]|| ! flock -n "$f/lock" true; then continue;fi
 args=("$t/resume_point.py" "$q")
 if [ "$q" = 32 ] || [ "$q" = 22 ];then args=("$t/take2.py" "$q");fi
 e9_job "resume$q" "${args[@]}"
done
e9_job retain "$t/retain_points.py"
if [ ! -s "$r/mix3_history/means.csv" ] && test "$(grep -ac finished "$r/scale3.log")" -gt 0;then e9_job mix3 "$t/mix3.py";fi
date -u
sync -f "$r"
