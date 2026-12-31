#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
base=$PWD
mkdir -p logs tables data
jobs=${JOBS:-3}
if [ $# -eq 0 ];then set -- Current B0 D0 off;fi
for name in "$@";do
  case "$name" in
    Current|B0|D0|off) ;;
    *) echo "Use Current B0 D0 off" >&2;exit 2;;
  esac
  path="compile/$name"
  if [ -e "$path" ];then echo "Keep existing $path. Use a new copy to rebuild." >&2;exit 3;fi
  mkdir -p "$path" "apps/$name"
  cp -a HHI/{cfg,cmake,thirdparty,models,CMakeLists.txt,CMakePresets.json,COPYING,README.md,Makefile,source} "$path/"
  (
    cd "$path"
    sha256sum -c --quiet "$base/TQ18.sha256"
    if [ "$name" = Current ];then
      patch --batch -s -R -p1 < "$base/TQ18-vs-Current.patch"
      sha256sum -c --quiet "$base/Current.sha256"
    elif [ "$name" = B0 ];then
      patch --batch -s -N -p1 < "$base/TQ18-B0-original.patch"
      sha256sum -c --quiet "$base/B0.sha256"
    elif [ "$name" = D0 ];then
      sed -i 's/^#define JVET_BJUT_TQ18 0$/#define JVET_BJUT_TQ18 2/' source/Lib/CommonLib/TypeDef.h
    fi
    cmake -S . -B build -DCMAKE_BUILD_TYPE=Release -DNX2_ENABLE_LINK_TIME_OPT=OFF
    make -C build -j"$jobs"
    cp bin/release/{EncoderApp,DecoderApp} "$base/apps/$name/"
    sha256sum "$base/apps/$name/"*App
  )
done
