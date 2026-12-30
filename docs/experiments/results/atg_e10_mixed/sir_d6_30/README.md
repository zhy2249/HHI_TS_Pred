# SIR-D6-30　历史状态与当前观测的联合读出

[研究报告](../../../atg_e10_mixed/sir_d6_30.md) · [版本身份](catalog.csv) · [模型摘要](cards.csv) · [前一轮](../sir_d6_29/README.md)

## 冻结短窗

- [样本](panel.csv) · [计费位、PSNR 与重建核验](ctc.csv) · [单点](raw_rate.csv) · [逐片直接曲线](bd.csv) · [分量汇总](bd_summary.csv) · [单点替换](qp.csv) · [逐 QP 汇总](qp_summary.csv) · [删片](stability.csv)。新增 132 点，复用同窗 1,628 点。负数表示节码。单点替换不可叠加。
- [整数算术](packets.csv) · [重建](checks.csv) · [标识拒绝](negative.csv) · [按帧段和类型拆分](frame_points.csv) · [片源等权](frame_summary.csv)。分帧节省以正值表示，单位是原文件百分点。开头两帧和帧内图像是不同划分。
- [逐轮](times.csv) · [逐点](time_points.csv) · [CPU 汇总](time_summary.csv) · [删轮敏感性](drop.csv) · [单位收益](unit.csv) · [与旧版本直接比值](effect.csv)。六点七程序，预热一轮，正式七轮。
- [模型及状态](layout.csv) · [程序段](sections.csv) · [同任务依赖](dependency.csv) · [依赖汇总](dependency_summary.csv)。对齐字节与模型有效数据分列。

## BVI-DVC 分区

- [二次投影](cancellation.csv) · [写入规则](early_summary.csv) · [读出方向和共享](flex_cards.csv) · [逐配置](flex_summary.csv) · [量化尺度](high_cards.csv) · [尺度汇总](high_summary.csv) · [量化感知训练](qat_cards.csv) · [分配置](qat_summary.csv)。
- [定点检查](integer.csv) · [示例](example.csv) · [分量](lanes.csv) · [开发流预检](pre.csv) · [四点试跑](pilot_points.csv) · [试跑计时](pilot_time.csv) · [汇总](pilot_roll.csv)。
- [历史复核](bvi_points.csv) · [按片平均](bvi_summary.csv)。拟合 19 片、开发 4 片、复核 6 片。节省为正，单位是原文件百分点。无原视频重编码、编码计时、全帧或 DQ8 续跑。
