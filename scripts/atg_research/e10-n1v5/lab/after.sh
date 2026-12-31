#!/bin/bash
set -eu
ulimit -c 0
ulimit -v 1700000
for j in $(seq 1 160);do
 if test "$(wc -l < tables/native.csv)" = 21;then break;fi
 if grep -q -E 'Traceback|Error:' log/deliver;then tail -8 log/deliver;exit 2;fi
 sleep 2
done
test "$(wc -l < tables/native.csv)" = 21
python3 -Bu lab/test5.py time
