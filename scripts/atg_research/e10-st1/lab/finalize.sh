#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
ulimit -v 990000
test -s ../tables/builds.csv && test -s ../tables/access.csv && test -s ../tables/guards.csv
test "$(wc -l < ../tables/clock_rounds.csv)" -eq 1601
python3 -B verify.py
python3 -B docs_st.py --final
python3 -B st_book.py
python3 -B stage.py final
python3 -B packcheck.py
sha256sum ../{source.zip,ST1-results.xlsx,ST1-package.zip}

