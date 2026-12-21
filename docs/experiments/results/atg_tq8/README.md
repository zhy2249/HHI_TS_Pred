# TQ8　历史数据分析及数值核验

[完整推导和结论](../../atg_tq8/README.md) · [分析登记](catalog.csv) · [源记录指纹](sources.csv) · [初始口径](scope.md) · [候选确定过程](lock.md)

本轮没有新的编码、解码、码流重写、分量 PSNR、BD-rate 或时间测量。所有百分号指以完整窗口 Current 计费量归一的离线等效量，节省为正。没有补点。

## 一　位置与共同读出

- [六窗输入](inputs_q.csv)、[费用核对](layers.csv)、[切换一位的代价](available.csv)、[分组补偿](pooling.csv)。Q 主组是前四行，追加组为最后两行。lock=1 约束相同 DQ 终态。允许费用为等效 bit。upto 和 availability 是 0 至 1 的比例。valuable 是假定额外目标的模型量。pooling 的 conservative 和 net_if_free_switch 分别用多次访问中的大、小成本。
- [双翻转覆盖](mask_checks.csv)、[周期八 64 类](masks.csv)、[排序](mask_selection.csv)。额外节省仅相对于 A 至 C 的最低费用。选型分数和验证分数分开。
- [原路径复查预算](gates.csv)、[读取价值](information.csv)。limit=1e9 表示无限额。addition 是超出原终态重排的增量，combined 已含原终态重排。
- H 组使用两个追加窗口。[免费与收费](twin_ideal.csv)、[共同表](twin_rules.csv)、[限制最差块](twin_safe.csv)。T 为 DQ 终态，K、L 为非零数和末位置奇偶，H、L 在 HL 读出中特指高槽和低槽命中数的奇偶。TS 为终态和高槽命中奇偶。读出均由候选自身确定。动作 0、1、2 分别表示原规则、同号和异号联合恢复。
- U 组四个主窗口只覆盖首帧。[放宽](grid_ideal.csv)、[共享](grid_rules.csv)、[容差](grid_safe.csv)。规则字符串在 r 之后的数字依次索引原研究动作 0、8、10、14。真实收费取用历史观测的分数位和失真。

## 二　重建几何与有限动态规划

- [短窗成对记录](short_pairs.csv)、[长窗成对记录](long_pairs.csv)、[拟合系数](coeff.csv)、[选型](selection.csv)、[位移与价差](geometry.csv)、[放宽界](geometry_limit.csv)、[原字不变](frozen_word.csv)。long_pairs 的 poc 列为窗口图像数。pulse 和 active 分指一零或二一两种外侧幅值。短窗没有最终误差标签，geometry 的 late 在短窗只是复制主价格，不可另作证据。PCHI 包含外侧类别、中间非零、入口四状态和帧内标志。
- [原位低成本修正算例](examples.csv)、[有限穷举](exhaustive.csv)、[同模型分解](decomposition.csv)、[准入门限](admission.csv)。fixed、recovered、gross 依次为固定旧赢家、重选收回和两项之和。这里的旧赢家指代理模型的最优项。
- [静态筛选](short_fit.csv)、[静态全表](short_envelope.csv)、[条件读出](adaptive_fit.csv)、[映射](adaptive_map.csv)、[相位选型](phase_fit.csv)、[相位全表](phase_all.csv)、[价格压力](stress.csv)。tax 是非零代理价格倍率，cap 是幅值枚举上限并保留更大原级，tilt 为两位置价格差。stress 中在一侧单独加价。base 和 old 均代表原格点，任何 net24 或 flag 列对这类对照不表示真实应付费用。free 和 choose 是在各自菜单内逐 TU 放宽的结果，不能直接部署。
- [长窗范围](long_coverage.csv)、[长窗代理](long_envelope.csv)、[真实位置价差](observed_price.csv)。各 obs_ 文件按位置是否跨扫描编号的 16 位段及符号分层。该分层未承诺对应所有几何下的实际系数组边界。
- [P2 逐点](points.csv)、[QP 分层](strata.csv)、[汇总](summary.csv)。pair 为 P2，quad 为 P4，K=2 时 g0_8 为 B2。eff 为毛值，flag 为每窗统一减 24 bit 的敏感性，pooled 按总码量合并，其余均值按点等权。held 为长窗历史保留子集。本轮短窗建模时已见其中同名序列，不能当作独立新片名。
