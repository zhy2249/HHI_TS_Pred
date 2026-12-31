#!/bin/bash
set -euo pipefail
# Arguments: archive of inputs, new result directory, original Current,
# original F, F2, logical CPU. Never invokes an encoder.
t=$(cd "$(dirname "$0")" && pwd)
test ! -e "$2"
mkdir -p "$2"
for test in main history extra
do
  rounds=4
  group=main
  if [[ $test = main ]]; then rounds=6; group=control; fi
  taskset -c "$6" python3 "$t/measure.py" time "$1" "$2/$test" "$3" "$4" "$5" "$test" "$rounds" "$group"
done
