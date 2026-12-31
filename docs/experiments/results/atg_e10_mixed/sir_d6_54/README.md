# SIR-D6-54　共享输入对未来概率的影响

**分组列名更正**　replay54 的整数重放中，旧列 intra 记录质量标记高位为 1 的代价或其差值。按[第 55 轮逐图核验](../sir_d6_55/mark.csv)，该组系数事件属于 B 图像。其它语法有少量未标记事件，逐图归因须对照日志。原始列与复算结果保留，合计载荷和总名义费用不变。

[方法与结论](../../../atg_e10_mixed/sir_d6_54.md)

复用[第 37 轮的 36 对 BVI-DVC 片源清单](../sir_d6_37/panel.csv)。52 条拟合、20 条开发。以第 52 轮核对过的 [Link42 直接载荷](../sir_d6_52/integer.csv)作基准，按点除以 Current 位数后先片内、再片间等权。正数表示节省百分点。

- [样本核对](audit.csv) · [28 项初筛](rank.csv) · [29 个方向](candidate.csv) · [全帧导数和曲率](derivative.csv)。
- [组合](program.csv) · [载荷](span.csv) · [逐点](span_points.csv) · [汇总](span_summary.csv)。unscaled 为未做完整方向曲率调整的对照，不能直接作候选。
- [全部字段求解](pc1.csv) · [仅新字段](pc3.csv) · [仅原字段](pc4.csv)。[直接比较](direct.csv) · [贡献和独立增量](compare.csv)。
- 全部 13 项的[参数规模](res1_model.csv) · [载荷](res1.csv) · [逐点](res1_points.csv) · [汇总](res1_summary.csv)。
- 原 4 项的[参数规模](res4_model.csv) · [载荷](res4.csv) · [逐点](res4_points.csv) · [汇总](res4_summary.csv)。
- 新增 9 项的[参数规模](res3_model.csv) · [载荷](res3.csv) · [逐点](res3_points.csv) · [汇总](res3_summary.csv)。
