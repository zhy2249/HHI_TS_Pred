# SIR-D6-52　共享驱动和低维状态的条件恢复

**分组列名更正**　object52 和 stream52 的整数重放中，旧列 intra 记录质量标记高位为 1 的代价或其差值。按[第 55 轮逐图核验](../sir_d6_55/mark.csv)，该组系数事件属于 B 图像。其它语法有少量未标记事件，逐图归因须对照日志。原始列与复算结果保留，合计载荷和总名义费用不变。

[方法与结论](../../../atg_e10_mixed/sir_d6_52.md)

仅复用历史 BVI-DVC 轨迹，与[第 37 轮](../sir_d6_37/panel.csv)一致的 52 条拟合流、20 条开发流。以 Link42 作直接比较，算术载荷差按旧 Current 输入的完整比特数归一，片内和片间等权，正数表示节省百分点。表中的重建误差与余弦为不同量，不能按节码收益解读。

- [抽样清单](panel.csv) · [逐流核对](joined.csv)。offset 为旧样本文件的字节偏移。常规样本 964,076 项。[向量估计](axis.csv) · [汇总](axis_summary.csv) · [联合分数](bilinear.csv) · [汇总](tensor_summary.csv)。
- [九条驱动轨迹](trajectories.csv) · [状态误差及对照](propagation.csv)。saved 仍利用教师的后续校准，只可解释为受控替换。
- [抽样子集](subset_plan.csv) · [逐点](sample_projection.csv) · [汇总](projection_summary.csv)。[完整拟合](normal.csv) · [同维选择](optima.csv) · [设置](settings.csv) · [原始载荷](integer.csv) · [逐点差值](direct.csv) · [汇总](payment.csv)。conditional 以相同拟合目标的零维控制为参照。
- [交替拟合](als.csv) · [秩与迭代](rank.csv) · [读出近似](rank_points.csv) · [汇总](rank_summary.csv)。[恢复矩阵](lifting.csv) · [分类范数](lift_trace.csv) · [完整顺序重放](live.csv) · [逐点](live_points.csv) · [汇总](live_summary.csv)。extra 为总节省，state 是相对同维 held 的额外损失。
