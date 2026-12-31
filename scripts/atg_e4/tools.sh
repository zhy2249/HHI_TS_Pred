#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
src=scripts/atg_e4
out=${1:-runs/atg_e4_20261214}
mkdir -p "$out"/{fit,retention,why}
for p in emit fit memory retention compact decompose screen suffix tail prefix; do
  g++ -std=c++17 -O3 -Wall -Wextra -Werror -Isource/Lib/CommonLib "$src/$p.cpp" -o "$out/$p.exe"
done
cp "$out/emit.exe" "$out/emit"
cp "$out/suffix.exe" "$out/suffix"
mkdir -p "$out/e42"
cp "$out/tail.exe" "$out/e42/tail"
cp "$src/freeze/split.txt" "$out/split.txt"
python3 -B "$src/pack.py" "$src/freeze" source/Lib/CommonLib/AtgE4Table.inc --check
"$out/memory.exe" "$src/freeze" 12000000 | tee "$out/memory12.log"
