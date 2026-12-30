# SIR-D6-25　系数路径共用预测与末端反馈

[研究报告](../../../atg_e10_mixed/sir_d6_25.md) · [程序身份](catalog.csv) · [模型](cards.csv) · [上一轮](../sir_d6_24/README.md)

## 冻结验证

- [短窗范围](panel.csv) · [总码率与分量](ctc.csv) · [单点](raw_rate.csv) · [逐序列 BD-rate](bd.csv) · [配置均值](bd_summary.csv) · [逐 QP 替换](qp.csv) · [替换汇总](qp_summary.csv) · [逐片删除](stability.csv)。负数为节省，QP 替换不可相加。
- [整数码流](packets.csv) · [重建核验](checks.csv) · [错配拒绝](negative.csv) · [分帧](frame_points.csv) · [分帧汇总](frame_summary.csv)。44 个旧短窗，复用 792 个已核实的参考点。四版共新增 176 个点、5,696 帧次，分帧按同 QP 的计费比特统计，正值为相对 Joint24 的节省百分点。
- [交替计时](times.csv) · [六点](time_points.csv) · [按配置](time_summary.csv) · [留一轮](drop.csv) · [单位收益](unit.csv)。计时列 vs24 按 Joint24 R2 归一到 100%，参考归档 R1 与该版码流一致。
- [参数与状态](memory.csv) · [对象](layout.csv) · [指令和只读数据](sections.csv) · [整数边界](bounds.csv)。固定存储量与程序运行对象分别记录。

## 模型依据与独立复核

- [计算量](operations.csv) · [原始计数](volume.csv) · [地址变化](differences.csv) · [替代首项](isolated.csv) · [整组干预](interventions.csv) · [按项停用](cut_summary.csv)。消融为开发集损失，正值表示开销增加。
- [秩](projection.csv) · [仿射约束](affine.csv) · [量化方案](law.csv) · [反馈方向](feedback.csv) · [末端重放](loop_summary.csv) · [实例](example.csv)。投影列使用近似目标，末端整数净荷单列。
- [开发重放](audit.csv) · [预检](pre.csv) · [历史留出流](bvi_points.csv) · [片源等权](bvi_summary.csv)。留出流正值表示节省。CTC 不参与调参，未做完整视频编码、正式全帧或服务器测试。
