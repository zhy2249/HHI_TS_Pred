# TQ10　离线数据与复算索引

[理论报告](../../atg_tq10/README.md) · [目录](catalog.csv) · [序列、QP、窗口及来源指纹](cases.csv)

均为原始重训练 Current 数值档案分析。i 是 TQ9 延续编号 6 至 31。6 至 17 拟合，18 至 22 开发，23 至 30 是 LB 留出，31 是 RA 留出。所有点均没有新增实际编码和解码、Y/U/V 或 6∶1∶1 BD-rate 结果。下述节省正值为改善，单位为完整窗口计费量的百分数。

| 记录 | 内容 |
|---|---|
| [主候选逐点](window.csv) · [逐点明细](points.csv) · [范围汇总](summary.csv) | X2 的声明口径、X1 与 X3 等对照。gain 为原代理节省，reserve 为预扣标识，pooled 按码量合并 |
| [矩阵规则](exitfit.csv) · [公共基对照](matched.csv) · [两平面与联合标签](pooled.csv) | 角度、坐标和出口。short 与 long 是短段和延长载体后相差不超过 1 bit 的比例，不代表帧数 |
| [Q12 与回溯](path.csv) · [对应均值](pathmeans.csv) · [敏感性](risk.csv) | 浮点、定点、计费与投影口径。post 与 Q12post 是投影估计 |
| [单出口与角度范围](hindsight.csv) · [逐点界](limits.csv) · [价格对照](dual.csv) | 按不同限制求事后边界 |
| [共同表上下界](exact_bound.csv) · [下界见证](primal.csv) · [独立重算误差](repeat.csv) | 按帧间 0 与帧内 1 分列。每组两行相加。numerator/denominator 为上界分数。attained 或 achieved 仅为事后已找到的表 |
| [候选门限](budget.csv) · [附加计算价值](decision.csv) · [触发档位](decision_model.csv) | 假设费用、二次访问规模，未测整机耗时 |

共享索引表的编号 0 代表恒等。其余从 1 起，按 16 个扫描位的无序对字典序排列，每对依序取 k 为 1、−1、2、−2、4、−4、8、−8、16、−16、32、−32。表的 policy 为四个出口对应的编号。原始数据生成方式见 [TQ7](../atg_tq7/README.md) 和 [TQ9](../atg_tq9/README.md)。完整数值材料留在本轮独立复算包。
