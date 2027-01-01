# SIR-D6-58　有限表响应的条件价值和原布局量化

[方法与结论](../../../atg_e10_mixed/sir_d6_58.md)

旧 BVI-DVC，LB 16 帧，RA 33 帧。10 个拟合片源 52 条，4 个开发片源 20 条。按片内和片间等权归一。节省为正，单位是同点 Current 文件总位数的百分点。以下常规位试验统一保持既有旁路轨迹，不对应新封装或完整 BD-rate。

- [样本清单](panel.csv) · [原生行核验](native.csv) · [双路径](direct.csv) · [一致性](identity.csv) · [轨迹来源](record.csv) · [矩统计核验](moments.csv)。
- [分时](segments.csv) · [分流分任务](rates.csv) · [任务汇总](task.csv) · [前两帧贡献](timing_group.csv)。prior 为按 Z4 总和映射的行。guide 为历史 Joint24，core 为 Core57。
- [方向](paths.csv) · [拟合目标](training.csv) · [开发代理明细](proxy_detail.csv) · [开发代理](proxy.csv) · [小族穷举](sign_exact.csv)。
- [叶子矩信息](leaf_identity.csv) · [叶子模型](leaf_fit.csv) · [同条件消元](leaf_control.csv) · [坐标选择](coordinate.csv) · [对照检查](control_info.csv) · [定点模型校验](quantized.csv)。
- [方案间直接比较](direct_points.csv) · [汇总](contrast.csv)。主分数交互试验的 mix 使用 50% 真值，表项试验中的 mix 使用 25% 真值。
- 固定状态的[算术载荷](static.csv) · [逐点差异](static_points.csv) · [平均](static_summary.csv) · [语法贡献](static_roles.csv)。
- 完整反馈的[算术载荷](dynamic.csv) · [逐点差异](dynamic_points.csv) · [平均](dynamic_summary.csv) · [语法贡献](dynamic_roles.csv)。
- 相同变量条件的[算术载荷](control.csv) · [逐点差异](control_points.csv) · [平均](control_summary.csv) · [语法贡献](control_roles.csv)。
