#!/bin/bash
set -euo pipefail
for i in {1..360}; do
 if grep -q 'all LB passed' finish-tests.log;then break;fi
 sleep 1
done
test -s verify/ra.csv && test -s verify/probe.csv && test -s verify/lb.csv
sha256sum -c --quiet ids-resume.sha
sync -f .
date -u
sleep 3
python3 -u clocks.py > bench.log 2>&1 || { tail -10 bench.log;exit 1; }
sync -f .
date -u
cat verify/time.csv |cut -d, -f1-6
