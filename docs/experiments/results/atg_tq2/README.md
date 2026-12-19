# TQ2　H8 独立阶段数值记录

2026-12-19。以原始重训练 Current 为参考，LB_HIGH，四点 QP22、27、32、37。每个目录的 points、curve、mean、qp、fees 分别为参考及候选码率与 PSNR、逐片四点、类别和等权平均、单点替换 PCHIP 及含头部的码量分布。单位为 kbps、dB 和百分数。固定决策整数重放使用 Current 质量。分析见[研究报告](../../atg_tq2/README.md)。

- [H8 七片 32 帧](hCE32/mean.csv) · [逐点](hCE32/points.csv) · [逐片](hCE32/curve.csv) · [逐 QP](hCE32/qp.csv) · [冻结模型限域](hParts/mean.csv)。
- [H8 开发](hdev/mean.csv) · [异位三帧](halt3/mean.csv) · [单片异位 32 帧](halt32/mean.csv)。
- [U32 七片](uCE32/mean.csv) · [异位三帧](ualt3/mean.csv) · [单片异位 32 帧](ualt32/mean.csv)。
- [共同对照](comparison.csv) · [首帧和后续](segments.csv) · [量化局部检查](local.csv)。
- [原生复编码](direct.csv) · [交付版解码](pack.csv) · [研究原型解码](native.csv)。
- [交付版计时](cpuPack.csv) · [交付版中位数](statsPack.csv) · [研究原型同轮](statsB.csv) · [早期实现](statsA.csv)。
- [模型存储](table_sizes.csv) · [源代码差异清单](changes.csv)。表内 int16_bytes 为含统一二进制表头的紧凑表示估算，已分发 H8 使用 int8_bytes。编码 CPU 有并发负载，仅作开销线索。

原始源码 ZIP 的 SHA256 为 c9d682f2cfeee95cd40b820e66d5a471fbbcc97f1f6f75a14b834842d6a631c8，完整工程为 d17325f7666e6cc5dc3d168a80a68cc16bae126e9c14968f3da2531a16e7caa0。完整工程和宏 0 均通过默认目标构建。宏 0 在两个三帧 QP37 点逐字节复现 Current。
