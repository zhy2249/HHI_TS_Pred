#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
ulimit -c 0
ulimit -v 2450000
for j in $(seq 1 480);do
 if test -s metadata/release.json && test -s tables/points.csv;then break;fi
 if grep -qs Traceback log/build2 log/refresh log/price2;then exit 3;fi
 sleep 3
done
test -s metadata/release.json && test -s tables/points.csv || exit 5
python3 -u lab/native.py >log/native2 2>&1 &
a=$!
python3 -u lab/measure.py probe >log/probe 2>&1 &
b=$!
fail=0
wait $a||fail=1
wait $b||fail=1
tail -n 6 log/native2 log/probe|cut -c1-175
test $fail = 0
python3 -u lab/measure.py time >log/clock 2>&1||{ tail -13 log/clock |cut -c1-170; exit 4; }
tail -3 log/clock
