# SIR-D6-69　按未来可观测性选择历史恢复方向

[方法与结论](../../../atg_e10_mixed/sir_d6_69.md)

BVI-DVC 既有 52 条拟合、20 条开发，LB 16 帧、RA 33 帧。增量按同点原始 Current 文件位数归一，再片内等权、片源等权，正号为进一步节省百分点。

- [公开资料与版本](sources.csv) · [拟合流](sources_train.csv) · [开发流](sources_select.csv) · [原有统计复核](training.csv)。公开实现仅作理论和构造参考，文件版本记录 Git blob 标识。
- [方向谱](spectrum.csv) · [分配](distribution.csv) · [秩布局](layout.csv) · [训练侧误差](matrix.csv) · [整数例](example.csv) · [范围](range.csv)。矩阵表中的 obs 是输出加权误差，sens 是对应的直接跳过基准，均不是估计节码量。
- [原记录](observed.csv) · [各入口](entry.csv) · [逐点](points.csv) · [平均](summary.csv) · [逐片](clips.csv)。paid 是相对 Core57 的整数载荷增量，ideal 为名义费用。bound 未核算快历史误差。输入核对次数包含不同候选重复使用同一位置。
- [直接差值](direct.csv) · [平均直接差](compare.csv)。read2 和 mse2 具有相同的参数容量。alloc14 改变分配和最坏计算量。
