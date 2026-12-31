#!/bin/bash
set -euo pipefail
source runs/atg_e9_20261217/env.sh
exec 7>"$r/QA/S16/qa.lock"
flock -n 7
cd "$r/QA/S16/HHI";unset PYTHONPATH
sha256sum -c --quiet PACKAGE-SHA256SUMS
sha256sum -c --quiet E9-SHA256SUMS
if [ -d build ];then
  d="$r/QA/S16/boot-$(cut -c1-8 /proc/sys/kernel/random/boot_id)"
  mkdir -p "$d"
  find build -name '*.o' -type f | while read -r g;do
    if ! readelf -WS "$g" 2>/dev/null|grep -E 'SYMTAB' >/dev/null;then
      mkdir -p "$d/$(dirname "$g")"; mv "$g" "$d/$g"
    fi
  done
fi
diff -qr source ../source
make -j
python3 scripts/atg_e9/verify_s16.py
python3 scripts/atg_e9/check_law16.py source/Lib/CommonLib/Atg9Score.h > ../math.json
cmp ../math.json docs/experiments/results/atg_e9_20261217/part10/law16.json
cd "$r/QA/S16/HHI"
key=lowdelay_MarketPlace_s160_f3_q37
mkdir -p ../smoke
for mode in Current E85-M s13_high s14_merge s14_plain s14_peak s16_main s16_batch s16_light s16_expand s16_expandB; do
  bin/release/DecoderApp -b "../E9-S16-streams/$key/$mode.bin" -o "../smoke/$mode.yuv" > "../smoke/$mode.log" 2>&1
  test "$(grep -ac '(OK)' "../smoke/$mode.log")" -eq 3
  cmp "../smoke/$mode.yuv" ../smoke/Current.yuv
done
bin/release/DecoderAnalyserApp -b "../E9-S16-streams/$key/s16_expandB.bin" -o ../smoke/analysis.yuv > ../smoke/analysis.log 2>&1
test "$(grep -ac '(OK)' ../smoke/analysis.log)" -eq 3
cmp ../smoke/analysis.yuv ../smoke/Current.yuv
python3 scripts/atg_e9/redecode_s16.py --profile 35 --jobs 2
sha256sum bin/release/* ../smoke/*.yuv > ../proof.txt
date -u
sync -f .
