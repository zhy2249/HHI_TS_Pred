# SIR-D6-50　有限段的归一化联合模型与方向误差

[方法与结论](../../../atg_e10_mixed/sir_d6_50.md)

使用[第 37 轮非 CTC 配对清单](../sir_d6_37/panel.csv)。52 条 BVI-DVC 历史流拟合、20 条开发。父预测行分别来自原始 Current 和第 44 轮记录的 Link42。费用按每个 Current 输入整流比特归一，先片内平均再片间等权，正号表示节省百分点。未在 Residue48 加层，无新 CTC 码流或 BD-rate。

- [精确分数证明](proof_exact.csv) · [原行核验](origin.csv) · [训练参数](params.csv) · [联合价格](price.csv) · [开发重复核对](proof.csv) · [汇总](effect.csv)。base 0 是 Current，1 是 Link42。channel 5 的 Current 结果使用 Link42 的方向。拟合的逐流大矩阵保留在本地复现包。
- [整数重放](integer.csv) · [归一化明细](direct.csv) · [对照](summary.csv)。exact 取连续终点比，rounded 计入行量化，payload 按固定判断序列重写算术载荷。
- [方向系数](calibration.csv) · [扣除平均偏差前后](center.csv) · [汇总](center_summary.csv)。[条件分组](cells.csv) · [逐点预测](direction.csv) · [恢复难度](recover.csv)。teacher 开头的字段含额外模型信息，不能当作轻量方案。
- [逐点错误组成](risks.csv) · [翻转阈值和代价](risk_summary.csv)。required 适用于独立翻转假设。覆盖口径、费用选择和边界见报告。
