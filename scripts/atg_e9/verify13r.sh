#!/bin/bash
set -euo pipefail
source runs/atg_e9_20261217/env.sh
id=$(cut -c1-8 /proc/sys/kernel/random/boot_id)
unit=atg-e9-build13r-$id
while systemctl --user is-active --quiet "$unit";do sleep 4;done
test -s "$r/versions/S13R1/identity.json"
test -s "$r/results13/means.csv"
function launch_verified_s13(){
   local name=$1
   shift
   if systemctl --user is-active --quiet "atg-e9-$name-$id";then return;fi
   systemd-run --user --unit="atg-e9-$name-$id" --working-directory="$w" --property=StandardOutput=append:"$r/$name.log" --property=StandardError=append:"$r/$name.log" /usr/bin/env PYTHONPATH="$PYTHONPATH" PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 /usr/bin/python3 -u "$@"
}
python3 -u "$t/early13r.py" 0
if ! test -s "$r/gates13.csv";then launch_verified_s13 gate13r "$t/actual13r.py" gates;fi
if ! test -s "$r/results13/checks.csv";then launch_verified_s13 verify13r "$t/actual13r.py" check;fi
for v in '22 high' '24 lite';do
  read -r model label <<< "$v"
  if ! test -s "$r/smoke13/lowdelay_RaceHorsesC_s224_f3_q37/s13_$label/verified.json";then launch_verified_s13 "spot$model" "$t/spot13r.py" "$model";fi
done
date -u;sync -f "$r"
