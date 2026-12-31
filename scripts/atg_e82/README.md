# E8.2 S2 构建、运行和复核

包内 `source` 是可直接构建的完整 HHI 源码。`E82.pdf` 是中文研究报告。默认不打开实验通道。Linux x86-64 下以 GCC 11.4、C++17、CMake Unix Makefiles、Release、关闭 LTO 验证。测试码流独立保存在本机的 `E82-inputs-local.zip`，不在远程仓库中。解压两个包后使 `HHI/` 与 `streams/` 同级。以下命令在 HHI 根目录执行，不读原始 YUV。

## 最短路径

```bash
set -eu
sha256sum -c --quiet PACKAGE-SHA256SUMS
t=scripts/atg_e82
r=runs/repro82
data=../streams
mkdir -p "$r"
bash "$t/build.sh" "$r/on" 1 4
src="$data/lowdelay_RaceHorsesC_s160_f3_q37/v3.bin"
HHI_ATG_E82=1 "$r/on/bin/DecoderApp" -b "$src" -o "$r/opt.yuv"
HHI_ATG_E82=0 "$r/on/bin/DecoderApp" -b "$src" -o "$r/branch.yuv"
cmp "$r/opt.yuv" "$r/branch.yuv"
```

`JVET_BJUT_ATG_E81=3` 恢复 E8.1 支持。`JVET_BJUT_ATG_E82=1` 编入并默认开启 S2。两端仍由 SPS 版本 0xe811 标识固定模型。解码器的 `HHI_ATG_E82` 只接受 0 或 1。检查 `ATG E8.2 decoder compiled=1 requested=1 implementation=S2`、`ATG E8.1 SPS mode=3`、`ATG E8.2 SPS active=1` 和每帧的 `(OK)`。输入 Current 时 active 为 0。编译关闭版本时请求 1 会报错。配置中关闭 CABAC dump、全程 tracing 和 RExt 位统计。需要这些诊断功能时改用 E8.2 关闭构建。TU 审计回调仍然保留。

解码端没有改变编码端控制。只有在需要生成新流时才设置编码器 `HHI_ATG_E81`，0 为 Current，1 为 E4.1，2 为 E8-P，3 为 E8.1 固定模型，4 为 E8.1-M。匹配码流由原 E8.1 编解码器产生。

## 五路计时与路径复核

先在新建目录恢复独立的 E8.1 原分支源码。`reference.py` 若发现目录已存在会停止，防止覆盖。下例选择本轮逻辑核 10，复核机可统一换成空闲核心。不要与编译、编码、采样和其它重负载并行。

```bash
bash "$t/build.sh" "$r/off" 0 4
python3 "$t/reference.py" "$r/original"
cmake -S "$r/original" -B "$r/ref" -DCMAKE_BUILD_TYPE=Release \
  -DNX2_TOPLEVEL_OUTPUT_DIRS=OFF -DNX2_ENABLE_LINK_TIME_OPT=OFF \
  -DCMAKE_EXPORT_COMPILE_COMMANDS=ON -DCMAKE_CXX_FLAGS=-DJVET_BJUT_ATG_E81=3
cmake --build "$r/ref" --target DecoderApp -j 4
ref="$r/ref/bin/DecoderApp"
on="$r/on/bin/DecoderApp"
bash "$t/paired.sh" "$data" "$r/run-short" "$ref" "$on" 10 short 10
bash "$t/paired.sh" "$data" "$r/run-long" "$ref" "$on" 10 long 5
python3 "$t/stats.py" "$r/stats-short" "$r/run-short"
python3 "$t/stats.py" "$r/stats-long" "$r/run-long"
python3 "$t/recon.py" "$data" "$ref" "$on" "$r/check"
python3 "$t/verify_tools.py" "$r/on" "$r/tools"
python3 "$t/make_release.py" "$r/regenerated"
cmp "$r/regenerated/Atg82.h" source/Lib/CommonLib/Atg82.h
cmp "$r/regenerated/BinDecoder.cpp" source/Lib/DecoderLib/BinDecoder.cpp
```

`bench.py` 不输出重建文件。它验证程序、输入、SPS、三分量 MD5 和 AVX2。初始预热不计入，轮换每个点的执行顺序。`time.csv` 记录 HHI 内部 CPU 时间及进程 CPU 时间。`points.csv`、`summary.csv`、`cycles.csv` 分别给逐点中位数及离散度、集合汇总、按轮总计。`recon.py` 在计时之外输出三套临时 YUV 并比较全部字节。若主机不是 AVX2 分派，需先制定本机统一实现的另一个测量协议，不应与随包数据合并。

可选的逐位证明使用旧 CABACReader 和 BinDecoder 两个独立翻译单元采集 Current 视图。需额外的磁盘空间。包内的 12 个样本可重做 12,793,034 个常规位的核对。报告中更大的 45 窗口核验还用到了原存档的训练与其它位置轨迹。

```bash
bash scripts/atg_e81/build.sh "$r/probe" 0 4
python3 scripts/atg_e81/build_probe.py . "$r/probe" "$r/reader"
python3 "$t/capture.py" "$r/reader/pathReader" "$data" "$r/observed"
"$r/tools/pathcheck" "$r/observed" local > "$r/views.csv"
```

## 额外的初始化对照

胶片颗粒数据库的矩阵优化独立于解码模型。普通版本不含此项改动。下列脚本只在指定目录新建源文件、对象、静态库副本和解码器。`HHI_ATG_E82_FGS=1` 仅在该程序中生效，默认 0。用相同的处理分别测量 Current 和 S2。`bench.py` 的内部选择号 10、11 表示在原 0、1 上额外启用公共优化，不能直接用作环境变量。

```bash
python3 "$t/fgs.py" "$r/on" "$r/shared"
bash "$t/shared.sh" "$data" "$r/init-short" "$r/shared/DecoderApp" 10 short 6
bash "$t/shared.sh" "$data" "$r/init-long" "$r/shared/DecoderApp" 10 long 3
python3 "$t/stats.py" "$r/shared-short" "$r/init-short"
python3 "$t/stats.py" "$r/shared-long" "$r/init-long"
```

## 采样和消融

`sample.c` 是本机 Linux x86-64 进程内采样器，只对明确启动的本地解码器使用。它不参与计时。`variants.py` 以 `runs/repro82/on` 为基础，按原库成员顺序重建临时解码器。变体仅供受控对照，版本身份以运行目录和二进制 SHA256 为准。发布实现使用常规 CMake 构建。筛选分支的输出不作为交付程序。

```bash
gcc -O2 -shared -fPIC "$t/sample.c" -o "$r/sample.so" -ldl
taskset -c 10 python3 "$t/sample.py" "$data" "$r/pc" "$ref" "$r/sample.so"
python3 "$t/variants.py" "$r" S1 T TP TBH TPBH TPB TPH
args=()
for k in S1 T TP TBH TPBH TPB TPH
do
  args+=("$k:3:1:$r/eval-$k/DecoderApp")
done
taskset -c 10 python3 "$t/bench.py" "$data" "$r/components" short 4 \
  "current:0:-:$ref" "${args[@]}"
```

`E82-SHA256SUMS` 标识构建输入，`PACKAGE-SHA256SUMS` 核对资料包。绝对路径和工具链会改变二进制身份。复核时应记录本地摘要。原测试结果表位于 `docs/experiments/results/atg_e82_20261215`。
