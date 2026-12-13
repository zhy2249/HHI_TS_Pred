# RA 残差概率工具的复现入口

[算法说明](../../TS_Predictor_R86_R90_RA.md) · [四 QP 结果](bqs4/curves.csv) · [单点明细](bridge7/points.csv) · [实际写端 J](writer_j/identity.json)

## 版本与普通编解码

以 `codex/ts-r85-ra-support` 的 `01c4638` 为 R89 源码身份。对 R82 快版的源码差异见 [SHA256 清单](patch.json)。`JVET_BJUT_TS_R82` 保持默认值 1，R89 单个宏继承启用 R87、R86 和 R85。为避免破坏既有签收目录，以下构建假定在新工作区执行，`build/r89` 及 `runs/ts_r89/native` 尚未注册。设置源宏后也可以使用普通 CMake，程序输出路径与下面隔离构建不同。

```bash
cmake -S . -B build/r89 -DCMAKE_BUILD_TYPE=Release -DNX2_TOPLEVEL_OUTPUT_DIRS=OFF -DNX2_ENABLE_LINK_TIME_OPT=OFF -DCMAKE_CXX_FLAGS=-DJVET_BJUT_TS_R89=1
cmake --build build/r89 --target EncoderApp DecoderApp --parallel 2
python3 -B scripts/ts_r85_j.py --build build/r89 --dest runs/ts_r89/native --revision 01c4638
```

普通 R89 候选可在包含新版测试脚本的工作树使用已签收的程序。在测试输入目录中使用 GB 级 YUV 原件。脚本核验程序、视频和配置 SHA256，拒绝指定范围以外的帧数。若程序在另一工作树签收，传入对应的绝对路径。

```bash
python3 -B scripts/ts_r85_point.py candidate RA BlowingBubbles 256 33 37 --bin runs/ts_r89/native --out runs/ts_r89/points --expect-version 89
python3 -B scripts/ts_r85_point.py candidate LB BQMall 256 32 37 --bin runs/ts_r89/native --out runs/ts_r89/points --expect-version 89
```

本地 R89 的联合 J 插桩使用相同源码对象，替换三个 EncoderLib 编译单元。它按 CTU 输出 Q15 分项和搜索代价，不参与复杂度计时。

```bash
python3 -B scripts/ts_r85_j.py --build build/r89 --dest runs/ts_r89/observed_writer --revision 01c4638 --audit --joint
python3 -B scripts/ts_r85_point.py candidate RA BQSquare 96 33 37 --bin runs/ts_r89/observed_writer --out runs/ts_r89/points --expect-version 89
python3 -B scripts/ts_r89_j_check.py RA_BQSquare_s96_n33_q37 --out runs/ts_r89/normal_report
```

## 恢复既有签收数据

每个 `runs/ts_r*/points` 的 `ok.json` 指向独立尝试，`wire/<窗口>/ok.json` 登记实际重编码的文件，`received/ok.json` 登记正常解码。先按 [R85](../r85_bracket/README.md) 获得 Current、R82 点和原始观察器。R86、R87、R89 的编译目录依次使用 `build/r86`、`build/r87`、`build/r89`，宏号和 `runs/ts_r*/native` 目录一起替换，原提交依次为 `5c0e16e`、`c850176`、`01c4638`。每次先在算法提交对应的工作树封存程序，再用最新的分析脚本。不能将不同的源码树登记成旧版。观察器必须与对应编译目录的结构布局一致。

四个初期点用下列命令顺序取得。重复时用新的输出目录。旧的地址、主机、运行时间和新生成的输入回执不应冒充同一结果。

```bash
export OPENBLAS_NUM_THREADS=1 LEAN_NUM_THREADS=2
dev=(RA_BQSquare_s96_n33_q32 RA_RaceHorses_s160_n33_q32)
validation=(RA_BlowingBubbles_s256_n33_q37 RA_BQMall_s256_n33_q37)
batch=("${dev[@]}" "${validation[@]}")
(cd lean && lake build TSPred)
python3 -B scripts/ts_r86_probe.py --build "${batch[@]}"
python3 -B scripts/ts_r86_boundary.py freeze
python3 -B scripts/ts_r86_boundary.py wire "${batch[@]}" --out runs/ts_r86/prices
python3 -B scripts/ts_r86_receive.py "${batch[@]}" --out runs/ts_r86/checked
python3 -B scripts/ts_r87_probe.py --build "${batch[@]}"
python3 -B scripts/ts_r87_pool.py freeze --out runs/ts_r87/fit
python3 -B scripts/ts_r87_wire.py --build "${batch[@]}"
python3 -B scripts/ts_r87_chain.py receive "${batch[@]}"
python3 -B scripts/ts_r89_probe.py --build "${batch[@]}"
python3 -B scripts/ts_r89_wire.py build
python3 -B scripts/ts_r89_wire.py recode "${batch[@]}"
python3 -B scripts/ts_r89_wire.py report "${batch[@]}" --out runs/ts_r89/report
```

R89 和 R87 的评分表使用仓库已冻结的整数。R89 若需从零重新核验训练，使用 `scripts/ts_r89_pool.py freeze` 和新的结果根目录，切勿覆盖冻结的来源哈希。新增窗口只需读取冻结表，按以下顺序重放及复算。下例的四个 QP 分别要求同起点 Current 与 R82 的 33 帧签收。

```bash
for qp in 22 27 37
do
  name="RA_BQSquare_s96_n33_q$qp"
  python3 -B scripts/ts_r87_chain.py replay "$name"
  python3 -B scripts/ts_r89_wire.py recode "$name"
  python3 -B scripts/ts_r89_wire.py receive "$name"
done
python3 -B scripts/ts_r89_bridge.py RA_BQSquare_s96_n33_q{22,27,32,37} --out runs/ts_r89/four_qp
```

配置、程序和输出状态不一致时脚本拒绝拼接。研究期运行只复用已有实测点。组级 QP 曲线要求片段长度和起点一致，分别积分三个分量。每条曲线都要核对正常接收记录，单 QP 行仅列对照率和质量。
