#!/bin/bash
set -euo pipefail
source runs/atg_e9_20261217/env.sh
exec 7>"$r/QA/S8/qa.lock"
flock -n 7
cd "$r/QA/S8/HHI";unset PYTHONPATH
sha256sum -c --quiet PACKAGE-SHA256SUMS
sha256sum -c --quiet E9-SHA256SUMS
if [ -d build ];then
  d="$r/QA/S8/boot-$(cut -c1-8 /proc/sys/kernel/random/boot_id)"
  mkdir -p "$d"
  find build -name '*.o' -type f | while read -r g;do
    if ! readelf -WS "$g" 2>/dev/null|grep -E 'SYMTAB' >/dev/null;then
      mkdir -p "$d/$(dirname "$g")"; mv "$g" "$d/$g"
    fi
  done
fi
make -j
python3 scripts/atg_e9/verify_s8.py
cd "$r/QA/S8/HHI"
key=lowdelay_MarketPlace_s160_f3_q37
mkdir -p ../smoke
for mode in Current E85-M s2_med s3_synth s3_rich s8_joint s8_fused s8_fused_hi s8_leaf; do
  bin/release/DecoderApp -b "../E9-S8-streams/$key/$mode.bin" -o "../smoke/$mode.yuv" > "../smoke/$mode.log" 2>&1
  test "$(grep -ac '(OK)' "../smoke/$mode.log")" -eq 3
  cmp "../smoke/$mode.yuv" ../smoke/Current.yuv
done
bin/release/DecoderAnalyserApp -b "../E9-S8-streams/$key/s8_fused_hi.bin" -o ../smoke/analysis.yuv > ../smoke/analysis.log 2>&1
test "$(grep -ac '(OK)' ../smoke/analysis.log)" -eq 3
cmp ../smoke/analysis.yuv ../smoke/Current.yuv
sha256sum bin/release/* ../smoke/*.yuv > ../proof.txt
date -u
sync -f .
