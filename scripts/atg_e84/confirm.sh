#!/bin/bash
# Confirmation on the complete QP grid, without any shared kernels.
set -euo pipefail
t=$(cd "$(dirname "$0")" && pwd)
test ! -e "$2"
taskset -c "$6" python3 "$t/measure.py" time "$1" "$2/all32" "$3" "$4" "$5" all32 4 joint
python3 "$t/summary.py" "$2" "$2" all32
if [[ $# -eq 7 ]]; then
  taskset -c "$6" python3 "$t/measure.py" time "$1" "$2/main" "$3" "$4" "$5" main 5 "solo=$7"
  python3 "$t/summary.py" "$2" "$2" main
fi
