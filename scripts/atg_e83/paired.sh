#!/bin/bash
# Fixed scopes and no implicit encoding. All timed decodes validate SPS, mode, SIMD and hashes.
set -eu
t=$(cd "$(dirname "$0")" && pwd)
streams=$1
out=$2
anchor=$3
ref=$4
fast=$5
cpu=$6
taskset -c "$cpu" python3 "$t/bench.py" "$streams" "$out/main" main 8 \
  "Current:0:$anchor" "E41:1:$anchor" "E82:3:$anchor" "JCurrent:0:$fast" \
  "F:5:$ref" "L:6:$ref" "JF:5:$fast" "JL:6:$fast"
taskset -c "$cpu" python3 "$t/bench.py" "$streams" "$out/history" history 4 \
  "Current:0:$anchor" "E82:3:$anchor" "JF:5:$fast" "JL:6:$fast"
