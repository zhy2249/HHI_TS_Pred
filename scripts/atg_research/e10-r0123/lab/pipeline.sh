#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
ulimit -c 0
ulimit -v 1870000
while ! test -s metadata/release.json;do if grep -q Traceback log/complete ;then exit 2;fi;sleep 4;done
python3 -u lab/open_price.py > log/price2 2>&1
python3 -u lab/metrics.py > log/all.summary 2>&1
python3 -u lab/native.py open > log/native_open 2>&1
date -u >log/pilots_ok

