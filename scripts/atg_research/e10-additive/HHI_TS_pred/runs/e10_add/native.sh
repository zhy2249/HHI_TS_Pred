#!/usr/bin/env bash
set -euo pipefail
ulimit -c 0
v=$1
cfg=$2
r=$PWD
b=$r/$v/bin/release
if [ "$v" = anchor ]; then b=/home/zhy/HHI/HHI_TS_pred/build/retrained-cabac-20261211-verified/reference-bin; fi
t=$r/tests/${v}_$cfg
mkdir -p "$t"
for i in {1..480};do if [ -x "$b/EncoderApp" ];then break;fi;sleep 1;done
case $cfg in
probe) pa=(-c cfg/encoder_lowdelay_nx2High.cfg -c cfg/per-sequence/RaceHorsesC.cfg -i "$HOME/videos/classC/RaceHorses_832x480_30.yuv" -fs 224 -f 3 -q 37);;
ra) pa=(-c cfg/encoder_randomaccess_nx2High.cfg -c cfg/per-sequence/RaceHorsesC.cfg -i "$r/tests/race128.yuv" -wdt 128 -hgt 128 -f 41 -q 37);;
small) pa=(-c cfg/encoder_lowdelay_nx2High.cfg -c cfg/per-sequence/RaceHorsesC.cfg -i "$r/tests/race128.yuv" -wdt 128 -hgt 128 -f 9 -q 37);;
lb) pa=(-c cfg/encoder_lowdelay_nx2High.cfg -c cfg/per-sequence/BasketballDrive.cfg -i "$HOME/videos/classB/BasketballDrive_1920x1080_50.yuv" -f 2 -q 37);;
*) exit 1;;
esac
cd "$r"/"$v"
printf '%q ' "$b"/EncoderApp "${pa[@]}" --SEIDecodedPictureHash=1 --PrintHexPSNR=1 --OutputBitDepth=10 -b "$t/v.bin" -o "$t/enc.yuv" > "$t/args"
"$b"/EncoderApp "${pa[@]}" --SEIDecodedPictureHash=1 --PrintHexPSNR=1 --OutputBitDepth=10 -b "$t/v.bin" -o "$t/enc.yuv" >"$t/enc.log" 2>&1 || { tail -20 "$t/enc.log";exit 1; }
for i in {1..480}; do if [ -x "$b/DecoderApp" ];then break;fi;sleep 1;done
"$b"/DecoderApp -b "$t/v.bin" -o "$t/dec.yuv" --OutputBitDepth=10 --SEIDecodedPictureHash=1 --UpscaledOutput=2 >"$t/dec.log" 2>&1 || { tail -20 "$t/dec.log";exit 1; }
cd "$t"
cmp enc.yuv dec.yuv
sha256sum v.bin enc.yuv dec.yuv > sha256.txt
wc -c v.bin enc.yuv; tail -3 dec.log;cat sha256.txt
