#!/bin/bash
set -euo pipefail
for i in {1..450};do
 if grep -qa 'Built target EncoderApp' release/resume.log && grep -qa 'Built target DecoderApp' release/resume.log;then break;fi;sleep 1
done
test -x release/bin/release/EncoderApp
date -u
python3 check.py smoke g3 old3 >cert/preflight.log 2>&1 || { tail -12 cert/preflight.log;exit 1; }
date -u
bash native-panel.sh release >cert/j3.log 2>&1 & b=$!
bash native.sh release probe >cert/probe.log 2>&1 & c=$!
python3 check.py ce g3 old3 >cert/ce3.log 2>&1 || { tail -8 cert/ce3.log; exit 1; }
sync -f .
date -u
wait $c
sync -f .
date -u
wait $b
sync -f .
date -u
