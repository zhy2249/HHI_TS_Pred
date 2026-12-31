#!/bin/bash
set -eu
cd "$(dirname "$0")"
mkdir -p ../{data,logs,tables}
for m in Current B0 D0; do python3 runner.py AI "$m" ;done
python3 results.py
python3 long.py run
python3 results.py strict
python3 bench.py
python3 variability.py strict
