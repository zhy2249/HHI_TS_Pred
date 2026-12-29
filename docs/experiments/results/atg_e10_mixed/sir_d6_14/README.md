# SIR-D6-14　两种等价参数布局

[理论和算法](../../../atg_e10_mixed/sir_d6_14.md) · [原 PrismS 记录](../sir_d6_13/README.md) · [复用短窗及解码器](../sir_d6_13/ctc.csv) · [原始四点](../sir_d6_13/bd.csv)

- [同期原生汇总](cpu_summary.csv) · [逐点解码](measured.csv) · [原生五轮与预热](native.csv) · [相对 567 的资源效率](relative.csv)。bd_ref 引用已有相同流的结果。Index 和 Rank 与 PrismS 保持同一标识，区分程序指纹。
- [去重布局](folding.csv) · [BVI 八种等价实现](shape_summary.csv) · [开发计时明细](shape_times.csv)。这些是预测部分的离线耗时。
- [关停模块的名义损失](nominal.csv) · [逐点](nominal_points.csv) · [离线预测计时](times.csv) · [逐点耗时](cost_points.csv)。固定已训练参数，损失单位为 Current 文件码量的百分点。