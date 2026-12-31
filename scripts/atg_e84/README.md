# E8.4 F2　独立编译、回退与复核

这是只针对 E8.3-F 的等价解码实现。原始编码配置、SPS、整数概率、上下文与重建保持不变。项目没有混入 D1 公共优化。`E84.pdf` 含数学说明、实测时间和限制。

使用空目录。完全工程和本机计时输入解压后分别得到 `HHI` 和 `streams`。以下命令在 HHI 根目录执行。Linux x86-64，GCC 11.4 或兼容 C++17 编译器、CMake 3.22 或更高版本、GNU Make、Python 3.10 或更高版本。不要使用 `python -O`。计时程序核验 AVX2 和 Linux 峰值内存。

## 构建和检查

```bash
set -euo pipefail
sha256sum -c --quiet PACKAGE-SHA256SUMS
sha256sum -c --quiet E84-F2-SHA256SUMS
make -j
t=scripts/atg_e84
r=runs/check-f2
mkdir -p "$r"
python3 "$t/emit.py" "$r/Atg84.h"
cmp "$r/Atg84.h" source/Lib/CommonLib/Atg84.h
g++ -std=c++17 -O2 -Isource/Lib/CommonLib "$t/check_rows.cpp" -o "$r/check_rows"
"$r/check_rows"
python3 "$t/report_checks.py"
```

单独调用 `check_rows` 会枚举 2,085,888 个阈值条件并验证 512 个恒等行。有旧研究归档时，可将归档根目录和 `fit stability main history ra smoke` 六个清单名作为后续参数，复核 39 个窗口。逐事件原始观察文件没有分发。生成 F2 使用随包 `fit_counts.csv`，无需原始视频或训练。

正常版默认启用。运行标识为 `ATG E8.4 decoder compiled=1 requested=1 implementation=F2 common=off`。只有 SPS 模式 5 出现 `ATG E8.4 SPS active=1`。运行时设 `HHI_ATG_E84=0` 回到 J1。编译时在 `source/Lib/CommonLib/Atg84Control.h` 设置 `JVET_BJUT_ATG_E84` 为 0，或在独立目录运行以下关闭版构建。

```bash
cmake -S . -B "$r/off" -DCMAKE_BUILD_TYPE=Release \
  -DNX2_TOPLEVEL_OUTPUT_DIRS=OFF -DNX2_ENABLE_LINK_TIME_OPT=OFF \
  -DCMAKE_CXX_FLAGS=-DJVET_BJUT_ATG_E84=0
cmake --build "$r/off" --target DecoderApp --parallel 4
```

## 恢复真实参考与核对码流

恢复脚本要求输出目录原先不存在。E82 是上阶段使用的 Current 程序来源，控制宏和构建条件沿用其原始构建脚本。J1 是原始 E8.3 工程。

```bash
python3 "$t/restore.py" "$r/E82" E82
python3 "$t/restore.py" "$r/J1" J1
helper="$PWD/scripts/atg_e82/build.sh"
(cd "$r/E82" && bash "$helper" build/ref 1 4)
(cd "$r/J1" && sha256sum -c --quiet E83-SHA256SUMS && make -j)
cur="$r/E82/build/ref/bin/DecoderApp"
old="$r/J1/bin/release/DecoderApp"
new=bin/release/DecoderApp
python3 "$t/report_checks.py" ../streams
python3 "$t/measure.py" audit ../streams "$r/audit" "$old" "$new" 2
```

`audit` 只读输入，用临时文件逐条核对原始 F 及五种模式。需要编码端字节检查时，另备对应的 RaceHorsesC 原始 YUV，按分序列配置文件命名并放入 `YUV_DIR/classC`。以下只编码一个三帧点。

```bash
export YUV_DIR="$HOME/videos"
python3 scripts/atg_e83/point83.py "$r/encoded" bin/release/EncoderApp RaceHorsesC 224 3 37 5
p=lowdelay_RaceHorsesC_s224_f3_q37
cmp "$r/encoded/$p/v5/stream.bin" "../streams/$p/v5.bin"
```

## 同核计时

在其它编译和编解码进程结束后执行。核号 10 可换成空闲核。不同任务使用互不重叠的新目录。旧批次使用同一份清单，不修改或重写输入。

```bash
bash "$t/timing.sh" ../streams "$r/paired" "$cur" "$old" "$new" 10
python3 "$t/summary.py" "$r/paired" "$r/tables"
bash "$t/confirm.sh" ../streams "$r/confirm" "$cur" "$old" "$new" 10
```

第一次运行包含三帧主测和两组互补的 32 帧四点。确认运行把八个 32 帧点混排在同一轮。脚本不会提交服务器作业或调用编码器。按每个输入的 CPU 中位数求和再相除。另保留外部用户加系统时间、峰值内存、逐轮变化与配对重采样。

如需诊断仅保留单条求值路径的影响，在独立的原版副本中执行以下操作。`Solo` 是开发原型，日志仍显示 J1，必须独立记录程序指纹。它不是交付版 F2。此项可选。

```bash
python3 "$t/restore.py" "$r/solo" J1
python3 "$t/solo.py" "$r/solo-header.h"
cp "$r/solo-header.h" "$r/solo/source/Lib/CommonLib/Atg83Direct.h"
(cd "$r/solo" && make -j)
solo="$r/solo/bin/release/DecoderApp"
taskset -c 10 python3 "$t/measure.py" time ../streams "$r/solo-check" \
  "$cur" "$old" "$new" main 5 "solo=$solo"
python3 "$t/summary.py" "$r" "$r/solo-tables" solo-check
```

如需重排 PDF，使用 Python 的 typst、pymupdf 和 pypandoc-binary 以及 Noto Sans CJK SC 字体，运行 `python3 scripts/atg_e84/render.py runs/paper/PDF`。
