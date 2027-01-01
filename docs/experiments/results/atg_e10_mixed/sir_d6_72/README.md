# SIR-D6-72　移位递推与有理函数基的条件价值

[方法与结论](../../../atg_e10_mixed/sir_d6_72.md)

固定重训练 Current 决策，按第 70 轮的 52 条 BVI-DVC 旧流拟合，另一组 20 条开发。分母为各点的 Current 完整文件位数，片内再跨片源等权。正数为相对 Core57 或指定直接对照的额外节省百分点。

- [公开材料](sources.csv) · [拟合流](sources_train.csv) · [开发流](sources_select.csv) · [矩阵复核](verified.csv) · [旧对照](controls.csv)。
- [核函数误差](identity.csv) · [坐标等价性](span.csv) · [整数范围](bound.csv) · [逐流误差](errors.csv) · [响应几何](geometry.csv) · [定点偏差](quantization.csv)。errors 中 peak、err_peak 是两倍等价差的绝对峰值。
- [模型](models.csv) · [原始记录](observed.csv) · [逐点](points.csv) · [平均](summary.csv) · [分片](clips.csv)。hidden 为 1 需真实宽历史。paid 是实际算术载荷节省，ideal 是行中心名义节省。
- [逐点差](direct.csv) · [直接比较](compare.csv)。memory 对 control 只统计三个移位状态的附加增量。
