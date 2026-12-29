# SIR-D6-10　训练时的尺度与整数表示

[推导和结论](../../../atg_e10_mixed/sir_d6_10.md) · [程序与模型](catalog.csv) · [输入及窗口](panel.csv) · [解码哈希核验](match.csv) · [身份负例](negative.csv)

## 四点、复核与复杂度

- [分量与 6∶1∶1 汇总](bd_summary.csv) · [逐片直接积分](bd.csv) · [同名四片](split.csv) · [逐点计费与 PSNR](ctc.csv) · [单点码量](raw_rate.csv) · [逐点变化](point_differences.csv)。固定决策短窗，负 BD-rate 有利。范围差仅比较两组结果，不充当直接 BD-rate。
- [QP 汇总](qp_summary.csv) · [逐片逐 QP](qp.csv) · [逐一去片](stability.csv)。单点替换其余三点取对应参考。
- [原生时间](time_summary.csv) · [六个工作点](time_points.csv) · [180 次计时](times.csv) · [顺序波动](sensitivity.csv) · [固定与动态资源](memory.csv) · [相对 567 效率](value567.csv) · [程序分区](sections.csv) · [位宽上界](bounds.csv)。
- [35 条 BVI 旧流](bvi_charges.csv) · [重放明细](bvi_bits.csv) · [名义、载荷、实际文件](fee_total.csv) · [逐点](fee_points8.csv) · [逐源](fee_clips.csv) · [逐 QP](fee_qp.csv) · [分支](task_gain.csv) · [D4 同窗口名义对照](capacity8.csv) · [计数器访问](traffic.csv) · [旁路转入](ep.csv)。费用节省以正数表示，分支不是独立消融。

## BVI 拟合与开发

[只读采集](acquisition.csv) · [语法条件](screen.csv) · [逐步条件校准](seek.csv) · [跨帧对照](transfer_summary.csv) · [方向导数](gradients.csv) · [变体与压紧](development.csv) · [开发逐点](development_points.csv) · [量化代价](metric_loss.csv)。

same4、same6 对应相同固定衰减训练四轮和六轮，fixed 为其延长，scaled 从同一第六轮延续，scratch 为同步衰减从零拟合。scratch 的 C16_0_13 为最终量化的来源。packed 中 V2 和 V8 分别为 Scale4 和 Scale8。bits、control、coeff、ep 均为相对 Flow8 的名义节省百分点。含未来或同帧真值的诊断不进入实际模型。
