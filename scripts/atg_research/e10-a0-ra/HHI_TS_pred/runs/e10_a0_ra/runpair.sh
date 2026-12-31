#!/bin/bash
set -eu
v=$1
bash runFinal.sh "$v" lb > "$v/fullb.log" 2>&1 & a=$!
bash runFinal.sh "$v" ra > "$v/short.log" 2>&1 & b=$!
wait $b || { tail -5 "$v/short.log";wait "$a";exit 1; }
if [ "$v" = final1 ] || [ "$v" = final3 ];then bash runFinal.sh "$v" small > "$v/lb9.log" 2>&1;fi
wait $a || { tail -5 "$v/fullb.log";exit 1; }
