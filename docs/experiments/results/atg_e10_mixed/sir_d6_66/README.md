# SIR-D6-66　跨上下文共享一次选择

[方法与结论](../../../atg_e10_mixed/sir_d6_66.md)

沿用第 65 轮 52 条拟合流与 20 条开发流。正值表示额外节省百分点，按各自原始 Current 文件位数归一，片内再片间等权。

- [候选](plan.csv) · [分段](epochs.csv) · [交替训练](fit.csv)。a2 按槽、a3 按上下文、a4 按语法与行区间、a5 按槽与原始行区间。h0 逐帧、h6 连续 B、h7 各层独立。
- [名义费用](nominal.csv) · [平均](direction.csv) · [重放清单](selected.csv)。guard 为包括不启用选项的混合值，upper 为已学习组内无代价选择。两者均不是 BD-rate。
- [重放](live.csv) · [逐点](points.csv) · [平均](summary.csv) · [直接增量](increment.csv) · [直接平均](direct.csv)。hard 显式索引，mix 同步预测，fixed 固定修正。vsSlot 和 vsContext 分别使用第 65 轮 t2_2_2 和 t3_2_2。
- [逐流限制](partition.csv) · [限制的代价](losses.csv)。依次比较免费逐址、候选受限、分组受限与概率混合。
