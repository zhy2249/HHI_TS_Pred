# SIR-D6-61　行列极性与直接符号的连通性

[方法与结论](../../../atg_e10_mixed/sir_d6_61.md)

使用第 4 轮和第 60 轮相符的直接符号，按原先的 52 条 BVI-DVC 流拟合、20 条不同片源流开发。保持相同的常规行和其它旁路，按各自 Current 文件位数归一后先片内再片间等权。节省为正，单位为百分点。没有新增 CTC 或正式视频编码。

- [输入身份](streams.csv) · [逐流核对](source.csv) · [分组计数](counts.csv) · [相对覆盖](coverage.csv)。three 和 five 表示三边和五边路径总数，at3 和 at5 是有对应路径的位置数。previous 是所有前缀长度之和。beyond 为连通但没有三边或五边路径的位置。
- [穷举](proof.csv) · [模型](models.csv) · [分组二次费用](bygroup.csv)。pool 系列跨类别共享一套读出。
- [原始载荷](cost.csv) · [逐点差值](points.csv) · [平均](summary.csv) · [直接比较](direct.csv) · [增量](increment.csv)。ideal 表示行中心名义节省，payload 表示重放载荷。
