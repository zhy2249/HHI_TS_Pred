#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
ulimit -v 1430000
test "$(wc -l < ../tables/timing.csv)" -eq 4609
python3 -B clocks.py
python3 -B verify_ma.py
python3 -B time_notes.py >../logs/overview
python3 -B book_ma.py
python3 -B dash_ma.py
python3 -B docs_ma.py --final
python3 -B pack_ma.py finish
python3 -B qa_ma.py
python3 -B docs_check.py
sha256sum ../{MA1.html,MA1-results.xlsx,MA1-package.zip,source.zip}

