#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/.."
while ! test -s tables/native.csv;do
 if grep -q Traceback log/native;then tail -8 log/native|cut -c1-194;exit 1;fi
 sleep 3
done
python3 -B lab/measure.py >log/timer 2>&1 || { tail -10 log/timer |cut -c1-169;exit 1; }
tail -5 log/timer
