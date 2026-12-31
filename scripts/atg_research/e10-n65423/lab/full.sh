#!/bin/bash
set -eu
ulimit -v 2800000
ulimit -c 0
cd "$(dirname "$0")/.."
while [ ! -f metadata/freeze.json ];do sleep 3;done
(cd HHI; HHI_JOBS=2 /usr/bin/time -v make -j) >log/finalbuild 2>&1
cp HHI/bin/release/{DecoderApp,DecoderAnalyserApp,EncoderApp} bin/
python3 -u lab/variants.py link >log/link 2>&1
ulimit -v 1780000
python3 -u lab/native.py >log/native 2>&1
tail -4 log/native
