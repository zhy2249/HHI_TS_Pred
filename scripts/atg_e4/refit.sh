#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
src=scripts/atg_e4
out=${1:-runs/atg_e4_20261214}
test -d "$out/windows"
python3 -B "$src/ctxmap.py" build/atg_e4-on "$out"
"$out/fit.exe" "$out" "$out/fit" | tee "$out/fit.log"
for k in 0 1 2 3; do cmp "$out/fit/table$k.txt" "$src/freeze/table$k.txt"; done
for model in static value context full; do
  mkdir -p "$out/why/$model"
  "$out/fit.exe" "$out" "$out/why/$model" "$model" > "$out/why/$model.log"
done
"$out/decompose.exe" "$out" "$out/why"
"$out/retention.exe" "$out" "$out/retention"
python3 -B "$src/policy.py" "$out/retention"
"$out/retention.exe" "$out" "$out/retention" "$out/retention/policies"
"$out/compact.exe" "$out" "$out/retention"
python3 -B "$src/evidence.py" --run "$out" --dest "$out/theory-data"
