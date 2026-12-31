# ATG-E4.1 与 E4.2 源码和复算

本包基于 HHI_TS_pred 提交 `266ce7b84528c995715492f352781a0384ecbae7`，工作分支 `codex/atg-e4-ce`。主方案 E4.1 使用编译值 4，探索性终止选择 E4.2 使用编译值 5。合并补丁包含 15 个已有源码文件的增量和 3 个新文件，含完整的冻结表。实验和证明见 `docs/experiments/ATG_E4_Theory_20261214.md` 与 `ATG_E4_HHI_20261214.md`。实际运行保留在隔离工作树。实验码流使用私有 SPS 扩展，需要本版本的解码器。

## 在独立检出中使用

下列命令使用包含两个版本的 `HHI_E4_1_and_2.patch`。若只复核最早的四阶代码，另有冻结的 `HHI_E4_1.patch`。两者都是相对同一父提交的完整增量，只能选一个。随附校验清单和 tools.sh 针对合并补丁。

先把 ZIP 解到任意独立目录。下列命令在基于上述提交的干净工作树根目录执行。将 `pkg` 指向解包目录。若在已有 E4 工作树复核，跳过复制和应用补丁。

```bash
pkg=/path/to/unpacked
(cd "$pkg" && sha256sum --check SHA256SUMS)
git apply --check "$pkg/HHI_E4_1_and_2.patch"
git apply "$pkg/HHI_E4_1_and_2.patch"
sha256sum --check "$pkg/SOURCE_SHA256"
cp -a "$pkg/scripts/atg_e4" scripts/
cp -a "$pkg/docs/experiments/." docs/experiments/
```

原项目已有的积分工具保持不动。离线数据自检使用 Python 3.10+，额外的分布估计和开发探针需要 NumPy。C++ 检验采用 Linux x86-64、小端、GCC 11.4、C++17。构建默认使用 3 个并行任务，可设 JOBS 减少资源占用。

```bash
python3 -B scripts/atg_e4/quick_check.py
bash scripts/atg_e4/tools.sh runs/e4_check
python3 -B scripts/atg_e4/ce.py --plan
```

第一条从小表独立复算，不需要片源。第二条枚举 Q9 修正表的键并重做状态计数，读取四个已冻结文件，预期最后输出 143427723149 和 38。第三条只列清单，不提交任务。不要把新生成的不同版本程序覆盖到历史核验目录。

## Lean

使用随附的 Lean 4.36.0 工程和依赖锁定文件，首次取得依赖需要联网。已有本地 Mathlib 工程可指定 E4_LEAN_PROJECT。

```bash
(cd scripts/atg_e4/lean && lake exe cache get Mathlib.Analysis.SpecialFunctions.Log.Deriv Mathlib.Tactic.Positivity Mathlib.Tactic.FieldSimp Mathlib.Tactic.Linarith Mathlib.Tactic.Ring Mathlib.Data.Fintype.Pigeonhole)
bash scripts/atg_e4/check_lean.sh
```

## 原生构建与单点

```bash
bash scripts/atg_e4/build.sh 0
bash scripts/atg_e4/build.sh 4
bash scripts/atg_e4/tools.sh
python3 -B scripts/atg_e4/build_trace.py
python3 -B scripts/atg_e4/native.py --cfg LB --seq BQMall --skip 64 --frames 32 --qp 32 --mode 0 4
python3 -B scripts/atg_e4/evaluate.py --set native --key LB_BQMall_s64_f32_q32
```

单点命令要求本地有 `~/videos/classC/BQMall_832x480_60.yuv`。在 native.py 上用 `--video` 可指定含 classC 和 classE 的其他根目录。编译开关是 `JVET_BJUT_ATG_E4`，宏 0 默认关闭，1 至 4 为固定方案的默认深度。5 支持逐帧选择并默认开启，亦可显式选择 0 至 4。编码端 `HHI_ATG_E4=0` 选择 Current，4 使用四级表。解码选择跟随 SPS。不要将使用码率反馈的配置套入本轮固定决策分析。可选的 snapshot.py 只服务本机断点恢复，默认不加载外部程序。定时试验禁止断点和审计。

## 原始档案重放与主清单

原始视频、归档码流、机器快照、二进制和大日志均不随包分发。重建历史档案需要已有的 `decoder_speed/control` 及其 identity.json、每个目录的 Current.bin 和 original.log。输入清单见 `freeze/split.txt`。E4_INBOX 只指向档案目录，不能传入其他实验的方法码流。原始观测事件可用重新构建的 DecoderTrace 重新取得。下列命令互相有依赖，并会实际运行短窗实验。请在新运行目录按需要使用。

```bash
export E4_INBOX=/path/to/decoder_speed/control
r=runs/atg_e4_20261214
t=scripts/atg_e4
python3 -B "$t/archive.py" --out "$r/windows"
for k in 1 2 3 4; do python3 -B "$t/evaluate.py" --set archive --depth "$k"; done
python3 -B "$t/evaluate.py" --set diagnostic
bash "$t/refit.sh"
python3 -B "$t/ce.py" --jobs 2
```

