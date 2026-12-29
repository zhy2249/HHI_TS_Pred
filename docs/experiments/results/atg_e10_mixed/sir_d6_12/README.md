# SIR-D6-12　Axis4 与 Axis8

[理论、算法和实验](../../../atg_e10_mixed/sir_d6_12.md) · [身份清单](catalog.csv) · [输入窗口](panel.csv) · [符号来源](captures.csv) · [核验](match.csv) · [身份负例](negative.csv)

## 实际码量与复杂度

- [汇总](bd_summary.csv) · [四点直接积分](bd.csv) · [配置差异](split.csv) · [实际码率及 PSNR](ctc.csv) · [单点](raw_rate.csv) · [各基准差异](point_differences.csv)。固定决策算术写出和原生解码，负 BD-rate 有利。
- [逐 QP 汇总](qp_summary.csv) · [逐片逐 QP 替换](qp.csv) · [去片敏感性](stability.csv)。一次仅替换一个实测点。
- [解码时间](time_summary.csv) · [六个工作点](time_points.csv) · [五轮及预热](times.csv) · [计时波动](sensitivity.csv) · [存储](memory.csv) · [程序分区](sections.csv) · [567 归一效率](value567.csv)。Axis4 无同批 Pulse4 计时。
- [BVI 35 流](bvi_charges.csv) · [完整文件](bvi_bits.csv) · [已核验事件](verification.csv) · [访问](load.csv) · [逐点负担](traffic.csv) · [旁路转入](ep.csv)。
- [匹配基线](fee_total.csv) · [分片](fee_clips.csv) · [逐点](fee_points.csv) · [QP](fee_qp.csv) · [名义与整数差异](residual_budget.csv) · [历史能力](capacity.csv)。Axis8 对 Pulse8，Axis4 对 Pulse4，正为占 Current 的节省百分点。BVI 文件含 SEI，CTC 不含。

## 验证与消融

[原上下文多尺度检验](curves.csv) · [方向初筛](sign_test.csv) · [联合回归](ml_test.csv) · [符号和幅值通道](link_score.csv) · [方向与缓存](lag_comp.csv) · [逐开发片源](lag_clip.csv)。

拟合和开发均按原 BVI 片源分组。最终冻结的 Axis8 采用 k=1、b=9，Axis4 采用 k=0、b=8。b 是索引位数。k=3～5 只用幅值调制项，k=0～2 采用两项联合。二阶估计、名义费用和四点实测曲线分开记录。