#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
until test -s tables/time1.csv; do
  if grep -q Traceback log/timer;then tail -9 log/timer |cut -c1-163;exit 1;fi
  sleep 4
done
python3 -B lab/supplement.py > log/holdout 2>&1||{ tail -9 log/holdout |cut -c1-190;exit 1; }
sync -f .
tail -4 log/holdout
