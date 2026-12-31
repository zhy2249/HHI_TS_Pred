#!/bin/bash
set -eu
v=$1
python3 setup.py "$v"
cd "$v"
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release -DNX2_ENABLE_LINK_TIME_OPT=OFF > setup.log 2>&1
cmake --build build --target EncoderApp DecoderApp -j "$2" > compile.log 2>&1 || { grep 'error:' compile.log |head -12; exit 1; }
echo "$v: built"
