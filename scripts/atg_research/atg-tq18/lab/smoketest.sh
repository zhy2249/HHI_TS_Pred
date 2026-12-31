#!/bin/bash
set -eu
cd "$(dirname "$0")"
mkdir -p ../data ../tables
for v in Current B0 D0 off;do
  python3 smoke.py "$v" AI 27 a
  if [ "$v" != Current ];then python3 check.py "$v" ;fi
done
python3 proof.py
