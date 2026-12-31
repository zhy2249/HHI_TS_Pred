#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
while ! test -s tables/timer.csv;do
 if grep -q Traceback log/clock;then echo 'Check timer';exit 1;fi
 sleep 3
done
python3 lab/aggregate.py
python3 lab/cal.py >log/cal_corrected 2>&1
python3 lab/proof.py
sync -f .
