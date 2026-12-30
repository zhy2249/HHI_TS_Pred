# SIR-D6-32　初值、更新范围与代价

[数学原理、实现与结论](../../../atg_e10_mixed/sir_d6_32.md) · [程序及资源](cards.csv) · [数值实例](example.csv)

- [开发验证](native_select.csv) · [开发计费](fee_select.csv) · [开发平均](fee_select_summary.csv) · [历史复核](native_check.csv) · [复核计费](fee_check.csv) · [分配置平均](fee_check_summary.csv) · [错误信令](negative.csv)。预测参数以 Slim30 为起点。正值为节省，按 Current 原文件比特归一。无需把新旧曲线相减。未做本轮 CTC 或全帧实验。
- [程序轮换记录](pilot_time.csv) · [分点](pilot_points.csv) · [四点汇总](pilot_roll.csv) · [删轮](timing_check.csv)。每点预热一次，六轮计时，额外时间以同批 Slim30 为直接分母。开发计时不和复核节省合算效率。
- [阈值和更新策略](prior_plan.csv) · [开发结果](prior_select_summary.csv) · [复核清单](weigh_plan.csv) · [逐流](weigh_points.csv) · [复核平均](weigh_summary.csv)。初值为八分数。rate 为 99 表示不适应。其他值与本次有效地址数共同确定步长。Z 为基础表，S 为完整预测。增量分别相对本组固定版本，不能跨组比较为同一收益。
- [稀疏选择](policy.csv) · [表成员](members.csv) · [开发](project_select_summary.csv) · [复核明细](project_check_points.csv) · [复核平均](project_check_summary.csv)。S22、SF、SU 分别对应 Warm32、Few32、Rare32。行编号从 0 开始，权值用原地址掩码压紧，单位 B。这里单列整数载荷，实际封装结果见第一项。
- [直接叠加](hold_summary.csv) · [统一反馈](readout_summary.csv) · [分配](allocation.csv) · [状态预算](front.csv) · [邻域恢复核验](line.csv) · [模板形状](shape_summary.csv) · [块内方向方案](transport_plan.csv) · [方向结果](transport_summary.csv)。这些诊断仅用于衡量条件增量。
