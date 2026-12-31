#!/bin/bash
set -eu
ulimit -c 0
ulimit -v 5800000
export OMP_NUM_THREADS=3 MALLOC_ARENA_MAX=2
for i in 101 102 104 108 116 119 123 127 129 130 115;do
 for g in 0 1; do
  if test -s work/${i}_${g}/ok.json;then continue;fi
  python3 -B lab/limit6.py wait
  python3 -Bu lab/strict6.py one "$i" "$g"
  sync -f metadata
  python3 -Bu -c "import sys;sys.path.insert(0,'lab');from learn6 import fit;fit($i,$g)"
  sync -f models
 done
done
