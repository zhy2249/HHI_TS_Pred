#!/bin/bash
set -euo pipefail
source runs/atg_e9_20261217/env.sh
id=$(cut -c1-8 /proc/sys/kernel/random/boot_id)
test -s "$r/versions/S8/identity.json" && test -s "$r/bound8/means.csv"
function run_e9_checked(){
  local name="$1"
  shift
  if systemctl --user is-active --quiet "atg-e9-$name-$id";then return;fi
  systemd-run --user --unit="atg-e9-$name-$id" --working-directory="$w" --property=StandardOutput=append:"$r/$name.log" --property=StandardError=append:"$r/$name.log" /usr/bin/env PYTHONPATH="$PYTHONPATH" PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 /usr/bin/python3 -u "$@"
}
if ! test -s "$r/gates8.csv";then run_e9_checked gate8 "$t/actual8.py" gates bound8;fi
if ! test -s "$r/bound8/s8_leaf_verified.csv";then run_e9_checked verify8 "$t/actual8.py" decode bound8;fi
for pair in '10 s8_joint' '12 s8_fused_hi';do
  read -r q name <<< "$pair"
  if ! test -s "$r/smoke8/lowdelay_RaceHorsesC_s224_f3_q37/$name/verified.json";then
    run_e9_checked spot$q "$t/test_native8.py" "$q"
  fi
done
date -u
