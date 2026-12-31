#!/bin/bash
set -euo pipefail
source ./paths
for zz in {1..1200};do
 if grep -q 'native complete' publish-tests.log;then break;fi
 sleep 1
done
test -s cert/lb.csv && test -s cert/ra.csv && test -s cert/probe.csv
test -s cert/ce_g1_g2.csv && test -s cert/ce_g3_old3.csv
sync -f .
sleep 3
cat /proc/sys/kernel/random/boot_id >cert/bench-id
python3 timing.py >cert/timing.log 2>&1 || { tail -15 cert/timing.log;exit 1; }
sync -f .
tail -3 cert/timing.log;cat cert/time.csv
