#!/bin/bash
if test -d runs/atg_e9_20261217/retired_411;then echo "Legacy checkpoint runner retired. Use direct9.py only for remaining points.";exit 2;fi
set -euo pipefail
source runs/atg_e9_20261217/env.sh
cd "$w"
if pgrep -f '^/usr/bin/python3 -u .*/atg_e9/fresh.py' || systemctl --user list-units --type=service --state=running --no-legend 'atg-e9-fresh*' | grep -q 'atg-e9-fresh';then echo 'A current batch is still running';exit 0;fi
if test "$(find "$r/fresh" -name ok.json -size +0c|wc -l)" -eq 4;then
    python3 "$t/fresh.py"
    exit 0
fi
id=$(cut -c1-8 /proc/sys/kernel/random/boot_id)
systemd-run --user --unit="atg-e9-fresh-$id" --working-directory="$w" --property=StandardOutput=append:"$r/fresh.log" --property=StandardError=append:"$r/fresh.log" /usr/bin/env OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 /usr/bin/python3 -u "$t/fresh.py"
systemctl --user show "atg-e9-fresh-$id" -p MainPID,ActiveState,Result

