#!/bin/bash
set -euo pipefail
source runs/atg_e9_20261217/env.sh
exec 6>"$r/queueBuild9.lock"
flock -n 6
if ! test -s "$r/QA/S2/proof.txt";then
  bash "$t/qaS2.sh" >>"$r/buildQA2.log" 2>&1 || echo 'S2 QA incomplete'
fi
sync -f "$r"
if ! test -s "$r/versions/S3/identity.json";then
  bash "$t/build3.sh" >>"$r/build3.log" 2>&1
fi
date -u
sync -f "$r"
