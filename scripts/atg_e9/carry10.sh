#!/bin/bash
set -euo pipefail
source runs/atg_e9_20261217/env.sh
id=$(cut -c1-8 /proc/sys/kernel/random/boot_id)
if systemctl --user list-units --state=running --no-legend 'atg-e9-*'|grep -q .;then echo 'Inspect already-running tasks first';exit 3;fi
if ! test -s "$r/bound10/s10_metadata_verified.csv" || ! test -s "$r/smoke10/lowdelay_RaceHorsesC_s224_f3_q37/s10_pairLite/verified.json" || ! test -s "$r/smoke10/lowdelay_RaceHorsesC_s224_f3_q37/s10_pair/verified.json";then
  bash "$t/e9_rejoin.sh" 22
  bash "$t/test10.sh"
  exit 0
fi
if ! test -s "$r/report10/s10_verification.csv";then python3 -u "$t/data10.py" s10 > "$r/data10.log" 2>&1;fi
if ! test -s "$r/clocks/long10/means.csv";then
  if pgrep -x 'DMTCP:EncoderAp|EncoderApp|DecoderApp|cc1plus'>/dev/null;then exit 3;fi
  systemd-run --user --unit="atg-e9-t10-$id" --working-directory="$w" --property=StandardOutput=append:"$r/time10.log" --property=StandardError=append:"$r/time10.log" /bin/bash "$t/bench10.sh" pilot10 long10
else
  if ! test -s "$r/fresh/lowdelay_RitualDance_s256_f8_q22/ok.json";then bash "$t/e9_rejoin.sh" 22;fi
fi
date -u
