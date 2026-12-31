# SIR-D6-55　邻域等价类与共享幅值读出

[方法与结论](../../../atg_e10_mixed/sir_d6_55.md)

已有 BVI-DVC 52 条拟合、20 条开发流，使用第 37 轮配对清单。以 Link42 作为直接参照，同点 Current 文件比特归一，每片内等权后各片等权。payload 为整数算术载荷，差值为正表示节省百分点。名义贡献按整流归一。

- [逐图标签](picture.csv) · [高位判别](mark.csv) · [位置对齐](alignment.csv) · [流核对](streams.csv) · [范围](counts.csv)。streams 和 counts 中 first 是高位标记计数。开发组汇总中 first 指幅值第一级判断贡献，front 为前两个编码位置的贡献，intra 和 inter 是已核对的 I 与 B 图像贡献。
- [类覆盖](coverage.csv) · [候选定义](layouts.csv) · [条件拟合](profits.csv) · [空间对照](wave_cost.csv) · [偏置近似](wave_center.csv)。拟合的二阶目标保留样本权重，不是实际节省。
- [共享方案](design.csv) · [定点系数](filter.csv) · [压紧参数和界限](packed.csv) · [同点直接比较](direct.csv) · [直接比较汇总](comparison.csv)。
- 条件排列的[载荷](main.csv) · [逐点](main_points.csv) · [汇总](main_summary.csv)。
- 已完成路径的[载荷](wave.csv) · [逐点](wave_points.csv) · [汇总](wave_summary.csv)。
- 共享整数滤波器的[载荷](thin.csv) · [逐点](thin_points.csv) · [汇总](thin_summary.csv)。
