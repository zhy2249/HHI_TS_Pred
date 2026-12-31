#!/bin/bash
set -euo pipefail
# args: data, measurements, branch decoder, enabled decoder, CPU (logical), scope and repetitions
here=$(cd "$(dirname "$0")" && pwd)
taskset -c "$5" python3 "$here/bench.py" "$1" "$2" "$6" "$7" \
  current:0:-:"$3" original:3:-:"$3" sameCurrent:0:1:"$4" sameOriginal:3:0:"$4" candidate:3:1:"$4"
