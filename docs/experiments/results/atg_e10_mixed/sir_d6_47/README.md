# SIR-D6-47　重建时使用符号分支代价的 Margin47

[方法与结论](../../../atg_e10_mixed/sir_d6_47.md)

[旧流](streams.csv) · [符号核对](signals.csv) · [代价差分组](confidence.csv) · [固定斜率](one.csv)。沿用[第 37 轮配对](../sir_d6_37/panel.csv)，52 条拟合、20 条开发，冻结后在另 35 条历史 BVI-DVC 旧流上复核。不同数据分区、名义费用与实际码量分列。

- [模型](classifiers.csv) · [名义读出](dev.csv) · [逐点](dev_points.csv) · [整数模型](laws.csv) · [逐点费用](law_scores.csv) · [在线更新](online.csv) · [汇总](online_summary.csv) · [逐项一致性](exact.csv)。名义对照取 Link42，按 Current 文件位数归一，正号表示节省，单位为百分点。
- 开发的[原生哈希](native_select.csv) · [逐流](nodes_select.csv) · [按片源](by_clip_select.csv) · [配置](summary_select.csv)。复核的[原生哈希](native_check.csv) · [逐流](nodes_check.csv) · [按片源](by_clip_check.csv) · [配置](summary_check.csv)。ratio 按同点实际码量与 Lift44 直接计算，排除 SEI，负号为节省，先片内后片间等权。
- [版本隔离](guard.csv) · [布局](layout.csv) · [同核计时](clock.csv) · [逐点](clock_summary.csv)。每点预热一轮，六个排列各一轮。仅 BVI 开发点，不与 CTC 主窗合并。
