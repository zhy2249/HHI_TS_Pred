# SIR-D6-63　系数幅值与下一非零位置的联合传递

[方法与结论](../../../atg_e10_mixed/sir_d6_63.md)

BVI-DVC 72 条旧流。开发片源内先对点等权，再按 4 个片源等权。各流按各自重训练 Current 文件位数归一，正号表示节省百分点。

- [输入核验](input.csv) · [逐流费用](bounds.csv) · [位置与幅值的互换](transfer.csv)。输入表 bits 是原事件文件摘要，其它表为参考码量。sector 0 为全部，1、2 为同对角和跨对角，3、4 按 inter 条件，5、6 为头两帧及余下帧。
- [类别](classes.csv) · [信息占比](share.csv)。此处 3、4 分别为头两帧和余下帧，mode 0 为奇偶，1 为单位幅值，2 为单位幅值与奇偶联合。
- [条件拟合](fit.csv) · [载荷](prices.csv) · [逐点](points.csv) · [平均](summary.csv) · [片源](clips.csv) · [直接逐点](direct.csv) · [直接比较](compare.csv)。forward 为维持原序，reverse 为先传位置。
- [独立读回](proof.csv) · [算术差异](ranges.csv) · [算术平均](arithmetic.csv)。读回依赖已记录的条件分支，不是完整视频解码。
- [缩减分支](limit.csv) · [代价](trade.csv)。extra 为额外前瞻，−1 保持原序。
