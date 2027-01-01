# SIR-D6-89　Line89 提前生成亮度预测与原生复核

[方法与结论](../../../atg_e10_mixed/sir_d6_89.md)

Line89，身份 0xD7BA。绝对 BD-rate 使用原重训练 Current，直接增量另对照 Core57 和 567。原生写入沿用原始选择，逐点独立解码核验。主窗 BD-rate 负数为节码。开发和复核区逐点节省为正值。
- [主窗汇总](bd_summary.csv) · [逐序列](bd.csv) · [原始四点及分量](ctc.csv) · [直接码率](payment.csv) · [单点替换](qp.csv) · [替换汇总](qp_summary.csv) · [计费明细](native_ctc.csv)。
- [计时汇总](aggregate.csv) · [代表点](point.csv) · [同核时序](mainclock.csv) · [删轮检查](sensitivity.csv) · [对567效率](unit.csv) · [实际布局](layout.csv)。
- [同名C](classmatch.csv) · [配置与集合分解](gap.csv) · [帧级字节校验](equality.csv) · [分段](islice_scope.csv) · [逐帧码量](pictures.csv) · [分解](islice_gap.csv)。
- [实验清单](panel.csv) · [采集](identity.csv) · [覆盖](scope.csv) · [参数](params.csv) · [配置](plans.csv) · [动作](actions.csv) · [位宽](width.csv) · [来源](sources.csv)。
- [开发消融](summary.csv) · [作用位置](by_stage.csv) · [同点对照](pairs_mean.csv) · [开发分解](effects.csv) · [逐帧载荷核验](replicated.csv) · [选择依据](decision.csv)。
- [复核汇总](check_avg.csv) · [逐点复核](native_check.csv) · [开发时间](average.csv) · [错误标识](guards.csv) · [独立源码包复建](clean.csv)。
