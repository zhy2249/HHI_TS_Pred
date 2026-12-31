# E9-S13R1 可独立构建的研究快照

这是 E9.13 的冻结实现，默认选择 S10-18。运行 S13-22 请显式指定 `HHI_ATG_E9=22`。仅使用修订版 S13R1。使用 Linux x86-64、GCC 11.4、CMake 3.22、GNU Make 和 AVX2 进行过短窗验证。解压完整包后进入 HHI，运行以下命令。不要解压覆盖原始项目或以前的工作树。

```bash
set -euo pipefail
sha256sum -c --quiet PACKAGE-SHA256SUMS
sha256sum -c --quiet E9-SHA256SUMS
make -j
python3 scripts/atg_e9/verify_s13.py
```

可设置 `HHI_JOBS=3` 限制并行编译。`E9-SHA256SUMS` 覆盖 1,373 项构建输入，清单 SHA256 为 `1e045a500d5f4dc033f860cf2896d9196dd23663092859a1ff86e6468ddf39dd`。模型为编译期共享常量，无需在线训练。复核数据使用 Python 3.10 和包内项目模块，无需学习框架。若有短流包，可在 HHI 的上级目录将它解压为 E9-S13R1-streams，重新执行复核脚本检查 549 个文件。它不包含原视频。

## 选择与回退

设置头文件 `source/Lib/CommonLib/Atg85Config.h` 中的 `JVET_BJUT_ATG_E9`。默认 18，编译为 0 将关闭 E9 新标记，早期模式继续按旧宏生效。保留 E81、E82、E83 和 E85 的编译能力。运行前清空冲突环境。以下选择每次只设一项。仅设置 `HHI_ATG_E9=0` 可获得无标记的 Current 输出。正式速度复核应使用独立的原始重训练 Current 和 CP3 对照程序。

|模式|编码环境|模式号|标记|
|---|---|---:|---|
|Current|HHI_ATG_E9=0|0|无|
|E85-M|HHI_ATG_E85=5|11|0xe855|
|R0，慢速树对照|HHI_ATG_E9=1|12|0xe911|
|S1 完整|HHI_ATG_E9=2|13|0xe912|
|S1 中档|HHI_ATG_E9=3|14|0xe913|
|S1 轻量|HHI_ATG_E9=4|15|0xe914|
|S2 高收益|HHI_ATG_E9=5|16|0xe915|
|S2 中档|HHI_ATG_E9=6|17|0xe916|
|S2 轻量|HHI_ATG_E9=7|18|0xe917|
|S3-8|HHI_ATG_E9=8|19|0xe918|
|S3-9|HHI_ATG_E9=9|20|0xe919|
|S8-10 联合|HHI_ATG_E9=10|21|0xe91a|
|S8-11 融合|HHI_ATG_E9=11|22|0xe91b|
|S8-12 高档|HHI_ATG_E9=12|23|0xe91c|
|S8-13 标签|HHI_ATG_E9=13|24|0xe91d|
|S9-14|HHI_ATG_E9=14|25|0xe91e|
|S9-15|HHI_ATG_E9=15|26|0xe91f|
|S9-16|HHI_ATG_E9=16|27|0xe920|
|S9-17|HHI_ATG_E9=17|28|0xe921|
|S10-18|HHI_ATG_E9=18|29|0xe922|
|S10-19|HHI_ATG_E9=19|30|0xe923|
|S10-20|HHI_ATG_E9=20|31|0xe924|
|S10-21|HHI_ATG_E9=21|32|0xe925|
|S13-22|HHI_ATG_E9=22|33|0xe926|
|S13-23|HHI_ATG_E9=23|34|0xe927|
|S13-24|HHI_ATG_E9=24|35|0xe928|
|S13-25|HHI_ATG_E9=25|36|0xe929|

程序显示 `revision=S13R1`，解码端按 SPS 选择。E9 新码流需使用相应版本解码器。可用 `DecoderAnalyserApp` 做诊断，性能计时只用普通 `DecoderApp`。没有新增按片名选择的逻辑。现有证据集中在单层、单切片、单瓦片、WPP 关闭的 LB_HIGH。跨参考图缩放、任意瓦片和波前组合未作为交付验收范围。

## 复核同一个三帧点

下例需要 RaceHorsesC 的 8 位源文件。若只有短流包，可跳过编码步骤并直接读取 `../E9-S13R1-streams/lowdelay_RaceHorsesC_s224_f3_q37/s13_high.bin`。

```bash
set -euo pipefail
unset HHI_ATG_E81 HHI_ATG_E82 HHI_ATG_E83 HHI_ATG_E84 HHI_ATG_E85 HHI_ATG_E9
z=runs/native-check
mkdir -p "$z"
HHI_ATG_E9=22 bin/release/EncoderApp \
  -c cfg/encoder_lowdelay_nx2High.cfg -c cfg/per-sequence/RaceHorsesC.cfg \
  -i "$HOME/videos/classC/RaceHorses_832x480_30.yuv" \
  -fs 224 -f 3 -q 37 --TemporalSubsampleRatio=1 --PrintHexPSNR=1 \
  --SEIDecodedPictureHash=1 -b "$z/test.bin" -o "$z/encoder.yuv" > "$z/encoder.log" 2>&1
bin/release/DecoderApp -b "$z/test.bin" -o "$z/decoder.yuv" > "$z/decode.log" 2>&1
test "$(grep -c '(OK)' "$z/decode.log")" -eq 3
cmp "$z/encoder.yuv" "$z/decoder.yuv"
cmp "$z/test.bin" ../E9-S13R1-streams/lowdelay_RaceHorsesC_s224_f3_q37/s13_high.bin
```

末行需要本地短流包。两次独立原生编码采用 RaceHorsesC 224、三帧、QP37。S13-22 为 76,768 位，S13-24 为 76,792 位，净位数排除哈希 SEI。以本机编解码后的日志、文件内容及重建比对为准。

## 材料与范围

[代价与验证](docs/experiments/atg_e9/18_spectrum.md) · [编译和回退](docs/experiments/atg_e9/19_build.md) · [复算数据](docs/experiments/results/atg_e9_20261217/part7/README.md)

四个新增模式各核验 61 个窗口、1,131 帧。S13-22 和 S13-24 的同批四个 32 帧点解码时间为 Current 的 111.96% 和 105.28%。未启动正式全帧。包内无原始视频、训练数据或可执行文件。

数学条件见[方差和合并代价](docs/experiments/atg_e9/17_risk.md)。`optional/equivalence/Atg9Spectrum.h` 是另行比较过的整数交叉相乘实现，与主包构建无关，未观察到稳定提速。仅建议在独立副本中将它与 `source/Lib/CommonLib/Atg9Spectrum.h` 对照阅读。切勿覆盖已验证版本。
