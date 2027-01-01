# SIR-D6-62　历史通道之间的信息传递与条件顺序

[方法与结论](../../../atg_e10_mixed/sir_d6_62.md)

72 条 BVI-DVC 旧流。各自 Current 文件比特归一，先片内再片间等权。正号表示节省百分点。无新 CTC 测试。

- [来源](input.csv) · [逐流复算](verified.csv) · [导数及范围](proof.csv)。输入按片源名称，结果表按同一片源的数值编号，i 是流编号。
- [求解](convergence.csv) · [矩阵](operators.csv)。非零数按槽出现频率统计。volatile 表示任一行不满足严格行和收缩的槽出现率。
- [整数载荷](replay.csv) · [逐点](points.csv) · [分片](clips.csv) · [语法](roles.csv) · [平均](summary.csv) · [直接比较](direct.csv) · [直接平均](compare.csv)。paid 是整数载荷，nominal 是名义费用。early 是第 0 和 1 帧的名义贡献。
