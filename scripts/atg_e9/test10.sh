#!/bin/bash
set -euo pipefail
source runs/atg_e9_20261217/env.sh
id=$(cut -c1-8 /proc/sys/kernel/random/boot_id)
test -s "$r/versions/S10/identity.json" && test -s "$r/bound10/means.csv"
function run_e9_checked(){
  local name="$1"
  shift
  if systemctl --user is-active --quiet "atg-e9-$name-$id";then return;fi
  systemd-run --user --unit="atg-e9-$name-$id" --working-directory="$w" --property=StandardOutput=append:"$r/$name.log" --property=StandardError=append:"$r/$name.log" /usr/bin/env PYTHONPATH="$PYTHONPATH" PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 /usr/bin/python3 -u "$@"
}
if ! test -s "$r/gates10.csv";then run_e9_checked gate10 "$t/actual10.py" gates;fi
if ! test -s "$r/bound10/s10_metadata_verified.csv";then run_e9_checked verify10 "$t/actual10.py" decode;fi
for pair in '18 s10_pair' '20 s10_pairLite';do
  read -r q name <<< "$pair"
  if ! test -s "$r/smoke10/lowdelay_RaceHorsesC_s224_f3_q37/$name/verified.json";then
    run_e9_checked spot$q "$t/spot10.py" "$q"
  fi
done
date -u
