# SIR-D6-60　跨分量幅值和已解符号的条件价值

[方法与结论](../../../atg_e10_mixed/sir_d6_60.md)

旧 BVI-DVC 52 条拟合、20 条开发。原生观察器读入原始 Current 短流并核验冻结的 Core57。新增候选使用固定语法与一致的原序旁路，计整数算术载荷。节省为正，按同点原文件位数归一，单位百分点。无新增 CTC、正式视频编码或测速。

- [72 流核验](streams.csv) · [矩记录](proof.csv) · [逐点覆盖](point_info.csv) · [分条件](coverage.csv) · [分量](component.csv) · [语法阶段](phase.csv)。计数与按片归一的总比特占比分列。
- [模型](models.csv) · [分组拟合](curve.csv) · [算术载荷](replay.csv) · [逐点差值](points.csv) · [平均差值](summary.csv)。early 和 front 表示最前两个编码位置，intraCU 为帧内预测 CU 贡献。
- [同点对照](ablate.csv) · [汇总](ablate_summary.csv) · [交互项](joint.csv) · [交互汇总](joint_summary.csv) · [片源和覆盖上界](sequences.csv)。上界仅适用于以已经获得的同位置 Cb 明确符号预测 Cr 直接符号的子任务。
