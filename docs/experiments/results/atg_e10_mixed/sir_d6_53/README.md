# SIR-D6-53　有限位宽与独立历史方向

[方法与结论](../../../atg_e10_mixed/sir_d6_53.md)

沿用[第 52 轮样本和基线](../sir_d6_52/README.md)。BVI-DVC 52 条拟合流、20 条不同片源开发流。固定决策的算术载荷与 Link42 直接比较，以各自原 Current 文件比特数归一，先在片源内等权再对片源等权。正值为节省百分点。

- [匹配方案](plans.csv) · [全部边](edges.csv) · [选中配对](pairs.csv)。第一组 k 为保留的 16 位槽数。[逐流载荷](replay.csv) · [逐点核对](points.csv) · [汇总](summary.csv)。
- [量化尺度](fit_q.csv)中的 mse 是未除以总权重的加权误差平方和。第二组 k 为有效位数。[逐流载荷](qreplay.csv) · [逐点核对](qpoints.csv) · [汇总](qsummary.csv)。read 与 extra 在汇总中分别为一次读出和连续更新的额外损失，二者之和为总损失。
