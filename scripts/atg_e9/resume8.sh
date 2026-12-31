#!/bin/bash
set -euo pipefail
source runs/atg_e9_20261217/env.sh
id=$(cut -c1-8 /proc/sys/kernel/random/boot_id)
if systemctl --user list-units --state=running --no-legend 'atg-e9-*'|grep -q .;then echo 'Review active E9 jobs first';exit 3;fi
if [ ! -s "$r/clocks/pilot8/means.csv" ] || [ ! -s "$r/clocks/long8/means.csv" ];then
  if pgrep -x 'DMTCP:EncoderAp|EncoderApp|DecoderApp|cc1plus'>/dev/null;then echo 'Activity on host';exit 3;fi
  if [ -s "$r/bound8/s8_fused_hi_verified.csv" ] && [ -s "$r/gates8.csv" ];then
    systemd-run --user --unit="atg-e9-time8-$id" --working-directory="$w" --property=StandardOutput=append:"$r/time8.log" --property=StandardError=append:"$r/time8.log" /usr/bin/env PYTHONPATH="$PYTHONPATH" PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 /usr/bin/taskset -c 10 /usr/bin/python3 -u "$t/time8.py" pilot8 long8
    echo 'Fixed decoder timing in progress'
    exit 0
  fi
fi
bash "$t/e9_rejoin.sh" 22 32
bash "$t/check8.sh"
date -u
