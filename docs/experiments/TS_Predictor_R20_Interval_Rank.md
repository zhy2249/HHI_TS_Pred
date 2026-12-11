# R20 · 由两侧因果幅度和稀疏先验确定的解码秩

## 参考身份与验收

2026-12-11 从上级项目 `codex/ts-predictor-retrained-cabac@0b22a341c7b58a517e5e0b04b990b9e24abf59ad` 建立专用工作树 `codex/ts-decoder-r20`。已 fetch 并核对上述本地和远端分支；该提交的编解码源码为 `e25ebd60e3df3680aa1dcb394b9f1078ea0d84da`，源码树 `6d0082bf83a83b4e286d80cffacb7cd1a6adaa93`。重训练上下文初始值及 DepQuant 等修正按上级作为整体使用。独立上传原版、分支 Current 编解码器的四个 SHA 已重新核对。本轮正式测试记录沿用上级工作树的已提交更新；其未提交脚本、工作簿和原有独立 Lean 目录均保留在原位置。R19 归档属于 12 月 1 日锚点，单独保存。[上级的原版、开关及码流审计](TS_Predictor_Retrained_CABAC_Anchor_20261211.md)

正式目标沿用 LBeu C/E 七序列全帧四 QP。每序列先算三个分量 BD-Rate，再算 (6Y+U+V)/8，七序列等权平均 ≤ −0.08%。将时间目标按较严口径解释为编码和解码两项分别相对重训练 Current <101.00%，相同配置、关闭观察、同机匹配 CPU 时间。全帧由用户执行。每次测试前先核对上级分支引用与源码树，有新提交时先分清文档和码流语义的变化，同一对照批次固定已验收的程序指纹。

## 冻结的数学问题

设 (a) 是当前非零量化系数的绝对值，(l,u) 是已经恢复的左、上系数绝对值，缺边补零。对普通 TS 使用整数能量

    E(a) = a + |a−l| + |a−u|.

第一项描述稀疏幅度，后两项描述水平和垂直连续性。若量化幅度的条件权重随这一能量降低（例如三个同尺度双边几何因子的乘积），所有尺度参数都给出同一排序。按 (E(a), a) 递增赋秩，较小的幅度在同能量时先取。重排的对象是整个正幅度字母表。等价的交换代价是两项频数差乘两项码价差。在“高频对应低能量、低秩码价不高于高秩”这两个条件下，任意一对依次赋价都不会被交换改进。真实 CABAC 的概率、常规 bin 预算和跨块状态可能打破条件，必须单独检验 J。

固定变换动态范围 15，正幅度公共上界 M=32767。把邻居截入 [1,M] 只改变能量常数。设 m 是两个截断值中较小者，h 是较大者。以 m 为中心，左侧第 d 个整数的相对能量为 d，右侧第 t 个整数的相对能量为 t+2·max(0,t−(h−m))。依能量归并左右两支便得闭式正、逆映射。有限上下界参与计数；零与负极值幅度 32768 各自保持原值。若一个邻居为 0 或 1，次序就是自然幅度次序。实现只含整数加减、比较和常数除法。无搜索表及训练参数。[可执行 Lean 规格与证明](../../lean/TSPred/IntervalRank.lean)

原生 TS 分组扫描中，L/U 均已恢复。Writer/估价器的三遍从已定系数计算同一秩，Reader 先按原语法读秩，在第三遍对普通路径反排；符号、CG 清零、CF0 旁路、BDPCM 和超出数值域的状态走各自原有路径。两端同用 SPS 扩展索引 1 的存在位。该位属于本项目的实验语法，旧播放器的未知扩展处理无法保证正确重建。SPS 原没有扩展时新增 8 个标志位，已有扩展时复用同一组 8 位，净增 0 个 RBSP 语法位；NAL 防竞争字节和参数集重复带来的实发差异需逐流核算。每个 TU 的额外模式信令为 0。

源代码总开关 `JVET_BJUT_TS_R20` 默认 0，编入 1 的编码器默认启用，可以用 `TS_R20=0` 关闭。解码器根据每个生效的 SPS 自行选择。量化器在原来的单次 TS-RDOQ 内给原候选定价。对相同入口和已定邻居，保留 Current 的上探门槛及候选集合；各位置因先前决策反馈而进入不同状态的可能性仍在。DepQuant 沿用上级实现。

## 冻结的首次 J 筛选

设计、Lean 证明和原生纯函数差分通过后才读 J。先用重训练 Current、LBeu、32 帧与 QP27，在开发点 BasketballPass 96–127 及 BQSquare 96–127 对照。只采集实际写出的各分量非 BDPCM TS，保持同一最终 q、失真、符号、真实 TU 入口 CABAC。两次调用原生残差估价器，开概率更新，各自走完整 TU，分别累计估计位。固定 q 时逐 TU 的 ΔJ/λ 正好是 ΔR，对不同 λ 不直接相加原始 J。另按整段实际总位数归一化，并单列 SPS 开销、分量、去首图和 TU 次数。最多输出每图每分量一行及有界实态样本。此项只提交 Current，同时核对独立参考和解码 MD5。只在两条开发素材均省位时扩展冻结的独立点 RaceHorses 160–191、BlowingBubbles 256–287，先 QP27，必要时两组各加 QP32。未通过的具体机制保留逐素材正负结果。真实提交及全帧交接需另行判断收益量级、同步及耗时。[研究记录](TS_Predictor_Experiment_Log.md)

