#!/bin/bash
set -euo pipefail
source runs/atg_e9_20261217/env.sh
id=$(cut -c1-8 /proc/sys/kernel/random/boot_id)
target="$r/fresh/lowdelay_RitualDance_s256_f8_q22/ok.json"
while systemctl --user is-active --quiet "atg-e9-guard22-$id";do sleep 6;done
test -s "$target"
bash "$t/ritual10.sh"
date -u
