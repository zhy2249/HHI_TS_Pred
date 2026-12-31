#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
name=$1; mode=$2; cores=$3
base=$PWD
mkdir -p "compile/$name"
cp -a HHI/{cfg,cmake,thirdparty,models,CMakeLists.txt,CMakePresets.json,COPYING,README.md,Makefile,source} "compile/$name/"
cd "compile/$name"
sed -i "s/^#define JVET_BJUT_TQ18 0$/#define JVET_BJUT_TQ18 $mode/" source/Lib/CommonLib/TypeDef.h
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release -DNX2_ENABLE_LINK_TIME_OPT=OFF >"$base/logs/$name.cfg" 2>&1
cmake --build build --target EncoderApp DecoderApp -j "$cores" > "$base/logs/$name.build" 2>&1 || { grep -E 'error:|Error ' "$base/logs/$name.build"|head -12;exit 1; }
mkdir -p "$base/apps/$name"
cp bin/release/{EncoderApp,DecoderApp} "$base/apps/$name/"
sha256sum "$base/apps/$name/"*App;date -u
