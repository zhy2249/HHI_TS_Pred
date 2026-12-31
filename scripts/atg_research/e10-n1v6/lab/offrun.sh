#!/bin/bash
set -eu
for t in $(seq 1 360);do
 if test -s plain/initial.time;then break;fi
 sleep 2
done
test -s plain/initial.time
cd off
HHI_JOBS=2 taskset -c 0,2 make -j >../log/offR 2>&1 || { tail -8 ../log/offR;exit 1; }
touch ../off.ready
sync -f ./bin
