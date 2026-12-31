# SIR-D6-44　考虑后续在线适应的 Lift44 训练目标

[方法与结论](../../../atg_e10_mixed/sir_d6_44.md)

[程序与状态](layout.csv) · [新权值界](bounds.csv) · [旧标识拒绝检查](guard.csv)。Lift44 使用 0xD7A2，父版本 Link42 与 Exact43 的码流相同。

- [固定前缀诊断](differences.csv) · [逐点干预](interventions.csv) · [重新训练的 12 个实现](results_more.csv) · [载荷与行摘要](decoded_more.csv) · [相同真值比例的直接增量](pair_summary.csv)和[逐点](pair_points.csv)。
- [开发平均](summary_select.csv) · [开发逐点](nodes_select.csv) · [复核平均](summary_check.csv) · [逐源](by_clip_check.csv) · [复核逐点](nodes_check.csv)。BVI-DVC 的相同 QP 计费差与整数载荷增量分别统计，不能替代 BD-rate。
- [20 个开发点](native_select.csv) · [35 个冻结复核点](native_check.csv) · [44 个确认点](native_ctc.csv)。BVI 复核后同一版本原样确认，无 CTC 训练或筛选。
- [所有 QP 码率和各分量 PSNR](ctc.csv) · [计费差](payment.csv) · [逐片曲线](bd.csv) · [直接平均](bd_summary.csv) · [单点置换](qp.csv)和[置换平均](qp_summary.csv) · [原始点差](raw_rate.csv)。[历史对照点](../sir_d6_35/historical.csv)。
- [四版同核时间](aggregate.csv) · [逐点](point.csv) · [原始计时](clock.csv) · [敏感度](sensitivity.csv) · [相对 567 的单位效率](unit.csv)。保持原有模式及决策。
