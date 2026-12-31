# E8.5 CP1　独立构建与复核

完整包解压为 HHI。若要使用已有短窗码流，将本机输入包解压到与 HHI 同级的目录，得到 streams、s-streams 和 rd-extra 三个目录。下文均在 HHI 根目录运行。不要在已有编码工程上解压覆盖。CP2 为独立补充实验包，和本包使用不同的版本与默认设置。

## 1　构建

测试使用 Linux x86-64、GCC 11.4、C++17、CMake 3.22、GNU Make、Python 3.10，计时程序使用 AVX2。模型是预共享的 8 位表，构建与解码都无需外部模型下载或训练。

```bash
set -euo pipefail
sha256sum -c --quiet PACKAGE-SHA256SUMS
sha256sum -c --quiet E85-SHA256SUMS
make -j
t=scripts/atg_e85
r=runs/check85
mkdir -p "$r"
python3 "$t/build_law.py" "$t/factors.txt" "$t/final.spec" "$r/Atg85.h" "$r/rules.json"
cmp "$r/Atg85.h" source/Lib/CommonLib/Atg85.h
python3 "$t/check.py"
```

根 Makefile 沿用 E8.4，Linux 无 Ninja 时选用 Unix Makefiles。内层默认最多五个编译作业。`HHI_JOBS` 可显式指定。Release 默认关闭 LTO。独立构建包含 DecoderAnalyserApp。结果复核脚本依赖断言，不使用 `python -O`。重建不同路径中的二进制可能有不同摘要，应核对源清单、运行标识与逐点输出。

## 2　开关与标识

修改 `source/Lib/CommonLib/Atg85Config.h` 中 `JVET_BJUT_ATG_E85`。0 关闭，1 默认 B，2 默认 H。非零版本同时支持两种流。正常主包为 1。保持前置 E8.3 和 E8.2 开关。未设置任何实验环境时，运行默认值跟随编译值。编码端只设下表所列的一个选择变量。先清除历史 HHI_ATG 和 TS 实验环境变量。

|方法|编码环境|SPS 模式|身份|
|---|---|---:|---|
|Current|HHI_ATG_E81=0|0|无实验标记|
|E4.1|HHI_ATG_E81=1|1|0xe414|
|E8.2|HHI_ATG_E81=3|3|0xe811|
|E8.3-F|HHI_ATG_E83=1|5|0xe831|
|E8.3-L|HHI_ATG_E83=2|6|0xe832|
|E85-B|HHI_ATG_E85=1|7|0xe851|
|E85-H|HHI_ATG_E85=2|8|0xe852|

单独设置 `HHI_ATG_E85=0` 恢复 E8.3 编译默认值，本包对应原 F。解码器由 SPS 自动选择，不能以编码端开关改变流的语义。应看到 `TS_FIXED_PREDICTOR=current`、`revision=CP1`，编码 profile 与解码 `ATG E8.5 SPS profile` 同为 1 或 2。冲突开关、非法数字和请求已关闭的模式会失败。诊断解码器也能读取两种新流。CP1 不接受用于额外研究的 0xe853。

## 3　复核码流并单独编码一个三帧点

```bash
python3 "$t/check.py" ..
s=../streams/lowdelay_RaceHorsesC_s224_f3_q37
for v in 0 1 3 5 7 8; do
  bin/release/DecoderApp -b "$s/v$v.bin" -o "$r/test-$v.yuv" > "$r/test-$v.log" 2>&1
  grep -c '(OK)' "$r/test-$v.log"
  cmp "$r/test-0.yuv" "$r/test-$v.yuv"
done
bin/release/DecoderAnalyserApp -b "$s/v8.bin" -o "$r/analysis.yuv" > "$r/analysis.log" 2>&1
cmp "$r/analysis.yuv" "$r/test-0.yuv"
```

以下可选命令需要 YUV_DIR 下的 classC 目录及原始视频。`point85.py` 完成编码、解码、MD5 与两个重建文件的直接比较。该命令只使用 RaceHorsesC 起点 224 的三帧。

```bash
export YUV_DIR="$HOME/videos"
python3 "$t/point85.py" "$r/native" bin/release CP1 "$t/encode-case.txt" 1 7:default 8
for v in 7 8; do
  cmp "$s/v$v.bin" "$r/native/lowdelay_RaceHorsesC_s224_f3_q37/v$v/stream.bin"
done
```