## R20 冻结程序的验证与结论

算法提交 `f98ec7a04c97fa158cf9d873765f960091e2a1f6`。100 组 (L,U) 各枚举 0–32768 的 32,769 个值，用完全独立的能量排序校验原生正向和逆向。8,800 行送入 Lean，1,732 行秩改变，人工改错一行被拒绝。实际编码的 BQSquare 候选比特流通过具备 R20 能力的解码器逐图 32/32 MD5；同一解码器自动读回普通 Current。关闭能力的本分支解码器在 R20 的 SPS 处明确拒绝，在普通 Current 上通过 32/32。该流的 SPS 从 144 增至 145 字节，重建出的标志位、字节对齐和防竞争字节逐字节吻合。独立截取真实 Reader 的 61 组 976 个位置，Lean 复算了两遍结束位置、组出口预算、整数前缀、Rice 余数、传送秩和幅度。三个 cutoff 0、2、10 分别覆盖 131、348、497 个位置。[三遍规格](../../lean/TSPred/IntervalSyntax.lean) · [逐组检查器](../../lean/CheckR20Groups.lean)

两个开发点的 Current 观察流与独立重训练上传版逐字节、分图比特、十六进制 PSNR 及解码 MD5 相同。以下数值是固定已发 q 的 ΔJ/λ，正值表示 R20 多用估计位；未加入 SPS 开销。

| 序列，QP27，96–127 帧 | 实发 TS TU 数 | 全段等效比特差 | Y / U / V | 去首图差 | 差占实际图像比特 |
|---|---:|---:|---|---:|---:|
| BasketballPass | 122 | +19.7422 | +23.2331 / −1.7988 / −1.6921 | +21.4431 | +0.00601% |
| BQSquare | 1,354 | +15.1636 | +15.1636 / 无色度 TU | −3.1315 | +0.00464% |

两条各自均未通过预定的开发门槛，R20 停在开发阶段。BQSquare 正常启用的功能测试仅有一个 QP 和一个区间。编码 CPU 为 453.136 / 453.683 秒，单次解码 0.614 / 0.671 秒（R20 / 锚点），两个程序在不同固定核运行，结果仅作功能点读数。正式 BDR 和 <1% 的计时条件尚未鉴定。[逐图和各分量](results/r20_interval/development/grouped.csv)

实测 64 个配对图像共同覆盖 1,476 个 TU。以独立 Current Reader 再次按 POC 和分量计数，所有单元与 J 收据相等。真实系数样本两条分别 95 和 128 个。初次私有组回放把两个标准输出流合并，出现行交错；分别保留 stdout/stderr 后重新解码，采用以上 61 组数字。编码主观察的行数、TU 人口另行核过。[程序、校验及运行数据身份](results/r20_interval/verification.json)

### 本机复现

从工作树根目录执行。R20 默认 CMake 构建使用单独的输出根。以下命令以 BasketballPass 为例，BQSquare 使用相同长度和 QP。参考程序目录应含上级独立归档实际验证过的 EncoderApp 和 DecoderApp；脚本按登记指纹校验。观察与参考的原始命令均随对应 `ok.json` 保存。

```bash
git fetch origin refs/heads/codex/ts-predictor-retrained-cabac:refs/remotes/origin/codex/ts-predictor-retrained-cabac
git rev-parse codex/ts-predictor-retrained-cabac origin/codex/ts-predictor-retrained-cabac
(cd lean && lake build && lake env leanchecker TSPred.IntervalRank)
cmake -S . -B build/r20 -DCMAKE_BUILD_TYPE=Release -DNX2_ENABLE_LINK_TIME_OPT=OFF -DNX2_TOPLEVEL_OUTPUT_DIRS=OFF -DCMAKE_CXX_FLAGS=-DJVET_BJUT_TS_R20=1
cmake --build build/r20 --target EncoderApp DecoderApp --parallel 5
ref=../HHI_TS_pred/build/retrained-cabac-20261211-verified/reference-bin
for seq in BasketballPass BQSquare; do
  python3 scripts/ts_r20_window.py reference "$seq" --videos /home/zhy/videos/classD --bin "$ref"
  python3 scripts/ts_r20_window.py shadow "$seq" --videos /home/zhy/videos/classD --bin build/r20/bin
done
python3 scripts/ts_r20_window.py apply BQSquare --videos /home/zhy/videos/classD --bin build/r20/bin
python3 scripts/ts_r20_results.py BasketballPass BQSquare --out runs/ts_r20/rebuilt_j
```

## 给脚本窗口的交接单

1. 轮次 `ts_r20_interval`，分支 `codex/ts-decoder-r20`，输入锚点和规格见本文。
2. 对照为重训练 Current，候选为 R20；定型后的同 q 观察仅写出 Current，正常候选由 SPS 启用。
3. 正式参考采用同版重训练 Current；LBeu1/2，R19 只作历史线索。
4. 先按本文的 32 帧开发与独立门槛筛选。正式 C/E 七序列四 QP 的 56 点在 J 及性能证据满足后交用户决定启动。
5. 保留配置、二进制及输入 SHA、总比特、分量与逐图汇总、正负差额、两端 MD5，控制样本量。
6. 本地观察保存于 `runs/ts_r20/`；正常码流及正式报告按站点约定分目录，逐序列分量、加权指标与两侧时间分别回传。
7. 上级分支更新先核对，本轮设计后测 J，全帧任务由用户启动。
