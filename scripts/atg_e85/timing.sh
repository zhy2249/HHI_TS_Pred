#!/bin/bash
# Arguments: streams, result directory, original Current, E8.3-F,
# E8.4 F2, E8.5 CP1, logical CPU and optionally a single cohort to measure.
set -euo pipefail
t=$(cd "$(dirname "$0")" && pwd)
mkdir -p "$2"
for s in main history hold; do
  if [[ -n "${8:-}" && "$8" != "$s" ]]; then continue; fi
  methods=("Current:0:$3" "F2:5:$5" "E85-B:7:$6" "E85-H:8:$6")
  if [[ $s != hold ]]; then methods+=("SelfCurrent:0:$6"); fi
  if [[ $s = main ]]; then methods+=("E4.1:1:$3" "E8.2:3:$3" "J1:5:$4"); fi
  taskset -c "$7" python3 "$t/time85.py" run "$1" "$2/$s" "$s" "${#methods[@]}" "${methods[@]}"
  python3 "$t/summary.py" "$2/$s" "$2/$s"
  sync -f "$2/$s"
done
