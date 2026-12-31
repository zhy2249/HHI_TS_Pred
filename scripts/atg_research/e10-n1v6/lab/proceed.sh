#!/bin/bash
set -eu
ulimit -c 0
ulimit -v 1700000
for j in $(seq 1 1020);do
 if test -s tables/points.csv && test -f off.ready && grep -q 'all built' log/restartBuild;then break;fi
 if grep -qE 'Traceback|AssertionError' log/restartBuild log/trainLow log/priceLow;then exit 3;fi
 sleep 4
done
test -s tables/points.csv
taskset -c 1 nice -n 18 python3 -Bu lab/bd6.py
python3 -Bu lab/time6.py probe
sync -f tables
for j in $(seq 1 880);do
 if test -s tables/native.csv && test -s tables/native_release.csv;then break;fi
 if grep -qE 'Traceback|AssertionError' log/nativeLow log/heldLow;then exit 4;fi
 sleep 4
done
test -s tables/native.csv && test -s tables/native_release.csv
python3 -Bu lab/time6.py time
