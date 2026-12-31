#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
ulimit -c 0
ulimit -v 1350000
while ! test -s tables/open_points.csv;do
 if grep -q Traceback log/complete || { test -s log/price2 && grep -q Traceback log/price2; };then exit 2;fi;sleep 5
done
python3 -u lab/open_verify.py >log/osha 2>&1
while ! test -s log/pilots_ok || ! test -s tables/verified.csv;do
 if grep -q Traceback log/resume || { test -s log/native_open && grep -q Traceback log/native_open; };then exit 3;fi;sleep 5
done
python3 -u lab/clock.py >log/time 2>&1|| { tail -12 log/time|cut -c1-188;exit 1; }
tail -3 log/time
