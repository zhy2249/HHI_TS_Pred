# SIR-D6-17　用最终预测误差统一反馈

[数学与算法](../../../atg_e10_mixed/sir_d6_17.md) · [身份](catalog.csv) · [窗口](panel.csv) · [重建核对](match.csv) · [负例](negative.csv) · [BVI 开发预检](precheck.csv)

## 同窗四点

- [汇总](bd_summary.csv) · [逐片](bd.csv) · [逐点码量和 PSNR](ctc.csv) · [单点](raw_rate.csv) · [逐点对各基线](point_differences.csv)。BD-rate 为负表示节省。每版分别直接积分。
- [单 QP 替换](qp_summary.csv) · [逐片替换](qp.csv) · [剔除一片](stability.csv)。每次只替换一个点，结果不可相加。
- [原生时间](time_summary.csv) · [6 个工作点](time_points.csv) · [6 程序轮换与预热](times.csv) · [波动](sensitivity.csv) · [整套存储](memory.csv) · [状态分解](states.csv) · [控制器](cards.csv) · [程序分区](sections.csv) · [对 567 的单位资源效率](value567.csv)。
- [BVI 保留复核](bvi_charges.csv) · [逐点](bvi_bits.csv) · [对 Sum384 的直接增量](fee_total.csv) · [逐点增量](fee_points.csv) · [逐片](fee_clips.csv) · [QP](fee_qp.csv) · [同窗口 D4 等名义对照](capacity.csv)。正增量表示相对Sum384 节省的比特数占 Current 码量的百分点。
- [旁路](ep.csv) · [任务增量](channel.csv) · [实际批次与局部导数界](bounds.csv)。判据适用于给定输入通道的连续近似。

## BVI 训练与开发

[旧校准消融](ablated.csv) · [方向](score.csv) · [更新时机](clocks.csv) · [反馈与增益符号](feed_avg.csv) · [离线开销](cost_summary.csv) · [逐点开销](cost_points.csv)

- Pair17 使用 [17a16](17a16_score.csv) 的 19 号候选，[逐片](17a16_clips.csv)。
- Lean17 使用 [19a16](19a16_score.csv) 的 10 号候选，[逐片](19a16_clips.csv)。
- One17 使用 [19aL](19aL_score.csv) 的 16 号候选，[逐片](19aL_clips.csv)。

开发记录中 loss 与 byte 正值分别表示相对 Sum384 增加的名义代价和整数载荷，按 Current 码量折算。19 源拟合、4 源开发、6 源冻结后复核。CTC 只在冻结后验证。固定原有模式与量化决策，未做正式全帧编码。