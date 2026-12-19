# E10 Light · 逐点数据与程序指纹

[返回三组实验说明](../../atg_e10/07_light.md)

本页记录本地短窗。完整测量条件、模型、输入用途和限制见实验说明。归档标签 cur 是原始重训练 Current，old1、old2、old3 是 A0 的 VRM、PHSFAK、PHSFAKVRM。g0 为本包关闭版，g1、g2、g3 为 VRM-L、W1、U3p deep。交付版 source.zip 的 SHA-256 为 `04d90d39b5d6b6775bc0309fc4753a6e0148f0cbf8d38a47f90e96cbd93cd7eb`。

编码效率取 LB_HIGH 的 C/E 七片 32 帧固定决策、四 QP 点，计费位含 SPS 扩展以及实际封装差，不计 MD5 SEI。file_bits 保留完整文件长度。Current 为历史原生参考。三组交付程序均已逐帧核验。A0 对照的 LB 曲线见[原始数据](../atg_e10_20261217/A0/README.md)。没有补点。单 QP 替换为曲线诊断，不代表该 QP 的独立 BD-rate。原生 41 帧、2 帧、3 帧表是单点一致性资料，不混入 32 帧主组。

计时表 all 包含 28 点的两轮结果。pressure 为其中四点，另在该四点同时测量 old1、g0。不要重复计算子集。CPU 时间单位为秒。group1_activity 中的 price_saving 是按实际区间变化计算的价格收益，不能当作整个文件的实测位差。只按活动频率作解释。


| 查询文件 | 内容 | 行数 |
|---|---|---|
| [detail.csv](detail.csv) | 逐片逐 QP 与参考点 | 196 |
| [curves.csv](curves.csv) | 四点分量和加权值 | 70 |
| [means.csv](means.csv) | 分类和七片等权汇总 | 30 |
| [qp.csv](qp.csv) | 单 QP 替换诊断 | 280 |
| [ce_g1_g2_g3.csv](ce_g1_g2_g3.csv) | 84 条完整码流的原生核验 | 84 |
| [ra.csv](ra.csv) | RA 原生与重建指纹 | 4 |
| [lb.csv](lb.csv) | LB Class B 原生与重建指纹 | 4 |
| [probe.csv](probe.csv) | 原生对重放逐字节比对 | 3 |
| [group1_activity.csv](group1_activity.csv) | 时域模型各语法族访问统计 | 20 |
| [clock.csv](clock.csv) | 计时原始记录 | 240 |
| [perpoint.csv](perpoint.csv) | 逐点正反两轮时间 | 136 |
| [time.csv](time.csv) | 计时汇总 | 10 |

[输入、可执行文件与逐表 SHA-256](catalog.json)
