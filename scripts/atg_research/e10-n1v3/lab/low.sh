#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
ulimit -c 0
ulimit -v 1420000
g++ -IHHI/source/Lib/CommonLib -std=c++17 -O3 lab/lut.cpp -o bin/trainlut
g++ -IHHI/source/Lib/CommonLib -std=c++17 -O3 lab/lut_dense.cpp -o bin/train_dense
pids=()
for j in 0 1 2 3;do
 python3 -u lab/low.py "$j" >log/L$j 2>&1 &
 pids+=($!)
 python3 -u lab/dense.py "$j" >log/D$j 2>&1 &
 pids+=($!)
done
rc=0
for i in "${pids[@]}";do wait "$i"||rc=1;done
tail -n 1 log/L? log/D?
exit $rc
