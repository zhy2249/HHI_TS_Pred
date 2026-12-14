# R132　单次调整 CABAC 子区间能回收多少费用

2026-12-14。R131 在两个开发序列的 QP37 各比 R126 多 8 位。[逐图实发](results/r131_scale/fixed_c12/pictures.csv) 给出 BQMall 的重归一化及收尾差值 0、+8 位，BasketballDrill 为 −13、+21 位。对应 skip 价格分别少 4.48 和 14.92 位。问题是固定输入状态后，只改一格宽度可能带来多大的局部期望改善。

## 模型和适用范围

取 [R131 的整数概率行](../../source/Lib/CommonLib/TsBracketOdds.h) j，折叠为 m=min(j,511−j)，对 64≤r≤510 的输入区间，原 LPS 宽度 w=1+⌊rm/512⌋。保持 MPS 身份，允许宽度 u 在 [1,⌈r/2⌉] 中移动至多一格。假定当前行已经校准，LPS 概率为 p/1024，p=2m+1。取与 [C++ 账本](../../scripts/ts_r78_account.h) 一致的整数势函数 L，奇数采用四舍五入后的 32768 log₂，偶数由减半精确递推。局部期望代价的整数分子为

    C(r,m,u) = 1024 L(r) − p L(u) − (1024−p) L(r−u)

[Lean 规格](../../lean/TSPred/RangeStep.lean) 证明原宽度和邻宽度合法，两个分支的重归一化结果仍在域内，任意允许的单步节省不超过三个可选宽度中最大节省，以及逐事件界如何累加。给定一行，先取 r≥256 的最大节省 U(m)，再在 r<256 的所有行取最大正超额 v。若 n 为本次 R131 相对 R126 换行数，s 为所有显式 skip 中短区间数，使用 Σ U(m) + min(n,s)v。只有换行者进入求和。短区间计数覆盖更广，因此该界可以偏松。

[状态核验](../../lean/CheckRangeStep.lean) 对表中全部 447×256 个组合逐一穷举并检查两类极值。v=195260，换算为位要除以 2²⁵。[脚本](../../scripts/ts_r132_range.py) 按实际行、事件值、每图 Q15、算术终态和短区间计数交叉检查，按 65 位十进制精度重建整数对数表，并检查 binary64 舍入。Lean 只证明整数比较和累加，真实对数舍入由数值检查覆盖。lake build TSPred 通过。envelope、partition 只依赖 Lean 的 propext、Classical.choice 和 Quot.sound。新增两项 Python 检查覆盖极端行、短区间、奇数上界和移位。

## 定量判断

[逐点](results/r132_range/first/windows.csv) · [每行上界](results/r132_range/first/caps.csv) · [核验指纹](results/r132_range/first/identity.json)。C 类 12 个 33 帧点合计有 71068 个换行位置，所有 skip 中 51 个短区间。大区间部分 5.586 位，附加项 0.297 位，合计上界 5.882 位。BQMall 与 BasketballDrill 的 QP37 分别 0.271 和 0.312 位。B 类 Cactus 33 帧单点 1.043 位，BQMall 65 帧单点 0.528 位。重叠区间分开计算。

这里只改变当前事件的区间评估，不递推其它输入区间，不改变后续行和封装。中点校准尚无普遍保证。没有对实发位差、整条编码链或 BD-Rate 作界。该结果降低了只调整单格宽度的研究优先级。后续转向解析概率残差，保留 R131 原始区间和收尾。

## 给脚本窗口的交接单

1. 实验目录 ts_r131 下复用固定轨迹，派生记录在 r132_range。分支 codex/ts-r85-ra-support。
2. 仅诊断，无新增宏、无候选码流。使用 R131 65e17ae 已签收读端。
3. 对照 R126 de2720b，Current 0b22a34，R82 ebe9fa1。R131 实际价格及账本逐图匹配才接受。
4. RA C 33 帧 12 点，B 33 帧 1 点和 C 65 帧 1 点单列。无 D，无全帧。
5. lake build TSPred.RangeStep 后执行 python3 -B scripts/ts_r132_range.py，按 windows.csv 首列传入窗口并用 --out 指定新目录。
6. 核验 114432 个状态组合、82463 个换行事件及原始输入回执，保留 windows.csv、caps.csv 和 identity.json。
7. 不启动计时和编码批次。仅输出局部期望费用上界，不计入 BD-Rate 汇总。
