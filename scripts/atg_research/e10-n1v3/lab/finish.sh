#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
export PYTHONDONTWRITEBYTECODE=1
python3 lab/stats.py clock >log/stats
python3 lab/coverage.py all
python3 lab/query.py
python3 lab/verify.py
python3 lab/results.py
python3 lab/pdf.py
(cd report && python3 peek.py ../release/N1.pdf 1 2 7)
python3 lab/book.py
python3 lab/html.py
python3 lab/kit.py >log/finalkit
tail -4 log/finalkit
cd release
sha256sum N1*.zip N1.html N1.xlsx N1.pdf >SHA256SUMS
sha256sum -c SHA256SUMS
