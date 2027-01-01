# SIR-D6-70　直接求概率与独立历史的条件价值

[方法与结论](../../../atg_e10_mixed/sir_d6_70.md)

BVI-DVC 52 条拟合、20 条开发，LB 16 帧和 RA 33 帧。按相应 Current 文件比特归一，片内再按片源等权。正值为进一步节省百分点。

- [公开研究](sources.csv) · [拟合输入](sources_train.csv) · [开发输入](sources_select.csv) · [覆盖](exposure.csv)。计算前缀状态与第 69 轮复核。训练和开发按片源隔离。
- [版本清单](models.csv) · [条件独立增量](partial.csv) · [交替求解](cycles.csv) · [合成检查](synthetic.csv)。hidden 为 1 的版本需要原宽快历史，只作诊断。系数数量分为因子表示和展开数组。拟合目标并非实际码量。
- [原始价格](observed.csv) · [逐点节省](points.csv) · [平均](summary.csv) · [分片](clips.csv) · [直接差](direct.csv) · [直接平均](compare.csv)。paid 为整数载荷，ideal 为预测行名义费用，early 为头两帧。
- [独立计算](audit.csv) · [梯度审计](gradient.csv) · [阶段误差](audit_detail.csv)。独立程序在两条训练和四条开发流复查。
