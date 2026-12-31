#!/bin/bash
set -euo pipefail
dir=$1
switch=$2
jobs=$3
[[ "$switch" == 0 || "$switch" == 1 ]] || exit 2
cmake -S . -B "$dir" -DCMAKE_BUILD_TYPE=Release -DNX2_TOPLEVEL_OUTPUT_DIRS=OFF \
  -DNX2_ENABLE_LINK_TIME_OPT=OFF -DCMAKE_EXPORT_COMPILE_COMMANDS=ON \
  "-DCMAKE_CXX_FLAGS=-DJVET_BJUT_ATG_E81=3 -DJVET_BJUT_ATG_E82=$switch"
cmake --build "$dir" --target DecoderApp EncoderApp -j "$jobs"
sha256sum "$dir"/bin/{EncoderApp,DecoderApp}
