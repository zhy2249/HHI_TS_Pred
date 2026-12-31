#!/bin/bash
set -euo pipefail
saved=$1
date -u
for i in {1..480};do
 if [ "$(grep -l 'Built target DecoderAnalyserApp' g[012]/all2.log|wc -l)" -eq 3 ]; then break;fi
 sleep 2
done
sha256sum -c ids-resume.sha
python3 native_checks.py "$saved" ra > verify/ra.audit 2>&1 || { tail -9 verify/ra.audit;exit 1; }
echo "all RA passed";date -u
sync -f .
for i in {1..360};do if [ "$(find tests -maxdepth 2 -path '*_lb/sha256.txt'|wc -l)" -eq 4 ];then break;fi;sleep 2;done
python3 native_checks.py "$saved" lb > verify/lb.audit 2>&1 || { tail -10 verify/lb.audit;exit 1; }
echo "all LB passed";date -u;sync -f .
