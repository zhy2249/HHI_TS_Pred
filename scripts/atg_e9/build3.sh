#!/bin/bash
set -euo pipefail
source runs/atg_e9_20261217/env.sh
exec 7>"$r/lock3"
flock -n 7
test -e "$r/freeze3.json"
python3 "$t/freeze.py" S3
make -j HHI_JOBS=3
python3 "$t/freeze.py" S3 bins
sync -f "$r"
date -u
