#!/usr/bin/env bash
set -eu
test -e "$1/build/Makefile" || bash setup.sh "$1"
cmake --build "$1/build" -j "${2:-5}" --target EncoderApp DecoderApp > "$1/build.log" 2>&1 || { tail -30 "$1/build.log"; exit 1; }
find "$1/bin" -name '*App*'
