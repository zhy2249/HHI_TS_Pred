# SIR-D6-65　从预看选参到同步条件混合

[方法与结论](../../../atg_e10_mixed/sir_d6_65.md)

BVI-DVC 52 条拟合、20 条开发。正号表示节省百分点，先片内再片间等权。分母为对应 Current 原文件位数。原上下文和 160 槽分别用 3、2 表示。

- [样本](source.csv) · [生命周期](clocks.csv) · [概率先验](prior.csv) · [逐流名义费用](ledgers.csv) · [名义界](certificate.csv)。0 逐帧、1 全窗、2 首两帧与后续、3 每四帧、4 按 I/B、5 逐 I 重置、6 逐 I 与进入 B 重置。数字按从 0 开始的索引。
- [同步与显式方案](plan.csv) · [显式先验](fixed.csv) · [显式选择](hard.csv) · [整数重放](live.csv) · [索引逐点计费](side.csv) · [索引平均](charge.csv)。v 的末位 0 为完整混合、1 为显式、4 至 64 为不同先验、257 为定点近似。
- [输入矩](moments.csv) · [离线和在线](online.csv) · [紧凑读出](small.csv) · [层级试验](layer.csv) · [父状态](parents.csv) · [抽取](extract.csv) · [范围核对](proof.csv)。f 和 t 的末位 0 为后验 512 B、1 为真值 512 B、2 为后验 128 B。t 第二项 0 逐帧、1 连续、2 各层独立、3 逐层回退、4 低层和临时副本。
- [逐点](points.csv) · [逐片](clips.csv) · [平均](summary.csv) · [逐点差](change.csv) · [直接比较](compare.csv)。paid 为实际整数载荷节省，nominal 为名义费用节省。
