#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
ulimit -c 0
ulimit -v 2450000
for i in $(seq 1 720);do
 test ! -s metadata/replay.json || break
 if grep -qs Traceback log/buildout; then exit 2;fi
 sleep 3
done
test -s metadata/replay.json
python3 -u lab/price.py >log/price 2>&1 || { tail -13 log/price|cut -c1-214;exit 3; }
for i in $(seq 1 720);do
 test ! -s metadata/release.json || break
 if grep -qs Traceback log/buildout;then exit 4;fi
 sleep 3
done
test -s metadata/release.json
python3 -u lab/native.py >log/pilots 2>&1 &
a=$!
python3 -u lab/measure.py probe >log/probe 2>&1 &
b=$!
fail=0
wait $a || fail=1
wait $b || fail=1
tail -n 5 log/pilots log/probe|cut -c1-180
test $fail = 0
python3 -u lab/measure.py time >log/clock 2>&1 || { tail -14 log/clock|cut -c1-170;exit 5; }
tail -2 log/clock
