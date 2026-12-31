#!/bin/bash
# Input: five original EncoderApp outputs for each of the eight main points.
set -euo pipefail
r=$1
decoder=$2
t=scripts/atg_e83
c=source/Lib/CommonLib
mkdir -p "$r"
cp scripts/atg_e81/{base,selected,e41,current}.tbl "$r"/
cp "$t"/{plainwide,sparse83}.tbl "$r"/
python3 "$t/freeze.py" "$r"
bash "$t/disabled.sh" "$r/off" 4
python3 "$t/probe83.py" "$r/off" "$r/probe"
python3 "$t/gather.py" "$r" . main
g++ -O3 -std=c++17 -I"$c" "$t/replay.cpp" -o "$r/replay"
"$r/replay" "$r" main main current +e41 +selected +2_plainwide +2_sparse83
python3 "$t/mark.py" "$r" main main "$decoder" 1 3 5 6
python3 "$t/rd.py" "$r" "$r/tables" "$decoder" native replay
g++ -O3 -std=c++17 -DJVET_BJUT_ATG_E83=1 -I"$c" "$t/parity.cpp" lib/release/libCommonLib.a -o "$r/parity"
"$r/parity" "$r" main > "$r/tables/parity.csv"

