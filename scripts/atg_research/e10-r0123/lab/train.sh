#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
export PYTHONPATH="$LIBPY" MPLCONFIGDIR="$PWD/log/mpl" OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 MALLOC_ARENA_MAX=2 PYTHONDONTWRITEBYTECODE=1
ulimit -v 6300000
ulimit -c 0
for bank in 3 4 5 8 9 10 2 11 12 13 6 7 0 1; do
 if [ -s study/"$bank"/freeze.json ];then continue;fi
 /usr/bin/time -v -o log/peak"$bank" python3 -u lab/learn.py "$bank"
done
