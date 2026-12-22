# TQ10　可恢复表示自由度与低频变换基

**本轮保留 Current。** 在八个 LB 留出点，按旧局部误差投影计算，X2 等权节省 0.00481%，合并码量后损失 0.00142%。固定选择后换用旧滤波误差，Q12 实现投影损失 0.01640%。同一个方案达到 0.20% 收益和 2% 以内额外复杂度的目标未证实。没有新增实际编解码结果。

本轮首先让新的变换基提供能用同一解码规则识别的廉价替代，然后计入原赢家损失、联合补偿和复核成本。四态出口分别从 1441 套基中选取一套，每个帧内外类别约有 4.31 万亿张表。对普通 DCT 子集、限定价格与末位置的同一模型，LB 留出八点的事后最优值介于 0.00926% 与 0.01097%。不约束其它量化表示或真实闭环。

## 阅读索引

- [01 结论](01_results.md) · [02 样本](02_inputs.md) · [03 有效自由度](03_math.md) · [04 决策价值](04_price.md)
- [05 联合补偿](05_dq.md) · [06 基的构造](06_design.md) · [07 信号与价格](07_signal.md) · [08 候选求解](08_search.md)
- [09 联合标签](09_cooperate.md) · [10 信令与对照](10_compare.md) · [11 选基](11_protocol.md) · [12 算例与接口](12_method.md)
- [13 逐点结果](13_retained.md) · [14 归因](14_attribution.md) · [15 上界证明](15_bound.md) · [16 共享表定量边界](16_certificate.md)
- [17 稳定性](17_stress.md) · [18 计算决策](18_decision.md) · [19 资源预算](19_cost.md) · [20 核验](20_proof.md)
- [证据及逐点索引](../results/atg_tq10/README.md) · [TQ1](../atg_tq1/01_foundations.md) · [SIR](../atg_sir_shared/02_theory.md) · [TQ6-PD](../atg_tq6_pd/README.md) · [TQ8](../atg_tq8/03_recover.md) · [TQ9](../atg_tq9/README.md)

## 脚本需求交接单

1. 轮次 TQ10，延续文档分支 codex/atg-tq7，前序提交 1dc2bcb。离线分析已完成。
2. X2 为受收益约束的自由度选基，X1、X3 为对照，另有无约束及事后上界。没有 HHI 选组宏或新码流。
3. 重训练 Current，源码树 6d0082bf83a83b4e286d80cffacb7cd1a6adaa93。仅使用历史数值。
4. LB_HIGH 32 帧 21 个点，RA_HIGH 33 帧 5 个点，帧起点及 QP 见[清单](../results/atg_tq10/cases.csv)。
5. TQ10-materials.zip 中的 Python、独立 C++ 数值程序与 Lean 4.36.0。无需采集或编译 HHI。
6. 按原窗口分母登记代理节省、价格与预算，不写实际 BD-rate，不补点。
7. 只归档。没有待运行任务，不启动编解码、重放或计时，DQ8 保持暂停。
