#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
while ! grep -q '100%.*Built target' log/finalbuild; do
 if grep -q -i 'error:' log/finalbuild; then exit 1;fi
 sleep 4
done
sleep 1
for f in EncoderApp DecoderApp DecoderAnalyserApp;do test -x HHI/bin/release/$f;done
python3 lab/verify_native.py >log/native 2>&1 &
p=$!
python3 lab/verify_streams.py pilot >log/prefix 2>&1
wait "$p"
date -u
sync -f .
python3 lab/verify_streams.py clock >log/clock 2>&1
python3 lab/aggregate.py
python3 lab/proof.py
sync -f .
