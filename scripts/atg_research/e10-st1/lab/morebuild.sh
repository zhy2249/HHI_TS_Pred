#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
ulimit -v 1700000
for f in HHI/bin/release/{EncoderApp,DecoderApp};do test -x "$f";done
cd lab
until [ "$(grep -c ' Decoder ' ../logs/alt.dec)" = 20 ];do if grep 'error:' ../logs/alt.dec;then exit 2;fi;sleep 2;done
python3 -B -u build_alts.py Encoder > ../logs/alt.enc 2>&1
cd ..
for mode in off clean-H;do
 dst=builds/$mode
 mkdir -p "$dst"
 cp -a HHI/{source,cfg,models,thirdparty,cmake,CMakeLists.txt,CMakePresets.json,COPYING,README.md,Makefile,tests} "$dst/"
 cp -a Collector/scripts "$dst/"
 if [ "$mode" = off ];then sed -i 's/^#define JVET_BJUT_ATG_E10_ST1 1$/#define JVET_BJUT_ATG_E10_ST1 0/' "$dst/source/Lib/CommonLib/TypeDef.h";fi
 echo "$mode" "$(date -u)" >>logs/fullbuilds
 HHI_JOBS=2 make -C "$dst" -j > "logs/$mode.full" 2>&1 || { grep -E 'error:|CMake Error|Error [12]' "logs/$mode.full"|head -9|cut -c1-215;exit 1; }
 mkdir -p "bin/$mode"
 cp "$dst"/bin/release/{EncoderApp,DecoderApp,DecoderAnalyserApp} "bin/$mode/"
 echo "$mode" "$(date -u)" "done" >>logs/fullbuilds
done
