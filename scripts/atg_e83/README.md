# E8.3 快速构建和复核

资料包直接包含完整工程、两种冻结模型、两端源码、配置、独立 E8.2 基线还原资料、复核程序和报告。模型均为预共享整数表和整数条件分支，不需要在线下载。另一个本机压缩包只含计时用的短窗码流和输入清单。将其解压到 HHI 同级的 `streams` 目录。源码专用包用于已经具备本工程配置和依赖的独立测试副本。

## 1　全工程编译

在解压的 HHI 目录内执行。测试环境为 Linux x86-64、GCC 11.4、CMake 3.22.1、C++17、GNU Make，运行时为 AVX2。

```bash
set -eu
sha256sum -c --quiet PACKAGE-SHA256SUMS
sha256sum -c --quiet E83-SHA256SUMS
make -j
t=scripts/atg_e83
r=runs/repro83
mkdir -p "$r"
src=../streams/lowdelay_RaceHorsesC_s224_f3_q37
for m in 0 1 3 5 6
do
  bin/release/DecoderApp -b "$src/v$m.bin" -o "$r/m$m.yuv" > "$r/m$m.log" 2>&1
  grep -c '(OK)' "$r/m$m.log"
  cmp "$r/m0.yuv" "$r/m$m.yuv"
done
```

Linux 入口在找不到 Ninja 时改用 Unix Makefiles。裸 `make -j` 默认限制内层为五个编译任务，避免无限并行导致内存耗尽。可用 `HHI_JOBS` 覆盖。优化级别 Release、LTO 默认关闭，显式传入 `enable-lto` 时按原入口处理。工程含原有所有默认目标。若测试机复制过旧缓存，使用新解包目录。

## 2　控制与程序身份

`source/Lib/CommonLib/TypeDef.h` 定义 `JVET_BJUT_ATG_E83`。本包默认 1，非零版带 F 和 L，自动打开 E8.1 与 E8.2 依赖。0 关闭新功能，2 把 L 作为默认。SPS 始终决定解码方法。E8.3 不读取测试文件名作决策。

|方法|仅设置所列编码环境|SPS 模式|版本|
|---|---|---:|---|
|Current|HHI_ATG_E81=0|0|无实验标志|
|E4.1|HHI_ATG_E81=1|1|0xe414|
|E8.2|HHI_ATG_E81=3|3|0xe811|
|E8.3-F|HHI_ATG_E83=1|5|0xe831|
|E8.3-L|HHI_ATG_E83=2|6|0xe832|

默认版不设环境时使用 F。单独设置 `HHI_ATG_E83=0` 回到编译的 E8.1 默认模式，即本包的 0xe811。要恢复 Current 显式设 `HHI_ATG_E81=0`。新非零模式与旧环境冲突会报错。清除前次 TS 和 ATG 实验变量，核对 `TS_FIXED_PREDICTOR=current`、`ATG E8.3 encoder compiled=1 profile=1` 或 profile=2。新解码程序显示 `implementation=J1`。默认用 S2 分支引擎；解码器设置 `HHI_ATG_E82=0` 时走普通等价路径。分析器保留统计逻辑。

有原始 YUV 时可独立编码。`YUV_DIR` 下的 classC、classD 和 classE 文件名与分序列配置相同。下面只执行一个三帧点。

```bash
export YUV_DIR="$HOME/videos"
python3 "$t/point83.py" "$r/native" bin/release/EncoderApp RaceHorsesC 224 3 37 5
cmp "$src/v5.bin" "$r/native/lowdelay_RaceHorsesC_s224_f3_q37/v5/stream.bin"
```

## 3　复现同核对照

恢复目录要求原先不存在。E82 从保存的原始源文件恢复，V1 是冻结模型的分离分支实现。J1 是随包主程序。命令执行完毕后再开始计时。不要与编码、编译、采样器或其它重负载并行。核号 10 可换成本机的一个空闲逻辑核。测量脚本期望 AVX2，跨 CPU 对照应在同一指令集下另立基线。

