# SIR-D6-07　Edge4

[算法与测量条件](../../../atg_e10_mixed/sir_d6_07.md) · [方法目录](catalog.csv) · [输入矩阵](panel.csv) · [重建摘要](match.csv) · [不匹配身份](negative.csv)

## 固定决策整数重放及独立解码

- [最终码量与分量 PSNR](ctc.csv) · [逐片曲线](bd.csv) · [同配置均值](bd_summary.csv) · [逐片单点替换](qp.csv) · [单点替换均值](qp_summary.csv) · [原始同点比较](raw_rate.csv) · [相对不同基线的码量差](point_differences.csv) · [留一片源复算](stability.csv)。CTC 的 LB7 由 LBC、LBE 组成，RAC 使用同名四片 C，32 与 33 帧分别计。SEI 不计，身份信令计入。BD-rate 负值有利。替换一项时其余三点沿用参考。
- [六点解码汇总](time_summary.csv) · [逐点时间](time_points.csv) · [原始逐轮计时](times.csv) · [删去一轮的敏感性](sensitivity.csv) · [权值与动态状态](memory7.csv) · [操作和访存统计](traffic.csv) · [旁路转入](ep.csv)。cycle 0 为预热。存储按字节，net 不含 567，front 为另行分配的上边界缓存。
- [名义费用与实际文件](value.csv) · [逐点](value_points.csv) · [逐片](value_clips.csv) · [分 QP 汇总](value_qp.csv) · [分支归因](transfer.csv)。以各自 Current 的总比特归一。total 为相对 Current 的单点节省，其他节省均相对 Fold16，正值有利。分支沿用完整历史，未独立启用。

## BVI-DVC

- [冻结后 35 流整数文件](bvi_charges.csv) · [逐流](bvi_bits.csv)。原始文件含 SEI，正值有利。未计算 BVI 的 BD-rate。复核片源曾在历史中观察过。
- [九种来源](roll7.csv) · [共享维数的二次近似](pooled_basis.csv) · [固定移位对照](joint.csv) · [按任务选移位](jointq.csv) · [边界与归一化](approx.csv) · [接入方式](rollfusion.csv) · [开发逐流](ptfusion.csv)。拟合使用 19 个 BVI 片源，开发使用另四个。池化表中 west、north、add、both 分别是左邻、上邻、先相加共用读出、两侧分开读出。interaction 为 both 减去两个单项。one 为冻结版。检查 BVI 时保留未达项和反例，未用 CTC 参与这些决策。
