#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
build_dir=../tools
mkdir -p "$build_dir"
cmd=("${CXX:-g++}" -O3 -std=c++17 -DCM_TRAINER=1 -DCM_SCHEMA=0xcec66db0c6160b71ULL)
"${cmd[@]}" -c Model.cpp -o "$build_dir/Model.o"
"${cmd[@]}" compress.cpp -o "$build_dir/compress"
"${cmd[@]}" struct_train.cpp Trace.cpp "$build_dir/Model.o" -o "$build_dir/struct_train"
"${cmd[@]}" -fno-math-errno replay_ma.cpp "$build_dir/Model.o" -o "$build_dir/replay_ma"
"${cmd[@]}" integer.cpp -o "$build_dir/integer"
