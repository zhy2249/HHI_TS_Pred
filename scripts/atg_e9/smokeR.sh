#!/bin/bash
set -euo pipefail
source runs/atg_e9_20261217/env.sh
ulimit -c 0
while systemctl --user is-active --quiet atg-e9-ref0; do sleep 4; done
test "$(grep -c 'Built target' "$r/ref0.log")" -ge 12
mkdir -p "$r/versions/R0"
for app in DecoderApp EncoderApp DecoderAnalyserApp;do
 if [ -f "$r/versions/R0/$app" ];then cmp "$r/versions/R0/$app" "bin/release/$app";else cp -p "bin/release/$app" "$r/versions/R0/$app";fi
done
sync -f "$r"
exe="$r/versions/R0"
python3 -u "$t/check_native.py" batch R0 "$exe/DecoderApp" 1 main 2
key=lowdelay_BasketballPass_s96_f2_q37
if ! test -f "$r/smoke/$key/verified.json";then
 python3 -u "$t/check_native.py" encode "$r/smoke/$key" "$exe" 1 "$key"
fi
sync -f "$r"
key=lowdelay_RaceHorsesC_s224_f3_q37
if ! test -f "$r/smoke/$key/verified.json";then
 python3 -u "$t/check_native.py" encode "$r/smoke/$key" "$exe" 1 "$key" "$r/R0/$key/stream.bin"
fi
sync -f "$r"
echo 'smoke finished'

