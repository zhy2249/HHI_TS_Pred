# E8.1 原生编解码器和复核程序

解包后在 HHI 根目录执行。完整源码、构建依赖、固定表、配置和测试已随包提供。没有外部模型加载、联网训练或码流下载步骤。测试视频须由使用者提供。先执行 `sha256sum -c --quiet PACKAGE-SHA256SUMS`。构建输入另由 `E81-SHA256SUMS` 固定。勿以工作树内未跟踪的开发文件作为下载依赖。

## 构建和运行

实测环境为 Linux x86-64、GCC 11.4、C++17、Release、Unix Makefiles，启用 AVX2 运行分派，关闭链接时优化。建议将 ON/OFF 的构建目录分开。默认直接 CMake 构建得到关闭版。`build.sh` 的三个参数依次为构建目录、编译默认模式和并行编译数。

```bash
set -eu
t=scripts/atg_e81
r=runs/repro_e81
mkdir -p "$r"
bash "$t/build.sh" "$r/off" 0 4
bash "$t/build.sh" "$r/release" 3 4
export YUV_DIR="$HOME/videos"
python3 "$t/point.py" "$r/native" "$r/release/bin/EncoderApp" RaceHorsesC 160 3 37 3
p="$r/native/lowdelay_RaceHorsesC_s160_f3_q37/v3"
"$r/release/bin/DecoderApp" -b "$p/stream.bin" -o "$p/decoded.yuv" > "$p/decoder.log" 2>&1
cmp "$p/rec.yuv" "$p/decoded.yuv"
grep -c '(OK)' "$p/decoder.log"
```

`YUV_DIR` 下按 `classC`、`classD`、`classE` 放置原始 8 位 4:2:0 序列。文件名取自 `cfg/per-sequence`。单点命令实参依次为结果目录、编码器、片名、起点、帧数、QP 和模式。可追加 `randomaccess` 指定 RA_HIGH。复用前核对程序摘要、配置、码流及重建摘要。切换程序请用新目录。解码器只读 SPS。支持版默认模式与编译值一致。`HHI_ATG_E81=0` 可关闭，1 为 E4.1、2 为 E8-P、3 为 E8.1、4 为 E8.1-M。`point.py` 先移除已有的 TS 和 ATG 实验环境，再设置指定模式。直接运行程序时先清除其它实验环境变量，确认原有 `TS_FIXED_PREDICTOR=current`。新控制不读取旧的 `HHI_ATG_E4`。

## 完整复查

以下命令限定为本轮 LB_HIGH 两个新位置的三帧窗口，分别独立编码每个模式。原实验采用旧版冻结的 Current / E4.1 作为双基线，包内的模式 0、1 用于复现同一语法与概率路径。校验时以文件摘要及逐帧重建为准。生成的程序哈希可能随绝对源码路径、编译器或环境变化。

```bash
python3 "$t/reproduce.py" "$r" "$r/release" 0 1 2 3
bash "$t/replay.sh" "$r" "$r/off" "$r/release"
python3 "$t/ledger.py" "$r" "$r/tables" native
python3 "$t/fuse.py" "$r/fast" "$r/release"
taskset -c 10 python3 "$t/paired.py" "$r" "$r/tables"
g++ -std=c++17 -O2 -fsanitize=undefined -fno-sanitize-recover=all "$t/smalltest.cpp" -o "$r/smalltest"
"$r/smalltest"
```

单点运行后重复同一方法和路径时请保持参数一致。计时核号 10 可改为本机空闲 CPU。`cross.py` 单独执行 BQMall 起点 400、三帧、QP37 的 RA_HIGH 对照，不属于上面的四点流程。它会同时运行五个进程。`observer` 的两个原始翻译单元来自冻结的 E8 Commit，仅供独立取证器插桩，主程序不会编译它们。`replay.sh` 要求关闭版导出编译数据库，使用已冻结的 `.tbl` 重放，加回 SPS 标记并原生解码。`audit_build.py` 和 `diff.py` 是对比 44 个字段的故障定位工具，诊断程序要求设置 `E81_VIEW` 指向独立二进制输出。不要在正式任务打开调试。

本包同时附带生成好的 `scripts/atg_e81/generated/AtgPath.cpp`。使用分支版时，在单独的测试副本中用它替换 `source/Lib/CommonLib/AtgPath.cpp` 后重新构建两端。`fuse.py` 只写入指定的临时目录，把固定树变成直接条件分支，使用同一构建目录的应用对象和静态库重新链接。它要求 Unix Makefiles 构建及关闭 LTO。输出 `fast/AtgPath.cpp` 可在另一份独立源码副本中替换同名文件后按相同宏构建。使用该生成文件前必须核对冻结表；若换表，重新生成并分配新的码流版本。普通构建保留紧凑表实现。

## 数学与拟合

`compile.py` 读取 `e8.tbl` 和 `selected.tbl`，可在空目录重新生成 `AtgPathTable.inc` 并与 `source/Lib/CommonLib` 比较。`base.tbl` 记录 E4.1 的 4,608 个非零稀疏响应，部署时使用既有冻结整数表。重训仅为解释。无需重训即可复现主测试。研究包不含任何视频、逐位轨迹、原始日志、码流或重建。

```bash
mkdir -p "$r/from_table"
python3 "$t/compile.py" "$t" "$r/from_table"
cmp "$r/from_table/AtgPathTable.inc" source/Lib/CommonLib/AtgPathTable.inc
g++ -std=c++17 -O3 "$t/learn.cpp" -o "$r/learn"
```

若要重训，按 `develop.txt` 中的起点与 QP 在相同 LB_HIGH 配置取得原始 Current 的 32 帧码流，再提取前八帧。用 `streams.prefix` 和 `streams.read` 生成 `RUN/data/片名_s起点_q量化参数/0.ev`、`0.view`、`0.rbsp` 等八组文件。也可按历史收件目录调用 `streams.py`。将 `base.tbl`、`e8.tbl`、`develop.txt` 放到 RUN，分别运行 `learn RUN scripts/atg_e81/models.txt` 和 `learn RUN scripts/atg_e81/controls.txt`。开发选择为 `tail.tbl`，与 `selected.tbl` 比对。拟合只读取 fit 行，dev 不参与训练。`archive.py` 和 `metrics.py` 是历史归档复核器，前者额外要求原 E4.1 归档中的独立核验资料。`ledger.py` 采用随包提供的项目四点算法，`catalog.json` 限制为明确列出的点。论文中的小表和来源摘要在 `docs/experiments/results/atg_e81_20261215`。
