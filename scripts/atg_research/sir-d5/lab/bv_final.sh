#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
python3 lab/bv_choose.py eval
sync -d meta/bv_eval.list
obsbuild/guard
sync -d tables/bv_guard.csv
obsbuild/score -1
python3 lab/bv_rollup.py
sync -d tables/bv_*.csv
