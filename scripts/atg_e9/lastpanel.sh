#!/bin/bash
set -euo pipefail
source runs/atg_e9_20261217/env.sh
id=$(cut -c1-8 /proc/sys/kernel/random/boot_id)
if systemctl --user list-units --state=running --no-legend 'atg-e9-*' |grep -q .;then echo 'Review active E9 jobs first';exit 2;fi
test -s "$r/fresh/lowdelay_RitualDance_s256_f8_q22/ok.json"
if [ ! -s "$r/report10/b8_verification.csv" ];then
  systemd-run --user --unit="atg-e9-b8-$id" --working-directory="$w" --property=StandardOutput=append:"$r/reviewB8.log" --property=StandardError=append:"$r/reviewB8.log" /bin/bash "$t/ritual10.sh"
  exit 0
fi
if pgrep -x 'DMTCP:EncoderAp|EncoderApp|DecoderApp|cc1plus'>/dev/null;then echo 'Other active local work';exit 3;fi
systemd-run --user --unit="atg-e9-finishpanels2-$id" --working-directory="$w" --property=StandardOutput=append:"$r/lastpanel.log" --property=StandardError=append:"$r/lastpanel.log" /bin/bash "$t/finalpass.sh"
