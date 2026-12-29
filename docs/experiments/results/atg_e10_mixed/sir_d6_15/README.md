# SIR-D6-15　Arc384 与 Arc512

[推导、算法与实验](../../../atg_e10_mixed/sir_d6_15.md) · [版本与身份](catalog.csv) · [输入窗口](panel.csv) · [核验](match.csv) · [信令负例](negative.csv)

## 固定编码决策的实际四点

- [汇总](bd_summary.csv) · [逐片曲线](bd.csv) · [实际码量、PSNR 及来源](ctc.csv) · [单点](raw_rate.csv) · [各参考点差异](point_differences.csv)。负 BD-rate 表示节省。
- [单 QP 替换](qp_summary.csv) · [逐片替换](qp.csv) · [去片敏感性](stability.csv)。一次只替换一项，不能相加。
- [同核 CPU 计时](time_summary.csv) · [逐点](time_points.csv) · [交替五轮及预热](times.csv) · [波动](sensitivity.csv) · [参数布局](layout.csv) · [存储](memory.csv) · [程序](sections.csv) · [相对 567 的资源效率](value567.csv)。
- [BVI 历史复核](bvi_charges.csv) · [35 条旧流](bvi_bits.csv) · [相对 PrismS 的名义和实际增量](fee_total.csv) · [分片](fee_clips.csv) · [逐点](fee_points.csv) · [QP](fee_qp.csv) · [D4 名义对照](capacity.csv)。以 Current 为分母，正为比 PrismS 多省的百分点。
- [访问](load.csv) · [逐点负担](traffic.csv) · [旁路](ep.csv) · [Arc512 对 Arc384 的增量分解](composition.csv)。向量读取字节只覆盖输入、联合读出、静态项和选中写回。

## BVI 拟合与开发

- [敏感度](cover.csv) · [分组消融](first_avg.csv) · [精度](precision_avg.csv) · [读出类型](readfit_avg.csv) · [校准保留与移除](mixed_avg.csv) · [共用地址](s2_avg.csv) · [开发片源](s2_clips.csv)。开发的 loss、vsS、vsH 采用名义费用差，负为改善。Arc512 是 A512，Arc384 是 B384，均取 cover、tied=1。
- [完整代价](learn_J.csv) · [384 组](learn_K.csv) · [去交叉项](learn_S.csv) · [对角近似](learn_U.csv) · [全局对角](learn_N.csv)。这些是优化代理量，不换算为实际 BD-rate。

19 源拟合、4 源开发，冻结后复核其它 6 源和 44 个现有 CTC 短窗。历史模型和以往研究有样本暴露。本轮没有重新编码视频或开展正式全帧测试。