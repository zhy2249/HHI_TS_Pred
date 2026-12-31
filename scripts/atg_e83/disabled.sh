#!/bin/bash
set -euo pipefail
dir=$1
cmake -S . -B "$dir" -DCMAKE_BUILD_TYPE=Release -DNX2_TOPLEVEL_OUTPUT_DIRS=OFF \
  -DNX2_ENABLE_LINK_TIME_OPT=OFF -DCMAKE_EXPORT_COMPILE_COMMANDS=ON \
  -DCMAKE_CXX_FLAGS=-DJVET_BJUT_ATG_E83=0
cmake --build "$dir" --target EncoderApp DecoderApp --parallel "$2"
sha256sum "$dir"/bin/{EncoderApp,DecoderApp}
