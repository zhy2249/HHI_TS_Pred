#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
mode=${1:-4}
case $mode in
4) dir=build/atg_e4-on ;;
5) dir=build/atg_e42-on ;;
0) dir=build/atg_e4-off ;;
*) exit 2 ;;
esac
cmake -S . -B "$dir" -G "Unix Makefiles" -DCMAKE_BUILD_TYPE=Release \
  -DNX2_TOPLEVEL_OUTPUT_DIRS=OFF -DNX2_ENABLE_LINK_TIME_OPT=OFF \
  -DCMAKE_EXPORT_COMPILE_COMMANDS=ON -DCMAKE_CXX_FLAGS="-DJVET_BJUT_ATG_E4=$mode"
cmake --build "$dir" -j "${JOBS:-3}" --target EncoderApp DecoderApp
