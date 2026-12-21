# TQ9　依赖量化的候选生成、状态转移与重建集合

**阶段结论为保留 Current。** 同一候选稳定节省 0.20% 且额外复杂度不超过 2% 的目标尚未证实。只做数学推导、Lean 校验和旧数值记录分析，未开展实际编解码。此处节省均为相对完整窗口计费量的正向等效值。

| 证据 | 读法 |
|---|---|
| B | 普通变换子集八个 LB 留出点 +0.04242%，宽覆盖固定支撑重选 −0.08819%。六个三帧窗前向代理 +0.30796% 中约 +0.29927 个百分点来自与原搜索入口有差异的记录 |
| G2 | 保持同一量化字的显著性分组和 Rice 读出，把末位状态高位转给重建。宽覆盖固定支撑重选在八个 LB 复核点为 +0.00449% |
| P8 | 旧格点、旧候选。排除 IBC，最多八条且价差不超过 8 bit，六个三帧窗局部 +0.20753%。首帧贡献 +0.19991 个百分点，不能与 B 或 G2 相加 |

## 阅读索引

- [01 结论](01_claim.md) · [02 输入](02_sources.md) · [03 统一理论](03_theory.md) · [04 原规则](04_current.md)
- [05 图枚举](05_graph.md) · [06 末态重构](06_terminal.md) · [07 生成器](07_candidates.md) · [08 双方算法](08_algorithm.md) · [09 价格](09_price.md)
- [10 输入差异](10_diagnose.md) · [11 末位置与 QP](11_retune.md) · [12 真实误差投影](12_wide.md) · [13 稳健位移](13_robust.md) · [14 适用边界](14_checks.md)
- [15 旧候选池](15_pool.md) · [16 复核](16_p8.md) · [17 开销](17_budget.md) · [18 接口](18_engineering.md) · [19 Lean 与实例](19_proofs.md) · [20 后续判断](20_decision.md)

[结果与逐点口径](../results/atg_tq9/README.md) · [TQ1 前缀等价](../atg_tq1/01_foundations.md) · [SIR 的共同回答](../atg_sir_shared/02_theory.md) · [TQ7 误差投影](../atg_tq7/12_fitting.md) · [TQ8 四状态](../atg_tq8/06_state.md) · [旧入口匹配规则](../atg_dq_retention/02_method.md) · [DQ8 历史成本](../atg_dq8_closed/README.md)

## 脚本需求交接单

1. 轮次 TQ9，文档分支 codex/atg-tq7，前序提交 71385fc。仅离线研究。
2. A、B、G0 至 G2 为数学量化规则，P8 是旧格点候选复核。没有 HHI 实现、选组宏或待构建的编解码程序。
3. 参考为原始重训练 Current，源码树 6d0082bf83a83b4e286d80cffacb7cd1a6adaa93。保留旧版本。
4. 历史 LB_HIGH 三帧六点、32 帧二十一点，RA_HIGH 33 帧五点。起点、QP 和计费量见[逐点](../results/atg_tq9/points.csv)。
5. 复算包 TQ9-materials.zip 以 Python 3、NumPy、独立 C++ 数值程序及 Lean 4.36.0 运行。证明包 TQ9-Lean.zip 可单独使用。
6. 数学费用、宿主局部价格和开销情景分别统计。无实际 Y/U/V、6∶1∶1 BD-rate 或时间增量表，无补点。
7. 本次归档，无服务器任务，不恢复 DQ8，不编码、不解码、不回放码流。
