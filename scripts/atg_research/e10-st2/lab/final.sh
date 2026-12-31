#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
ulimit -v 1400000
test "$(wc -l < ../tables/clock.csv)" -eq 4001
python3 -B analyse2.py clock matrix
python3 -B jitter.py
python3 -B validate2.py guards
python3 -B verify2.py
python3 -B book2.py
python3 -B dash.py
python3 -B out2.py --final
python3 -B package2.py code final
python3 -B validate2.py
python3 -B safe_docs.py
sha256sum ../{ST2.html,ST2-results.xlsx,ST2-package.zip,source.zip}

