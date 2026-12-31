# E9-S8 可独立构建的研究快照

这是 E9.8 的冻结实现，默认选择 S8-10。使用 Linux x86-64、GCC 11.4、CMake 3.22、GNU Make 和 AVX2 进行过短窗验证。解压完整包后进入 HHI，运行以下命令。不要解压覆盖原始项目或以前的工作树。

```bash
set -euo pipefail
sha256sum -c --quiet PACKAGE-SHA256SUMS
sha256sum -c --quiet E9-SHA256SUMS
make -j
python3 scripts/atg_e9/verify_s8.py
```

可设置 `HHI_JOBS=3` 限制并行编译。`E9-SHA256SUMS` 覆盖 1,371 项构建输入，清单 SHA256 为 `b9886891f35e4f71b0f665e247f5c52800902b4659996bd0b7b87893fe1a0cbb`。模型为编译期共享常量，无需在线训练。复核数据使用 Python 3.10 和包内项目模块，无需学习框架。若有短流包，可在 HHI 的上级目录将它解压为 E9-S8-streams，重新执行复核脚本检查 405 个文件。它不包含原视频。

## 选择与回退

设置头文件 `source/Lib/CommonLib/Atg85Config.h` 中的 `JVET_BJUT_ATG_E9`。默认 10，编译为 0 将关闭 E9 新标记，早期模式继续按旧宏生效。保留 E81、E82、E83 和 E85 的编译能力。运行前清空冲突环境；以下选择每次只设一项。仅设置 `HHI_ATG_E9=0` 可获得无标记的 Current 输出。正式速度复核应使用独立的原始重训练 Current 和 CP3 对照程序。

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

程序显示 `revision=S8`，解码端按 SPS 选择。E9 新码流需使用相应版本解码器。可用 `DecoderAnalyserApp` 做诊断，性能计时只用普通 `DecoderApp`。没有新增按片名选择的逻辑。现有证据集中在单层、单切片、单瓦片、WPP 关闭的 LB_HIGH。跨参考图缩放、任意瓦片和波前组合未作为交付验收范围。

## 复核同一个三帧点

下例需要 RaceHorsesC 的 8 位源文件。若只有短流包，可跳过编码步骤并直接读取 `../E9-S8-streams/lowdelay_RaceHorsesC_s224_f3_q37/s8_fused_hi.bin`。

```bash
set -euo pipefail
unset HHI_ATG_E81 HHI_ATG_E82 HHI_ATG_E83 HHI_ATG_E84 HHI_ATG_E85 HHI_ATG_E9
z=runs/native-check
mkdir -p "$z"
HHI_ATG_E9=12 bin/release/EncoderApp \
  -c cfg/encoder_lowdelay_nx2High.cfg -c cfg/per-sequence/RaceHorsesC.cfg \
  -i "$HOME/videos/classC/RaceHorses_832x480_30.yuv" \
  -fs 224 -f 3 -q 37 --TemporalSubsampleRatio=1 --PrintHexPSNR=1 \
  --SEIDecodedPictureHash=1 -b "$z/test.bin" -o "$z/encoder.yuv" > "$z/encoder.log" 2>&1
bin/release/DecoderApp -b "$z/test.bin" -o "$z/decoder.yuv" > "$z/decode.log" 2>&1
test "$(grep -c '(OK)' "$z/decode.log")" -eq 3
cmp "$z/encoder.yuv" "$z/decoder.yuv"
cmp "$z/test.bin" ../E9-S8-streams/lowdelay_RaceHorsesC_s224_f3_q37/s8_fused_hi.bin
```

末行需有本机短流包。RaceHorsesC 224 三帧 QP37 两个已独立原生编码的点为 S8-10 的 76,848 位和 S8-12 的 76,776 位，均排除 MD5 SEI。以实际编码决策、解码器哈希和重建文件为准。机器及构建引起的差异应单独登记。

## 文档和限制

[观测和负结果](docs/experiments/atg_e9/07_sources.md) · [联合模型与实际开销](docs/experiments/atg_e9/08_fusion.md) · [交接](docs/experiments/atg_e9/09_build.md) · [数据与复核](docs/experiments/results/atg_e9_20261217/part3/README.md)

S8 为研究对照。四档各 45 个短窗解码已核验，大部分码流来自固定路径的整数重放。三档 32 帧同核解码时间均高于 105%。未启动正式全帧实验。压缩包只含可构建输入和派生核验资料。短流另包，本地保留。
