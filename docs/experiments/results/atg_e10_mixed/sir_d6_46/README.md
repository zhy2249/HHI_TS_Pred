# SIR-D6-46　能否延后传递变换索引

[方法与结论](../../../atg_e10_mixed/sir_d6_46.md)

按[第 37 轮配对清单](../sir_d6_37/panel.csv)复用 BVI-DVC，52 条拟合、20 条开发。以 Link42 原符号的名义费用为参考，按各点 Current 文件总位数归一再片源等权。pp 正值为省下的百分点。未改旧历史，未进行完整码流重放。

- [分支覆盖](panel.csv)。kind 为 0 帧内语法、1 帧间语法，id 为非可分变换编号。
- [保留原前缀的拟合](tail_models.csv) · [逐点](tail_events.csv) · [汇总](tail_summary.csv)。family=2 合计。零次命中时相对局部费用的比值留空，整体贡献取零。
- [重建启用属性的读出](gate_models.csv) · [逐点](gate_events.csv) · [汇总](gate_summary.csv)。kind=2 合计。penalty 为替代先验的增加，raw 为相对此先验的节省，pp 已扣除 penalty。四档深度依次为结构、摘要、位置、交互。
