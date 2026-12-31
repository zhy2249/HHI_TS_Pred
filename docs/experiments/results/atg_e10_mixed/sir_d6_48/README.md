# SIR-D6-48　已传误差标志与边界差分联合预测

[方法与结论](../../../atg_e10_mixed/sir_d6_48.md)

与[第 37 轮配对](../sir_d6_37/panel.csv)保持一致。BVI-DVC 52 条拟合、20 条开发，另 35 条历史复核。CTC 在冻结后进入固定决策短窗确认。名义费用按 Current 原文件位数归一，正号表示节省百分点。实际码量比和 BD-rate 的负号表示节码。

### 研究轨迹

- [旧流与观察摘要](streams.csv) · [首组和尾组覆盖](coverage.csv) · [先传首组](summary_0_0.csv) · [先传尾组](summary_1_0.csv)。完整读出和两个次序的真实符号对照，权值和逐点费用为 params、predict 同后缀小表。
- [误差条件对照](infer_summary.csv) · [逐点](infer.csv) · [参数](infer_weight.csv)。0 仅扣除前缀，1 初始最小，2 初始结合误差，3 按当前余量结合误差，4 每步两侧最小，5 两侧分别恢复临时符号，6 软边缘化，fixed 固定组合特征，conditional 逐步联合读出。
- [简化读出](short_summary.csv) · [逐点](short.csv) · [差分](dist_summary.csv) · [逐点](dist.csv)。[整数对照](integer_summary.csv) · [逐点](integer.csv) · [最终权值](theta2.csv) · [程序核验](int_check.csv)。选定 guided。theta0、theta1 为拟合中间记录。
- [同源配对](pairs.csv) · [出现率与条件能力](pair_summary.csv) · [从名义费用到计费](overview.csv) · [逐点](bridge.csv)。[开发](summary_select.csv) · [逐片](by_clip_select.csv) · [原生](native_select.csv) · [历史复核](summary_check.csv) · [逐片](by_clip_check.csv) · [原生](native_check.csv) · [直接对照](direct_summary.csv) · [各点](direct.csv)。nodes 表保留 Current、Lift44 与候选的用量。

### 冻结后确认

- [主窗原生身份与重建](native_ctc.csv) · [版本开销](header.csv) · [完整原始曲线输入](ctc.csv) · [分量汇总](bd_summary.csv) · [逐序列](bd.csv) · [增量比特](payment.csv) · [同 QP](raw_rate.csv) · [单点替换](qp_summary.csv) · [明细](qp.csv)。均按四点直接重新积分。
- [同名 C 片源](matched.csv) · [构成分解](gap.csv) · [每帧实际 VCL](pictures.csv) · [分段](window_summary.csv) · [逐片](window_sources.csv) · [逐点](window_points.csv)。非 VCL 部分单列，校验 SEI 不计费。
- [原始计时](clock.csv) · [逐点](point.csv) · [计时汇总](aggregate.csv) · [留一轮](sensitivity.csv) · [单位收益](unit.csv) · [程序与存储](layout.csv) · [版本拒绝](guard.csv)。未重新编码视频或做正式全帧测试。
