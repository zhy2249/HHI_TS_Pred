#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
python3 lab/bv_index.py
obsbuild/train "$1" 4
sha256sum models/BV_[AD][1234].net
