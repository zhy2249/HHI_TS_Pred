# SIR-D6-04　P128 和 L128 的路径共享

[推导与方法表](../../../atg_e10_mixed/sir_d6_04.md) · [上一阶段](../sir_d6_03/README.md)

## CTC 冻结结果

- [实验编号与指纹](catalog.csv) · [片名与测试范围](panel.csv) · [逐点码量和分量](ctc.csv) · [每点哈希核验摘要](match.csv) · [逐点实际比特差](point_differences.csv) · [名义及实际单点结果](raw_rate.csv)。历史五个版本沿用前轮原生解码记录。Current、567、R38 的文件重新逐字节复现。对 P128 和 L128 新增 88 条整数重放与原生解码流，三分量重建哈希一致。按去 SEI、计入新信令的原项目口径计费，沿用同重建的原始 PSNR。
- [各配置逐片](bd.csv) · [直接积分及等权结果](bd_summary.csv) · [每片每 QP 替换结果](qp.csv) · [分 QP 汇总](qp_summary.csv)。负数有利。LB7 包含 LBC 和 LBE，RAC 只有同名四片 C。逐 QP 表仅替换该点的完整实测元组，保留三点参考，不相加还原 BD-rate。
- [计时](time_summary.csv) · [逐点](time_points.csv) · [逐轮](times.csv) · [敏感性](sensitivity.csv) · [旁路变化](ep.csv) · [存储](memory.csv) · [错误标识测试](negative.csv)。每点同一逻辑核，预热后五轮平衡轮换，逐点进程 CPU 秒中位数之比再等权。中断前已完成 36 次，复核后沿用。计时包含启动和哈希。原版 A4、R10 未在本轮重测。

## BVI-DVC 与设计证据

- [整数汇总](bvi_charges.csv) · [整数明细](bvi_bits.csv) · [消融与资源预算](comparison.csv) · [地址分配](assign.csv) · [读取次数](traffic.csv)。19 个拟合源、4 个选型源、6 个历史复核源。以含 SEI 原文件长度为分母，正数有利。A128 八位为 P128，F128 四位为 L128。Sub16 单开系数，A128other 只给其余任务加档，A128regular 只给常规事件加档。仅 BVI 整数表按真实码量统计，消融和其他研究为名义费用。读取次数只计指定向量，不表示硬件带宽。
- [完整位置与强制起点](path_counts.csv) · [48 个静态对照](probe_gain.csv) · [位置共享对照](grid_select_roll.csv) · [相同参数规模的六个对照](short_Q16_select_summary.csv) · [Rice 旁路](rice_roll.csv) · [原始符号](sign.csv)。grid 表的 raw、peak 分别相对 Current、567，其他相对 R38。Q16 的 extra 相对 567，符号研究相对等概率旁路。符号、Rice 记录和 Q16 写入试验均未叠加到两套冻结方案。没有将已观察片源视为全新盲测。
