# SIR-D6-18　同一读出方向与紧凑状态转移

[数学与算法](../../../atg_e10_mixed/sir_d6_18.md) · [身份](catalog.csv) · [窗口](panel.csv) · [重建核对](match.csv) · [负例](negative.csv) · [BVI 开发预检](precheck.csv)

## 同窗四点

- [汇总](bd_summary.csv) · [逐片](bd.csv) · [逐点码量和 PSNR](ctc.csv) · [单点](raw_rate.csv) · [逐点对各基线](point_differences.csv)。BD-rate 为负表示节省。每版分别直接积分。
- [单 QP 替换](qp_summary.csv) · [逐片替换](qp.csv) · [剔除一片](stability.csv)。每次只替换一个点，结果不可相加。
- [原生时间](time_summary.csv) · [6 个工作点](time_points.csv) · [6 程序轮换与预热](times.csv) · [波动](sensitivity.csv) · [整套存储](memory.csv) · [控制器](cards.csv) · [状态](states.csv) · [程序分区](sections.csv) · [对 567 的单位资源效率](value567.csv)。
- [BVI 保留复核](bvi_charges.csv) · [逐点](bvi_bits.csv) · [对 Pair17 的直接增量](fee_total.csv) · [逐点增量](fee_points.csv) · [逐片](fee_clips.csv) · [QP](fee_qp.csv) · [同窗口 D4 等名义对照](capacity.csv)。正增量表示相对 Pair17 节省的比特数占 Current 码量的百分点。
- [位宽界](ranges.csv) · [旁路](ep.csv) · [任务增量](channel.csv)。位宽按冻结表的独立极值计算。

## 训练与开发

[输入](inputs.csv) · [四位输入](nibble.csv) · [整行](writes.csv) · [校准](priors.csv) · [分通道字典](alphabet.csv) · [共用字典](actions.csv)

| 对照范围 | 开发结果 |
|---|---|
| 单项 | [输入](first_avg.csv) · [整行写回](updates_avg.csv) · [通道和辅助数据](second_avg.csv) |
| 联合 | [初次压缩](third_avg.csv) · [控制与方向合并](absorption_avg.csv) · [未压缩对照](exactread_avg.csv) |
| 训练 | [梯度对照](gradtest_avg.csv) · [迭代重估](iterated_avg.csv) · [四位步长](v_gradients.csv) · [八位步长](i_gradients.csv) |
| 更新 | [四位训练](v_iterate.csv) · [八位训练](i_iterate.csv) · [开发集](paths_avg.csv) · [逐源](paths_clips.csv) |

g3、g9、g5 对应 Wave18、Byte18、Swift18。开发统计中 loss 和 byte 为正表示比 Pair17 增加名义费用或整数载荷。19 个片源拟合，4 个片源开发，6 个历史复核片源冻结后检查。CTC 沿用已有短窗，不参加模型选择。未重新搜索决策或测试正式全帧。