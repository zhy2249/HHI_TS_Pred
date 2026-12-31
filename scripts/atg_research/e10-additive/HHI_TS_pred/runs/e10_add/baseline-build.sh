#!/bin/bash
set -euo pipefail
for v in g0 g1 g2;do
 (
  bash build.sh "$v" 2
  sync -f "$v"
  cmake --build "$v"/build -j2 > "$v"/all.log 2>&1
  sync -f "$v"
 ) &
done
wait
for v in g0 g1 g2;do test -x "$v"/bin/release/DecoderAnalyserApp && tail -1 "$v"/all.log;done
