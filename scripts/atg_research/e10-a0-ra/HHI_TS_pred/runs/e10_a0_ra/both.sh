#!/usr/bin/env bash
set -euo pipefail
v=$1
bash test.sh "$v" ra & pp=$!
bash test.sh "$v" lb & qq=$!
wait $pp && wait $qq
