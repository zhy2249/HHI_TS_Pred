#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
ulimit -c 0
ulimit -v 3800000
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 MKL_NUM_THREADS=1 MALLOC_ARENA_MAX=2
python3 -B lab/train.py setup
pids=()
for j in 0 1 2;do
 /usr/bin/time -v -o log/peakH$j taskset -c "$((j*4)),$((j*4+2))" python3 -Bu lab/train.py $j >log/H$j 2>&1 &
 pids+=($!)
done
rc=0
for i in "${pids[@]}"; do wait "$i"||rc=1;done
tail -n 2 log/H?
exit $rc
