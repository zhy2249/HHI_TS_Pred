# SIR-D6-80　单快历史的原生验证与等价向量实现

[方法与结论](../../../atg_e10_mixed/sir_d6_80.md)

BVI-DVC 已有 LB_HIGH 16 帧和 RA_HIGH 33 帧短流。4 个开发片源各自的既有 QP 数不齐。这里只比较固定决策、相同重建下的逐点实际码量，正值表示节码。完整文件长度、去校验 SEI 的计费码量及算术载荷分开列出。
- [普通候选](native.csv) · [567 核对](reference.csv) · [向量实现](vector.csv) · [拒绝](guards.csv) · [原程序](layout.csv) · [实际存储](allocation.csv) · [外部资料](sources.csv)。
- [逐点](points.csv) · [按配置](summary.csv) · [直接配对](pairs.csv) · [增量](increment.csv)。
- 标量 [原始计时](clock.csv) · [逐点](speed.csv) · [综合](average.csv)。向量 [原始计时](vclock.csv) · [逐点](vspeed.csv) · [综合](vaverage.csv)。同核预热和顺反序计时。时间单位为秒。
- [同批性价比](diagnostic.csv) · [增量成本](cost.csv) · [边际效率](marginal.csv) · [路径情景](path_budget.csv) · [批次变化](layout_effect.csv)。效率只用四个 QP22 计时点的码量及时间。
