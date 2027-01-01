# SIR-D6-71　按概率代价共用上下文读出

[方法与结论](../../../atg_e10_mixed/sir_d6_71.md)

BVI-DVC 的 52 条旧流拟合、异源 20 条开发。各点按对应重训练 Current 文件位数归一，片内再跨片源等权。正号为比 Core57 进一步节省的百分点。

- [原理参考](sources.csv) · [训练状态](ledger.csv) · [独立索引](models.csv) · [求解](learning.csv) · [区间](ranges.csv) · [边界](boundaries.csv)。Z 合入两个点积，H 单独读历史，X 只调整当前输入。logical 表示紧凑口径。
- [整数范围](integer.csv) · [穷举与融合核验](proof.csv) · [任意分配重放](replay.csv) · [区间重放](interval.csv)。static 对照按旧行写回。区间表中的 active 为启用检索次数，非零效果另见 change。
- [逐点](points.csv) · [逐片](clips.csv) · [均值](summary.csv) · [逐点差](direct.csv) · [直接比较](compare.csv) · [区间逐点](segments.csv) · [区间均值](split.csv)。paid 是整数算术载荷增量，nominal 是名义增量。