```bash
python3 "$t/reference_build.py" "$r/E82" E82
python3 "$t/reference_build.py" "$r/V1" V1
helper="$PWD/scripts/atg_e82/build.sh"
(cd "$r/E82" && bash "$helper" build/ref 1 4)
(cd "$r/V1" && make -j)
anchor="$r/E82/build/ref/bin/DecoderApp"
old="$r/V1/bin/release/DecoderApp"
new=bin/release/DecoderApp
bash "$t/paired.sh" ../streams "$r/time" "$anchor" "$old" "$new" 10
python3 "$t/latency.py" "$r/time/main" "$r/tables/time_main"
python3 "$t/latency.py" "$r/time/history" "$r/tables/time_history"
```

若只需关闭版回归，执行 `bash scripts/atg_e83/disabled.sh runs/off83 4`。不依赖新码流的旧解码程序不会识别新版本。`reference_build.py` 还原的原 E8.2 不能开启 E8.3。

## 4　四点、数学和冻结表复核

`jobs.py` 只执行已列出的两条序列三帧小窗口，不提交外部作业。`gather.py` 读取独立观察器生成的因果事件和元数据。`replay.cpp` 按每个模型独立写出真实整数载荷。`mark.py` 添加版本并验证原生解码。`rd.py` 从独立原生结果及验证记录逐点查验，并调用随包四点积分程序。D 类仅作身份核验。完整操作可使用本目录 `replay.sh`。下列操作会编码 40 个三帧点，需要自行准备原始视频；单纯复查已有短窗码流无需执行。

```bash
python3 "$t/jobs.py" "$r" "$r/E82/build/ref/bin/EncoderApp" 3 0 1 3
python3 "$t/jobs.py" "$r" bin/release/EncoderApp 3 5 6
bash "$t/replay.sh" "$r" bin/release/DecoderApp
```

`deploy.py` 从冻结的 `plainwide.tbl`、`sparse83.tbl` 和 `extra.txt` 恢复 `Atg83.h`。`materialize.py` 与 `dispatch.py` 从保留的分离实现和 S2 代码生成合并分支。`parity.cpp` 核对文本、原生分离与合并实现的请求行、历史及校准状态。`learn.cpp`、`third.txt` 和 `develop.txt` 记录拟合准则和输入。支持三帧和归档复核的原始训练视频、历史观察文件和全部逐位日志没有随包分发。要重训需按 `develop.txt` 的片名与起点使用相同 LB_HIGH 原始 32 帧流的前八帧。训练只读 fit 行。与实际使用的 v1 核对可用 `ablate.txt` 和 `ablate.py`，需先生成表。拟合稳定性、来源和限制详见报告。

```bash
mkdir -p "$r/regen"
python3 "$t/deploy.py" "$t" "$r/regen/Atg83.h"
cmp source/Lib/CommonLib/Atg83.h "$r/regen/Atg83.h"
python3 "$t/materialize.py" "$r/joint"
cmp source/Lib/CommonLib/Atg83Direct.h "$r/joint/Atg83Direct.h"
cmp source/Lib/DecoderLib/BinDecoder.cpp "$r/joint/BinDecoder.cpp"
```


## 5　直接复核已交付的结果

使用 Linux 与 Python 3.10 或更高版本，不要启用 `python -O`。下列第一行只需完整工程，第二行同时检查单独存放的 60 条码流。无须准备 YUV。程序从逐点数据独立重算曲线、单点替换、分量均值和计时中位数，核对模型、重建与重放摘要。需要核验统计版的逐帧输出时再运行第三行。它会依次解码 60 条流，写出一份新表。

```bash
python3 scripts/atg_e83/verify_package.py
python3 scripts/atg_e83/verify_package.py ../streams
python3 scripts/atg_e83/analyser_check.py ../streams bin/release/DecoderAnalyserApp analyser-local.csv
```

各构建目录的绝对源路径、工具链、链接器版本不同都可能导致程序摘要不同。以输入清单、运行身份、码流与重建逐项核对。`E83.pdf` 是五章合订本，另附 Markdown。如需重排 PDF，使用 Pandoc、Python 的 typst 和 pymupdf、Noto Sans CJK SC 字体与 `python3 scripts/atg_e83/render.py runs/paper/PDF`。
