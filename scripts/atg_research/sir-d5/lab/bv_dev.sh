#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
for i in 1 2 3 4;do
  if [ -s "tables/bv_pre$i.csv" ];then continue;fi
  for turn in $(seq 1 320);do
    if [ -s "bvi/$i"_0.adam ] && [ -s "bvi/$i"_1.adam ];then break;fi
    sleep 2
  done
  test -s "bvi/$i"_0.adam && test -s "bvi/$i"_1.adam || exit 1
  obsbuild/score "$i"
done
python3 lab/bv_choose.py dev
sync -d meta/bv_choice.txt tables/bv_scales.csv
obsbuild/score 0
python3 lab/bv_choose.py freeze
sync -d tables/bv_selection.csv meta/bv_freeze.json
