#!/bin/bash
set -euo pipefail
source runs/atg_e9_20261217/env.sh
ulimit -c 0
python3 "$t/freeze.py" S1 programs
sync -f "$r"
exe="$r/versions/S1"
for spec in full:2 med:3 lite:4;do
 n=`echo "$spec"|cut -d: -f1`
 v=`echo "$spec"|cut -d: -f2`
 python3 -u "$t/check_native.py" batch "s1_$n" "$exe/DecoderApp" "$v" main 2
done
sync -f "$r"
for stage in s1a r0a;do
 taskset -c 10 python3 -u "$t/clocks.py" "$stage"
 sync -f "$r"
done
echo timing-complete

