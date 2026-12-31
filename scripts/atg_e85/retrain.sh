#!/bin/bash
# Invoke from the engineering project root, using only the 13 earlier fit windows.
set -euo pipefail
t=scripts/atg_e85
test ! -e "$2"
mkdir -p "$2"
ln -s "$(realpath "$1/data")" "$2/data"
cp "$t/fit.txt" "$2/fit.txt"
export OMP_NUM_THREADS=${3:-1}
for choice in learn splitfit fused; do
  g++ -O3 -std=gnu++17 -fopenmp -Isource/Lib/CommonLib "$t/$choice.cpp" -o "$2/$choice"
  "$2/$choice" "$2"
done
for table in factors.txt binary.txt logits.txt; do
  cmp "$2/$table" "$t/$table"
  sha256sum "$2/$table"
done
python3 "$t/build_law.py" "$2/factors.txt" "$t/final.spec" "$2/Atg85.h"
cmp "$2/Atg85.h" source/Lib/CommonLib/Atg85.h
echo 'training and header generation match'
