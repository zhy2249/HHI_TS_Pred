#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
ulimit -v 1900000
cmake --build HHI/build -j3 --target DecoderApp EncoderApp > logs/st2.build 2>&1 || { grep -E 'error:|Error ' logs/st2.build|head -10 |cut -c104-256;exit 1; }
date -u
