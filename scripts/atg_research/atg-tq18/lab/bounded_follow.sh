#!/bin/bash
set -eu
cd "$(dirname "$0")"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -u bounded_follow.py >>../logs/follow 2>&1 || { tail -12 ../logs/follow;exit 1; }
tail -3 ../logs/follow
