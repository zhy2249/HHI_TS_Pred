# TQ8　基于可恢复表示自由度的变换与联合量化设计

[数值证据与逐点表](../results/atg_tq8/README.md) · [TQ7](../atg_tq7/README.md) · [原路径保留研究](../atg_dq_retention/README.md) · [原三元组构造](../atg_dq_retention/07_pair.md)

**建议只保留 P2 作为理论候选。** 四状态 DQ 中，两个隔位的单位脉冲可以用同一个状态出口，脉冲所在位置区分两个恢复动作。保持共同尺度，只按入口相位改变差分间距。在位置和符号等价定价时，可以复用位置比较，唯有与其它路径的竞争必须重算。

六个短窗的有限模型中，固定旧模型赢家损失 0.19221%，在新格点下重新比较收回 0.24209%，相抵毛值 0.04987%，再假设每窗口有 24 bit 版本费则为 0.03212%。这些是局部等效估计，没有相应的真实 BD-rate。成本和收益尚不支持完整工程化。本轮仅用纯数学推导、Lean 和历史数值分析，未调用编解码器或重写码流。

## 阅读顺序

- [01 问题](01_aim.md) · [02 证据层次](02_sources.md) · [03 共同答案](03_recover.md) · [04 切换价格](04_price.md) · [05 联合补偿](05_pool.md)
- [06 状态分离](06_state.md) · [07 共用映射实证](07_choice.md) · [08 二点判据](08_geometry.md) · [09 最优方向](09_envelope.md) · [10 选择偏差](10_selection.md)
- [11 联合脉冲](11_pulse.md) · [12 P2 与 P4](12_rule.md) · [13 复用](13_reuse.md) · [14 递推与穷举](14_trellis.md) · [15 归因](15_prices.md)
- [16 迁移](16_windows.md) · [17 价格风险](17_sensitivity.md) · [18 预算](18_budget.md) · [19 Lean 与算例](19_lean.md) · [20 建议](20_proposal.md)

## 理论依据

历史原始推导位于 65a9d07 的 docs/experiments/atg_e5、atg_e6_a1、atg_e7_a1。参见 [ATG 视频研究](../ATG_Video_Coding_Theory_20261214.md)、[TQ1 理论适用范围](../atg_tq1/01_foundations.md)、[E11 表示覆盖](../atg_e11/01_representation.md)、[TQ4 共同选字](../atg_tq4/07_selection.md)、[SIR-A 条件价值](../atg_sir_shared/02_theory.md)和 [SIR-B 代价区间](../atg_sir_b/16_decision.md)。另复核独立数学报告 MATH-R16 的共同协议、自然与主动信息及读取时间的限制。

## 脚本需求交接单

1. 轮次 TQ8，沿用文档分支 codex/atg-tq7。独立材料包 TQ8-materials.zip，证明包 TQ8-Lean.zip。
2. 旧格点、P2、P4、B2 均为数学规则。没有新源码、选组宏或编解码程序。
3. 沿用原始重训练 Current 既有记录，参考源码树为 6d0082bf83a83b4e286d80cffacb7cd1a6adaa93。
4. 历史范围为六个 LB 三帧点、21 个 LB 32 帧点、五个 RA 33 帧点。位置和 QP 见[逐点清单](../results/atg_tq8/points.csv)。
5. 仅 Python 3、NumPy 与 Lean 4.36.0 的离线复算，无源码插桩和额外采集。
6. 保持代理价格与原入口分数价格分表，不生成 BD-rate 工作簿，不写回旧表。
7. 仅归档，无待执行编解码或批量测试，不生成服务器提交任务。
