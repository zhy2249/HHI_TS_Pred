# SIR-D6-57　单次概率映射与误差写回

[方法与结论](../../../atg_e10_mixed/sir_d6_57.md)

相同决策下重写候选，独立 HHI 原生解码。LB_HIGH 为 C、E 七片、32 帧，RA_HIGH 为同名 Class C 四片、33 帧。四点为 QP 22、27、32、37。负 BD-rate 为改善。程序身份 0xD7A7。重训练 Current 是主基线，567 为资源参考，Residue48 为父版。未重新搜索视频，未做正式全帧。

- [曲线输入](ctc.csv) · [文件长度](length.csv) · [冻结核验](native_ctc.csv) · [逐片](bd.csv) · [汇总](bd_summary.csv) · [逐 QP](qp.csv) · [分组 QP](qp_summary.csv) · [单点率比](raw_rate.csv) · [实际位数分解](payment.csv)。
- [同片源对照](matched.csv) · [两配置分解](gap.csv) · [逐图](pictures.csv) · [逐点分段](window_points.csv) · [片源](window_sources.csv) · [分段汇总](window_summary.csv)。
- [同核 216 次](clock.csv) · [逐工作点](point.csv) · [配置汇总](aggregate.csv) · [删轮变化](sensitivity.csv) · [单位资源收益](unit.csv)。[版本拒绝](guard.csv) · [软件布局](layout.csv)。state 为子流口径，fixed 是有效固定数据，conservative 计入整份文件。
- [开发流记录](native_select.csv) · [同点码量](gain_select.csv) · [汇总](score_select.csv) · [开发计时](pilot.csv) · [工作点](speed.csv) · [四点汇总](average.csv) · [候选比较](screen.csv)。[独立片源复核](native_check.csv) · [同点](gain_check.csv) · [汇总](score_check.csv)。BVI-DVC 结果为单点比值。
- [Link42 原始载荷](raw.csv) · [机制干预](points.csv) · [干预汇总](summary.csv)。高位组 high 按第 55 轮说明。正值表示节省，仅作为离线分析。[整数界限](limits.csv) · [尺度换算](scale.csv) · [映射反例](counter.csv)。
