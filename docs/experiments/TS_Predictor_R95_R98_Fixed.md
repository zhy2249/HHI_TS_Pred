# R95 至 R98 · 固定决策的实际码率、时耗与组内偏差

研究分支 `codex/ts-r85-ra-support`。沿用重训练 Current `0b22a34`，冻结 R82 快版 `ebe9fa1`。R95 是 [R92](TS_Predictor_R91_R94_CBF.md) 的等价实现，SPS 仍为 92。R96 是复核工具。R97 和 R98 仅用于诊断，均未分配语法。短窗以外不运行任何序列。目标是保持 LB 同时提高 RA，当前覆盖不足以认定两组收益相当。

## 计算开销和实现

[R95](../../lean/TSPred/EvidenceTable.lean) 将按分数差查表的少数权重一次预制，保留饱和、符号和 1/128 位舍入。设 W 为 2²⁴，旧分割对 64a+32、64b+32 按权重 W−w、w 混合，先加 W/2 再整除 W，最后右移六位。化简后整除 W 的分子为 (W−w)a+wb+W/2+W/128。最后一项不能遗漏。Lean 证明了等价和中间量范围。带 UBSan 的独立 C++ 核对通过 1,638,403 个分数和 13,098,492 个混合样本。[程序与命令](results/r95_evidence/build.json) · [检查源码](../../scripts/ts_r95_exact.cpp)

第一种比较固定 R92 码流，仅切换解码程序。R95 对 R92 的 64 对中有 36 对更快。7 个 33 帧窗共 99.423%，65 帧窗 98.901%。最慢的 BQSquare QP37 为 102.716%。[原始配对](results/r95_evidence/first/pairs.csv)

第二种比较在同一 R95 非插桩解码器内切换 Current 和 R92 码流。每窗固定同一核，预热一对，再做八对交替顺序，逐帧验签。8 个 33 帧窗 CPU 时间之和比值 100.346%，独立的 65 帧窗 100.510%。RaceHorses QP32、BlowingBubbles QP37、BQSquare QP37 分别为 101.116%、101.412%、102.060%。同一程序禁用工具控制了 ALF 和编译选项，不能代表重训练程序的所有编译差异。比例以总秒数为分母，重复内容较多，未作全组复杂度承诺。[逐窗](results/r96_fixed/timed9/points.csv) · [配对次序与秒数](results/r96_fixed/timed9/pairs.csv)

## R96 从真实 Current 直接核价

只对不改变搜索、重建和语法决定的最终熵编码方法使用。接收端先按原始行读取重训练 Current，另一路维护目标版本实际的参考图、幅度网格、原生上下文、后验和符号预测，重放其算术编码。原始算术段需逐字节复现。每个 CTU 对延迟符号检查同一上下文内的位次序。重写版本和 SPS 后重新封装和转义，按码流核费。使用独立普通 R92 解码器，检查各层开关及每帧三个分量 MD5。[固定轨迹证明](../../lean/TSPred/FixedTrace.lean) 给出原生模型在每个上下文上的投影以及稳定延后时的出口等价。该证明不保证改序后的实际区间等价，区间和字节由重放检验。变更量化、搜索或参考图的算法须单独验证反馈。

在固定局部失真下，每 CTU 的 ΔJ/λ 等于该 CTU 的分数位差，跨 CTU 聚合前分别除以各自 λ。实际写端 BlowingBubbles QP37 相对 R82 为 −91.336 分数位、−96 实发位，见 [R92 写端](results/r92_causal/writer_j/identity.json)。对 Current 直接核价时，逐族求 Q15 费用差，除以 32768 后加实际 SPS 增量作为预测。实发等于重归一化、尾部对齐、转义和 SPS 的位差之和。局部误差不会按固定比例转成码率。先用当前实际位数恢复各 QP 的码率和十六进制质量，再按各分量共用质量坐标积分，最后 6:1:1 加权。积分差由 Lean 检查有理数部分，实数对数与指数使用脚本。

首批 8 窗 296 图，16 条输出与原 R82 和分阶段 R92 均一致，其中 10 条由正常写端核对。R92 的单点预测平均绝对偏差 0.012345 个百分点，最大 0.021936。BQSquare 起点 96 的 33 帧四 QP 预测 −0.20023%，实际固定决策 −0.19099%，该素材有一个训练点。新增独立 BlowingBubbles 起点 256 的 33 帧 QP32 预测 −406.33 位，实发 −432 位，单点 −0.16452%，未形成另一条曲线。[逐点](results/r96_fixed/audit8/points.csv) · [逐族费用](results/r96_fixed/audit8/families.csv) · [曲线](results/r96_fixed/audit8/curves.csv) · [新增点](results/r96_fixed/bbl32/points.csv)

低延迟配置没有重排，R92 保持 R82 语义。旧项目 29 个 32 帧点直接从重训练 Current 生成 R82，与独立保留码流逐字节相同。普通接收端 928 帧重建一致。16 个 C 点及 11 个 E 点中，按相同起点与长度组成 4 条曲线。另 2 个 D 控制点不计入。相对 Current 的 6:1:1 依次为 BQMall −0.11483%、BasketballDrill −0.18343%、FourPeople −0.18176%、KristenAndSara −0.12700%。等权均值 −0.15175%，预测差绝对值最大 0.00495 个百分点。B 类未纳入此表，不替代 B/C/E 总体。[码率和 PSNR](results/r96_fixed/lb29/points.csv) · [四条曲线](results/r96_fixed/lb29/curves.csv) · [普通接收](results/r92_causal/lb_reception/read.csv)

