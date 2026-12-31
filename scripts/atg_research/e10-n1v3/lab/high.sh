#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
ulimit -c 0
ulimit -v 3550000
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=2 MALLOC_ARENA_MAX=2
pids=()
for j in 0 1 2 3;do
 /usr/bin/time -v -o log/peakH$j taskset -c "$((j*3)),$((j*3+1))" python3 -u lab/train.py $j >log/H$j 2>&1 &
 pids+=($!)
done
rc=0
for i in "${pids[@]}";do wait "$i"||rc=1;done
tail -n 3 log/H?
exit $rc