`ce.py` 的主面板固定 7 条序列各 2 个不重叠位置，连续 32 帧，QP22/27/32/37。11 个位置与 QP 配对复用核验过的档案，45 个由本轮采样。以同一条轨迹的实际搜索记录和码流为基准，BQMall 与 FourPeople 的 A 窗 QP32 另有原生开关交叉验证。重跑时只复用匹配的收据。部分样本可用 `--key BQMall_s64_q32` 指定。历史快检的两组 D 例只在归档汇总中单列。若没有全部运行记录，可用 `report.py --stage available` 和 `project.py --partial` 查询已有点，不补缺失值。

```bash
python3 -B "$t/report.py" --stage available --deep --dest "$r/inspection"
python3 -B "$t/project.py" --report "$r/inspection" --dest "$r/prediction" --partial
```

`report.py --stage all` 同时要求本轮全部主点和两个已完成的 D 类快检，按清单核对 177 条记录。它调用仓库的 ts_results_ledger.py。完整 CE 面板就绪后去掉 `--partial` 可复算位置敏感性和分层重采样。开发分析的 Q15 价格来自 Contexts.cpp。学习得到的表已经在补丁中冻结，无须在线拟合。

计时使用 `timing.py --kind decode` 与 `timing.py --kind encode`，用 `--cpu` 指定机器允许的固定核。CPU 样本按四次交替顺序成组。不要用归档重编码程序的速度推测原生编码耗时。

## 第二条码长核验和曲线分解

在两套编译结束后，`native_path.py` 分别链接两个实际 EncoderLib，按观测记录恢复每个常规位的概率状态，由项目原写入器执行整数区间划分、进位、终止和字节补齐。它不改变待测程序。计时选择相同输入反复重放调用，单独报告每个常规位的增量时间。

```bash
python3 -B "$t/native_path.py" --index "$r/inspection"
python3 -B "$t/transfer.py" --report "$r/inspection"
python3 -B "$t/transfer.py" --report "$r/inspection" --ce
python3 -B "$t/summary.py" --report "$r/inspection" --partial
```

完整时耗组可用 summary.py 的 `--timing` 汇总。全部 CE 样本齐全后去掉 `--partial`。transfer.py 依据两条质量节点完全匹配的 PCHIP 曲线分解有限变化，并核对 2000 组随机输入和一个负权反例。

## 整数字节的后缀归因

在完成 tools.sh、report.py、transfer.py 和 summary.py 后运行下列命令。测试程序先完全重编所有小例切口。真实数据使用两次反向位移递推，分别按相反顺序替换分区。

```bash
"$r/suffix"
python3 -B "$t/suffix.py" --report "$r/inspection"
```

若主面板还不完整，可加 `--partial` 只核对已有位数，不以部分样本推算上下文对完整 CE 的百分点贡献。

## 探索性终止编号

在同一个工程上，独立构建值 5。当前 4 号程序不支持 5 号 SPS。末端方案要求单切片单子流且可读完整载荷。不要把这个私有码流交给标准解码器。数学证明、传输字节计数和方法限制见 `ATG_E42_Terminal_20261214.md`。

```bash
r=runs/atg_e4_20261214
t=scripts/atg_e4
bash "$t/build.sh" 5
bash "$t/tools.sh"
python3 -B "$t/build_trace.py" --base build/atg_e42-on --out "$r/e42"
"$r/e42/tail"
python3 -B "$t/native.py" --bin build/atg_e42-on/bin --out "$r/e42/native" --seq BQMall --skip 64 --frames 4 --qp 32 --mode 5 0
python3 -B "$t/adaptive.py" --direct "$r/e42/native/LB_BQMall_s64_f4_q32"
```

在已有 56 对数据和 inspection 主表的情况下，用冻结轨迹核验每一个选择器。以下步骤不执行像素搜索。若只跑部分可用样本，用 prefix.py 和 tail_summary.py 的 `--partial`，在 adaptive.py 上可用 `--key` 选择指定点。输入的 CE_points.csv 必须存在。

```bash
python3 -B "$t/adaptive.py" --report "$r/inspection" --force-all
python3 -B "$t/prefix.py" --index "$r/inspection"
python3 -B "$t/tail_summary.py" --index "$r/inspection"
```

显式前缀是匹配模式集合的可逆封装对照，未冒充原生应用的输出。探索性用时另测，不能复用主方案的数值。脚本 timing.py 的 `--depth 5` 使用独立输出目录，解码 6 组，编码指定 `--blocks 1`。全程使用同一可用逻辑核。完整计时比对要关闭断点和审计。

## 短帧推测与检查

完整主表生成后，`envelope.py --report` 核算不同负权质量和单点漂移情景，`project.py --report ... --dest ...` 汇总第一帧、尾窗重加权和按视频分组的重采样。它们不把假设数据写回实测台账。补充试验的 `sequence_order.py --terminal` 按首批记录的 39 点和后完成的 17 点分列。后完成点也来自本轮七条视频，不能当成新片源盲测。

完整主面板与终止版本还可以在原始视频和对应编码日志齐全时用 `audit_results.py` 复核。只拿到增量包时，使用下列两条命令检查随包的小表，不需重新编码。

```bash
python3 -B scripts/atg_e4/quick_check.py
python3 -B scripts/atg_e4/check_tail.py
```
