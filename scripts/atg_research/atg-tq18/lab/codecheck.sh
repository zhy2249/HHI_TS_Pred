#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
mkdir -p tables
echo 'mode,parities,summaries,trials,valid,newBasis,bankBytes,edgeBytes,colBytes,prefixBytes,poolBytes,summaryBytes,matricesBytes' > tables/codecheck.csv
for mode in B0 D0;do
 r=compile/$mode
 c="$r/source/Lib/CommonLib"
 c++ -std=c++17 -O1 -DNDEBUG -DTARGET_SIMD_X86 -msse4.1 -DENABLE_CABAC_DUMP=0 -DENABLE_TRACING=0 -I"$c" -I"$c/x86" -I"$c/.." -I"$c/../libmd5" -I"$r/thirdparty/sadl" -I"$r/thirdparty" lab/codecheck.cpp "$r/lib/release/libCommonLib.a" -lpthread -o "$r/codecheck"
 "$r/codecheck" >>tables/codecheck.csv
done
cat tables/codecheck.csv
