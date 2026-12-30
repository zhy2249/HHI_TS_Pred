# SIR-D6-21　两种基础表与两种终点更新的交叉比较

[理论与实现](../../../atg_e10_mixed/sir_d6_21.md) · [程序身份](catalog.csv) · [模型身份](cards.csv) · [原窗口](panel.csv) · [重建核验](match.csv) · [负例](negative.csv)

## 冻结后短窗

- [四点汇总](bd_summary.csv) · [逐片](bd.csv) · [实际码量和 PSNR](ctc.csv) · [单点](raw_rate.csv) · [每次剔除一片](stability.csv) · [单个 QP 替换](qp_summary.csv) · [逐片替换](qp.csv)。直接对各基线计算。BD-rate 越负越好。QP 替换结果不可相加。
- [时间汇总](time_summary.csv) · [逐点](time_points.csv) · [完整轮换](times.csv) · [删轮范围](sensitivity.csv) · [固定和动态资源](memory.csv) · [相对 567](value567.csv) · [编译后段大小](sections.csv)。336 条计时含预热，正式比较 7 轮。
- [增量](phase.csv) · [逐点](phase_points.csv) · [逐源](phase_clips.csv) · [QP](phase_qp.csv) · [交互](interaction.csv) · [逐点交互](interaction_points.csv) · [行变化](exposure.csv) · [任务费用](roles.csv) · [旁路](ep.csv)。增量中以正数表示相对所列基线的额外节省。check 与 ctc 分开统计。
- [历史复核](bvi_charges.csv) · [逐 BVI 流](bvi_bits.csv) · [开发预检](precheck.csv)。BVI 不计算正式 BD-rate。19 个拟合片源与 4 个开发片源分离，另 6 个片源用作历史复核。CTC 只用于冻结后检验。

## 数学假设与消融

| 问题 | 记录 |
|---|---|
| 读出与写回的共同信息 | [二次估计](sketch.csv) · [有符号选择](split.csv) · [固定分组](signs.csv) · [整数对照](grid_summary.csv) |
| 八行系数的精确表示 | [插值对照](lines_summary.csv) · [等价版时间](Line21_points.csv) · [时间原值](Line21_native.csv) |
| 单次写回为何高估 | [参数](law_plans.csv) · [整数代价](law_summary.csv) · [误差分解](gap_law.csv) |
| 同一参数重复使用 | [完整路径](path_fit.csv) · [计划](shared_plans.csv) · [开发对照](shared_summary.csv) · [逐源](shared_sources.csv) · [排序](order.csv) |
| 作用与资源取舍 | [基础表和终点交叉](mix_summary.csv) · [逐源](mix_sources.csv) |

离线组合的基础表编号 0、10、18 分别代表原 Z4、266 表和 168 表。更新编号 −1、1、5、9 分别为 Wave18、总分、两小计、两小计加组偏置。未重新编码视频，未开展正式全帧或服务器测试。