要重建八点主测可将输入清单改为 `main.txt`，使用新目录。每条序列固定三帧。实验原始 YUV、训练视频、训练事件、大日志与中间检查点没有装入工程包。

## 4　恢复基线、同核计时

`reference.py` 只写新目录。用原 E8.2 程序读取 Current、E4.1、E8.2。旧 F 使用 J1 读，新 F2 使用 E8.4 读。F 和 F2 的输入逐字节相同。两版新模型使用各自的新流。构建全部结束后再单独计时，确保同核空闲。下面的逻辑核 10 可改为本机可用核。

```bash
for tag in E82 J1 F2; do
  python3 "$t/reference.py" "$r/$tag" "$tag"
done
helper="$PWD/scripts/atg_e82/build.sh"
(cd "$r/E82" && bash "$helper" build/ref 1 4)
(cd "$r/J1" && make -j)
(cd "$r/F2" && make -j)
cur="$r/E82/build/ref/bin/DecoderApp"
j1="$r/J1/bin/release/DecoderApp"
f2="$r/F2/bin/release/DecoderApp"
cp1=bin/release/DecoderApp
bash "$t/timing.sh" ../streams "$r/times" "$cur" "$j1" "$f2" "$cp1" 10
```

时间脚本只进行短窗解码。末尾再加 `main`、`history` 或 `hold` 可复测单组，输出子目录须尚未存在。每个请求核对程序指纹、输入 SHA256、SPS、SIMD 和每帧 MD5。每组按各自的原 Current 作分母。要复核 CP2 使用同级的 s-streams 目录与独立的 CP2 解码程序作为 `time_s.sh` 的第五个参数。

## 5　数学复核和复训边界

`observed.hpp` 定义事件前状态。`price.cpp` 独立解释模型并写出整数载荷，`remux.py` 处理版本与转义。`parity.cpp` 比较有完整历史的解释器和精简实现。`diagnostics.py` 生成调用计数和逐组消融。`profile.cpp` 只适用于 x86-64 的独立计时，不能代替整机 CPU 秒。

若保留原始的本地 E8.5 运行目录，设置 `ARCHIVE` 为该目录的绝对路径。应当包含 data、fit.txt、stability.txt、main.txt、history.txt、hold.txt、ra.txt、smoke.txt 以及每帧的 ev、view、s85、extra 和 rbsp 文件。

```bash
g++ -std=gnu++17 -O3 -Isource/Lib/CommonLib "$t/parity.cpp" -o "$r/parity"
"$r/parity" "$t" "$ARCHIVE" "$r/events.csv" fit stability main history hold ra smoke > "$r/parity.csv"
cmp "$r/parity.csv" docs/experiments/results/atg_e85_20261216/parity.csv
bash "$t/retrain.sh" "$ARCHIVE" "$r/refit" 1
```

不持有归档时仍可重建程序、重新生成正式表、检查汇总、验证短流。`observer.py` 依赖 E8.4 源码的关闭版构建与原始 Current 码流。`capture.py` 是研究期的归档入口。训练只读取标为 fit 的 13 个窗口。`final.spec` 已固定各语法分支的预算，复训不会重新选择分支。全部历史原型的编号只用于研究对照，不能和正式标记复用。


## 文档与输入范围

本包的入口为 `START-E85.md`。研究报告在 `E85.pdf` 与 `docs/experiments/atg_e85/`，逐点数据在 `docs/experiments/results/atg_e85_20261216/`。根 README 中早期 TS 资料的外部链接只在原项目下有效，历史研究与批量测试任务不随包分发。本机输入包含 streams、s-streams 和 rd-extra。第三个目录专供补充比对。

实验 SPS 和所需模型为本工程开发版本。编码与解码都应核对标记和编译身份。使用前在空目录执行 `sha256sum -c --quiet 包文件名.zip.sha256` 并核对文件名。解压后在 HHI 内执行包清单检查。技术验证使用 Linux 和大小写敏感的文件系统。Python 复核需要该工程依赖的 Python 包。训练与论文排版环境不参与编译和正常编解码。
