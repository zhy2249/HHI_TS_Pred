# SIR-D6-64　快历史的读出方向和预测误差写回

[方法与结论](../../../atg_e10_mixed/sir_d6_64.md)

BVI-DVC 训练 52 条、开发 20 条。沿用第 62 轮训练材料和第 63 轮最终算术次序。节省为正，单位为相对 Current 文件位数的百分点。每片内按点等权，再按片源平均。

- [常规位顺序](input.csv) · [数值检查](proof.csv) · [权值及规模](models.csv) · [求解](learning.csv)。输入表 bits 为文件摘要。bytes 是单独存放的有效写回参数字节数。
- [主对照](replay.csv) · [逐点](points.csv) · [平均](summary.csv) · [各片](clips.csv) · [角色](roles.csv) · [直接差](direct.csv) · [平均差](compare.csv)。paid 为节省的整数载荷，nominal 为名义费用节省。
- [提前写入](earlier.csv) · [逐点差](earlypoints.csv) · [平均消融](ablation.csv)。末位 0 用各自的最终概率，1 用参考原始行，2 用基础表的一阶近似，3 固定行 256。
