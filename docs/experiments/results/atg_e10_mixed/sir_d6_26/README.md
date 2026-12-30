# SIR-D6-26　共同整数刻度与双窗口字典

[研究报告](../../../atg_e10_mixed/sir_d6_26.md) · [版本识别](catalog.csv) · [四版紧凑布局](cards.csv) · [上一轮](../sir_d6_25/README.md)

## 冻结验证

- [窗口](panel.csv) · [码量与分量](ctc.csv) · [实际单点](raw_rate.csv) · [逐片](bd.csv) · [平均](bd_summary.csv) · [单点替换](qp.csv) · [单点替换汇总](qp_summary.csv) · [删片检查](stability.csv)。固定决策整数重写后原生解码，负 BD-rate 表示节省。
- [单流凭据](packets.csv) · [重建](checks.csv) · [错误信令](negative.csv) · [图像位置明细](frame_points.csv) · [图像位置汇总](frame_summary.csv)。旧参考 968 点，新增 176 点、5,696 帧次。位置表以正数表示相对 Joint24 的节省。
- [交替计时](times.csv) · [六点](time_points.csv) · [分配置](time_summary.csv) · [删轮](drop.csv) · [单位收益](unit.csv) · [未纳入计时](interrupted.csv)。Joint24 R2 用作计时和存储对照。中断的两个点均完整重测。
- [软件布局](layout.csv) · [模型依赖](memory.csv) · [程序段与指纹](sections.csv) · [通道边界](ranges.csv) · [算例](example.csv)。存储单位为 B。

## 构造依据

- [衰减特征](distinguish.csv) · [维度试验](rank.csv) · [按组投影](merges.csv) · [模型编号](plan.csv) · [顺序重放](sweep_summary.csv)。低秩读出与迭代历史的误差分开报告。
- [缩放](scales.csv) · [精度诊断](fixed_summary.csv) · [字节候选](dictionary.csv) · [字节重放](readout_roll.csv) · [整数值表](palette.csv) · [四位重放](pal_roll.csv)。开发资料正值为相对 Joint24 的损失百分点。普通索引和最终双窗口存储分列。
- [开发预检](pre.csv) · [紧凑与展开对照](audit.csv) · [历史留出复核](bvi_points.csv) · [留出均值](bvi_summary.csv)。BVI-DVC 按片源分区，留出表正值代表节省。CTC 不参与调参，未进行全帧、服务器任务或编码器计时。
