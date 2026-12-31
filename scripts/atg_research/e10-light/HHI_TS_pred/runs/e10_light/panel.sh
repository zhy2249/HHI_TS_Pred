#!/bin/bash
set -eu
v=$1
mkdir -p tests
bash native.sh "$v" ra > "$v/ra.log" 2>&1 & p=$!
bash native.sh "$v" lb > "$v/lb.log" 2>&1 & q=$!
wait $p || { tail -8 "$v/ra.log";wait $q;exit 1; }
python3 seek.py "$v" > "$v/seek.log"
wait $q || { tail -8 "$v/lb.log";exit 1; }
