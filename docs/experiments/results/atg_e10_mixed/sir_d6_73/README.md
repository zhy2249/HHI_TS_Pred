# SIR-D6-73　保留旧历史与写入新证据的独立作用

[方法与结论](../../../atg_e10_mixed/sir_d6_73.md)

BVI-DVC 历史旧流，52 条拟合与 20 条开发，LB 16 帧和 RA 33 帧。载荷差按同点重训练 Current 完整文件位数归一，片内再片源等权。正数表示额外节省的百分点。

- [来源](sources.csv) · [只读观察](inputs.csv) · [独立重放摘要](identity.csv) · [事件计数](totals.csv)。F、T、H 分别为即时输入、当前读出与提交后快状态的摘要。
- [各通道估计](means.csv) · [拟合记录](fit.csv) · [整数校验](proof.csv) · [旧对照](controls.csv)。原始控制各自复现第 72 轮真实宽历史和仅有即时输入的载荷。
- [原载荷](replay.csv) · [逐点](points.csv) · [平均](summary.csv) · [分片](clips.csv) · [逐点差](direct.csv) · [直接比较](compare.csv)。frozen 使用原诊断读出，matched 用各自前缀重拟合。paid 表示整数载荷，nominal 为名义概率费用。interaction 是四项反事实差。
