# TQ7　量化字分层、重建几何与复杂度预算

[正式目标原文](../../external_inputs/TQ7.md) · [结果、逐点与计时](../results/atg_tq7/README.md) · [构建与身份](17_usage.md) · [阶段判断](18_decision.md)

**建议保留原始重训练 Current，两个原型均不转入正式全帧试验。** C2 的原分辨率短窗 6:1:1 BD-rate 为 −0.03210%，主要由单片 V 分量带动。N1 在一个真实搜索点的局部等效节省为 0.20983%，但没有稳定保持到其它位置，且成本过高。代表性样本 0.20% 整体等效改善及长期 0.50% BD-rate 降低均未证实。

| 版本 | 改动 | 实验结论 |
|---|---|---|
| N1 | 完整反量化后分离单位层，用奇对称整数函数合成残差 | LB 32 帧固定字估计 0.17384%，两片中心裁剪三帧原生 +0.21050% |
| C2 | 复用 DQ 高位、频带和支撑连续性，新增 64 B 权重 | LB 原分辨率三帧原生两片 −0.03210%，中心裁剪 +0.06842% |

## 阅读顺序

- [01 观察](01_question.md) · [02 条件价值](02_math.md) · [03 共同目标和对称性](03_design.md) · [04 归一化与输入](04_algorithm.md) · [05 定点实现](05_integer.md)
- [06 样本和选型](06_selection.md) · [07 真实搜索费用](07_evidence.md) · [08 位置迁移](08_transfer.md) · [09 N1 成本](09_limits.md) · [10 其它路线](10_search.md)
- [11 重建格点](11_cells.md) · [12 拟合](12_fitting.md) · [13 实例](13_example.md) · [14 传播](14_costs.md) · [15 原生四点](15_native.md)
- [16 计时](16_timing.md) · [17 工程](17_usage.md) · [18 判断与可检验方向](18_decision.md)

## 脚本需求交接单

本轮不启动额外实验。以下为需要复核时的预检范围。按 [项目模板](../Codec_Experiment_Script_Handoff.md) 和 [批量脚本规范](../../../scripts/README_批量测试规范.md) 交接。

1. 轮次目录为 TQ7。以 codex/atg-tq7 的本报告和配套 TQ7-C2-HHI.zip 为准，源码与校验见 [版本表](../results/atg_tq7/bundleC2.json)。
2. 按 Current、C2 顺序核验，JVET_BJUT_TQ7 取 0、2，启动标识 TQ7=0、TQ7-C2=0xD7A2。保留 CABAC_RETRAINED_INIT 为 1。N1 仅归档。
3. 基准用 [原始 Current 码流指纹](../results/atg_tq7/fullres_points.csv) 及[程序身份](../results/atg_tq7/binary.csv)。分开记录宏 0 与原始程序，通道 LB_HIGH。
4. RaceHorsesC 从 160、FourPeople 从 448，原分辨率，逐帧各 3 帧，QP22、27、32、37，每方法 8 点。NumSignPred 4，输入 8 位，重建 10 位。
5. EncoderApp、DecoderApp 及默认构建，关闭采集。核对版本、码流、MD5、逐样本重建和分量 PSNR，配对计时需同核交替。
6. 每组独立汇总，返回 reports/、逐帧摘要、分量曲线、计费明细及 CPU 原读数。原分辨率、裁剪和固定轨迹严格分表。
7. 只预检，不提交作业。请回复最小复制清单、无参数入口、汇总命令、输出位置和预检结果。
