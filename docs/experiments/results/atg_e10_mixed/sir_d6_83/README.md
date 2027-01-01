# SIR-D6-83　将已预测的条件偏移从慢速上下文更新中扣除

[方法与结论](../../../atg_e10_mixed/sir_d6_83.md)

BVI-DVC 开发短流 LB 16 帧、RA 33 帧，各十点。首两批为每帧从原上下文开始的整数计价。后两版以候选自己的真实上下文传递，逐流比较有效码量，均为正值节省。
- [推导复核](proof.csv) · [入口](identity.csv) · [对照](canonical.csv) · [整数费用](bill.csv) · [慢快窗](result.csv) · [每点](result_points.csv) · [每片](result_sources.csv) · [差值](delta.csv)。
- [第二批](more.csv) · [计费](joint_bill.csv) · [机制](joint.csv) · [逐点](joint_points.csv) · [去除](contrib.csv) · [交互](bridge.csv)。
- [跨帧](transfers.csv) · [四项配对](two_by_two.csv) · [分解](spread.csv) · [原生身份](native.csv) · [各点](native_points.csv) · [均值](native_mean.csv) · [配对](pairs.csv) · [直接比较](increment.csv)。
- [错误身份](guards.csv) · [存储](layout.csv) · [原始时序](clock.csv) · [逐点](speed.csv) · [汇总](average.csv) · [直接时间](matched.csv) · [效率](efficiency.csv)。时间表含预热，汇总排除预热。
