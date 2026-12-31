#!/bin/bash
set -euo pipefail
source runs/atg_e9_20261217/env.sh
id=$(cut -c1-8 /proc/sys/kernel/random/boot_id)
test -s "$r/versions/S9/identity.json" && test -s "$r/bound9/means.csv"
function run_e9_checked(){
  local name="$1"
  shift
  if systemctl --user is-active --quiet "atg-e9-$name-$id";then return;fi
  systemd-run --user --unit="atg-e9-$name-$id" --working-directory="$w" --property=StandardOutput=append:"$r/$name.log" --property=StandardError=append:"$r/$name.log" /usr/bin/env PYTHONPATH="$PYTHONPATH" PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 /usr/bin/python3 -u "$@"
}
if ! test -s "$r/gates9.csv";then run_e9_checked gate9 "$t/actual9b.py" gates;fi
if ! test -s "$r/bound9/s9_node64_verified.csv";then run_e9_checked verify9 "$t/actual9b.py" decode;fi
if ! test -s "$r/compat9/old.csv";then run_e9_checked compat9 "$t/actual9b.py" compat;fi
for pair in '14 s9_pressure' '16 s9_adaptive';do
  read -r q name <<< "$pair"
  if ! test -s "$r/smoke9/lowdelay_RaceHorsesC_s224_f3_q37/$name/verified.json";then
    run_e9_checked spot$q "$t/spot9.py" "$q"
  fi
done
date -u