## R97 和 R98 的负结果

对无 NST 的普通变换显著位，将栅格原点与两条正轴上的第一点比较。常量偏移在线性变换中的响应等于行和乘以偏移，零和行不变。对关于零对称且随绝对值不增的整数质量，偏移增加时静默区质量不增。[R97 证明](../../lean/TSPred/OriginContrast.lean) 不含真实 DQ 选择和舍入，不能直接推出实际赔率。沿用两个既定 RA 开发窗，逐族用匹配赔率单调估计。BasketballPass 色度增加约 13.45 分数位，说明共同的偏置未能迁移。[开发和复核](results/r97_origin/first/prices.csv)

[R98](../../lean/TSPred/GeometricContrast.lean) 通过交叉乘积消除共同赔率因子。相对赔率 K 按原点与两轴的 1:2 几何约束分为 K^(2/3) 和 K^(−1/3)，用三次方整数比较唯一确定投影行。几何数目与实际显式符号命中数可有差别。Lean 核对了亮度 41,824 和色度 2,466 个事件的价格，另做开发窗留一。九窗在固定 R92 头下，R97 合计 −40.375 分数位而实发 +16 位，R98 每窗分数费都降低，合计 −30.728 位而实际仅 −8 位，2 胜 6 平 1 负。BasketballPass 归一化 −3 位、尾部 +19 位。没有新版本信令、未导出候选码流，故仅作为偏差诊断，不采用这两项。[核对](results/r98_transfer/first/identity.json) · [算术费用](results/r98_transfer/mirror/costs.csv) · [Lean 检查](results/r98_transfer/proofs.json)

## 复现和恢复

在此工作树根目录使用已签收的原始数据。按 [构建身份](results/r95_evidence/build.json) 重建时工具通过宏启用，默认源码配置不变。已存在的镜像无需再次构建。以下示例的 OUT 指向新的空目录，OLD 指向保存旧 LB 回执的工作树。首批名称直接来自冻结的逐点表，避免顺序变更。

```bash
OUT=$(mktemp -d runs/r96_check_XXXXXXXX)
OLD=/home/zhy/HHI/HHI_TS_decoder_r20
mapfile -t NAMES < <(awk -F, 'NR>1 && $2==92 {print $1}' docs/experiments/results/r96_fixed/audit8/points.csv)
python3 -B scripts/ts_r96_report.py "${NAMES[@]}" --out "$OUT/audit8"
python3 -B scripts/ts_r96_lb.py --old "$OLD" --out "$OUT/lb29"
python3 -B scripts/ts_r98_transfer.py "${NAMES[@]}" RA_BlowingBubbles_s256_n33_q32 --out "$OUT/contrast"
taskset -c 4 python3 -B scripts/ts_r96_time.py "${NAMES[@]}" RA_BlowingBubbles_s256_n33_q32 --work "$OUT/timed" --out "$OUT/time9"
python3 -B scripts/ts_short_status.py
python3 -B scripts/ts_short_status.py --boot current
```

新的诊断构建可用 `python3 -B scripts/ts_r96_fixed.py --build --work runs/ts_r96/ordered`，要求目录下无旧 mirror，已有回执不可复写。新 Current 点可用 `ts_r96_report.py` 生成两版本，若已有真实写端，自动核验。R97 需用 `ts_r97_origin.py --build` 提取，R98 的 `ts_r98_wire.py --build --work` 可在新目录重编核价。所有检查点任务仅用于码流与质量核验。监测记录按系统启动期分开。断开前一次没有镜像写入，另一次只有一个写入；未观察到 OOM，不归因于内存或写入。[资源记录](results/r96_fixed/restores.json)

## 给脚本窗口的交接单

1. 目录 `ts_r95_fixed`，本分支编解码源码 `6676960`、固定决策工具 `cd2c3be`，诊断 `75ea2d9`，方法见本文。
2. 先核验 Current 和冻结 R82，再测 R95。保持 `JVET_BJUT_TS_R82=1`、`JVET_BJUT_TS_R92=1` 以及中间宏的默认继承，清除 TS 模式环境变量。RA 双端 R92 enabled=1，LB R92 enabled=0、R82 mask=7。
3. 正式 Current 为 `0b22a34`，冻结 R82 为 `ebe9fa1`。同程序计时关闭工具使用 `TS_R82_MODE=0`，要求输出与正式 Current 字节相同。
4. 范围为 audit8 与 bbl32 表中的 9 个 RAeu 点，每点各一份 Current、R82、R92。LB 按 lb29 原 29 个 LBeu 32 帧窗口复核，D 仅作控制。
5. 按 build.json 编译无插桩版本，逐图核对 MD5 和十六进制 PSNR。参照本节命令采集费用、程序和码流指纹、CPU 秒与峰值内存。检查点写入串行。
6. 原始结果在 runs 下隔离，回传逐点、分量、曲线、退化和计时表。固定轨迹和普通编码分别标识。
7. 只做授权短窗。缺 QP 不算 BD，不启动全帧或外部作业。提供实际核验日志和复现命令。
