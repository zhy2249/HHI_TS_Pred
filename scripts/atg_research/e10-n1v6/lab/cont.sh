#!/bin/bash
set -eu
ulimit -c 0
ulimit -v 5900000
export OMP_NUM_THREADS=3 MALLOC_ARENA_MAX=2
for j in $(seq 1 1200);do
 if grep -q 'ready two' log/grid3;then break;fi
 sleep 1
done
test -f models/b36_1.json
taskset -c 6,8,10 python3 -Bu lab/strict6.py 1 >log/strictB 2>&1 &
pid=$!
for j in $(seq 1 1200);do
 if grep -q 'completed main' log/maint;then break;fi
 sleep 1
done
test -f models/b28_1.json
r=0
taskset -c 0,2,4 python3 -Bu lab/strict6.py 0 >log/strictA 2>&1||r=1
wait "$pid"||r=1
tail -3 log/strictA;tail -3 log/strictB
exit "$r"
