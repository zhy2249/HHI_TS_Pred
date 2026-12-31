#!/bin/bash
set -euo pipefail
k=$(cd "$(dirname "$0")" && pwd)
# 10 and 11 are measurement-script selectors for shared initialization ON plus E8.2 OFF/ON.
taskset -c "$4" python3 "$k/bench.py" "$1" "$2" "$5" "$6" \
  current:0:1:"$3" original:3:0:"$3" sameCurrent:0:11:"$3" sameOriginal:3:10:"$3" candidate:3:11:"$3" s2:3:1:"$3"
