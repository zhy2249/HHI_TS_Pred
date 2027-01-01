# SIR-D6-78　单快历史与四位方向表原位替换

[方法与结论](../../../atg_e10_mixed/sir_d6_78.md)

同一批 BVI-DVC 52 条拟合、20 条异源开发。按重训练 Current 原始完整文件位数归一，片内等权，再按片源等权。正值表示节省的百分点。
- [矩统计](training.csv) · [整数方案](program.csv) · [原始计费](joint.csv) · [逐点](perf_points.csv) · [平均](perf.csv) · [按片源](clips.csv) · [直接差](impact_points.csv) · [直接差平均](impact.csv)。paid 相对 Core57，dual 对 fit16_A，single 对单快历史未修改版本。
- [参数记录](models.csv) · [独立实现逐点](standalone.csv) · [校验汇总](audit.csv)。使用原属性及旁路计价。实际算术读取使用已生成的概率序列。
