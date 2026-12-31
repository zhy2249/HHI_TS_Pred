#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
for i in $(seq 1 300); do
  if test -f tables/prefix.csv && test -f tables/native.csv && test "$(wc -l <tables/prefix.csv)" -eq 577 && test "$(wc -l <tables/native.csv)" -eq 9; then
    date -u >log/clock
    python3 -B lab/verify_streams.py clock >>log/clock 2>&1 || { tail -12 log/clock |cut -c1-181;exit 1; }
    tail -4 log/clock;sync -f .
    exit
  fi
  if grep -q Traceback log/native log/prefix; then tail -6 log/native|cut -c1-165;tail -6 log/prefix|cut -c1-165;exit 1;fi
  sleep 2
done
exit 1
