#!/bin/bash
set -eu
source ./paths
# Verify default binaries separately from the rebuilt controls.
for zz in {1..540};do
 if test -s tests/release_probe/sha256.txt && test -s tests/release_ra/sha256.txt && test -s tests/release_ra/from_cra.log;then break;fi
 sleep 1
done
python3 certify.py "$saved" probe >cert/probe.audit 2>&1 || { tail -8 cert/probe.audit;exit 1; }
date -u
for zz in {1..650};do
 if [ "$(grep -la 'Built target DecoderAnalyserApp' g[012]/renew.log|wc -l)" = 3 ] && [ "$(grep -la 'Built target EncoderApp' g[012]/renew.log|wc -l)" = 3 ];then break;fi
 sleep 1
done
sleep 2
date -u
python3 certify.py "$saved" ra >cert/ra.audit 2>&1 || { tail -12 cert/ra.audit;exit 1; }
date -u
python3 check.py ce g1 g2 >cert/ce12.log 2>&1 || { tail -8 cert/ce12.log;exit 1; }
sync -f .
date -u
for zz in {1..450};do if test -s tests/release_lb/sha256.txt;then break;fi;sleep 1;done
python3 certify.py "$saved" lb >cert/lb.audit 2>&1 || { tail -10 cert/lb.audit;exit 1; }
sync -f .
date -u
echo 'native complete'
