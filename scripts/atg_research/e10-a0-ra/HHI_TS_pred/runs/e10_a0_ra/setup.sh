#!/usr/bin/env bash
set -eu
v=$1
a=$(echo ~/.codex/worktrees/atg-e10/HHI_TS_pred/runs/atg_e10_*/versions/A0/HHI)
mkdir -p "$v"
if [ ! -d "$v"/source ]; then cp -a "${v%?}3/source" "$v/";fi
cp -r "$a"/{CMakeLists.txt,cmake,scripts,thirdparty,tests,models,Makefile,CMakePresets.json,cfg,COPYING} "$v"
sed -i "s/^#define JVET_BJUT_ATG_E10 3$/#define JVET_BJUT_ATG_E10 ${v: -1}/" "$v"/source/Lib/CommonLib/TypeDef.h
cmake -S "$v" -B "$v/build" -DCMAKE_BUILD_TYPE=Release -DNX2_ENABLE_LINK_TIME_OPT=OFF > "$v/setup.log" 2>&1
