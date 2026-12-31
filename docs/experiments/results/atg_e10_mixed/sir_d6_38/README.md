# SIR-D6-38　条件概率互补与记忆分解

[方法与结论](../../../atg_e10_mixed/sir_d6_38.md)

仅使用[配对清单](../sir_d6_37/panel.csv)中 36 对 BVI-DVC Current 短流，52 点拟合、20 点开发。以 Current 文件位数归一，比较 Cover37 的常规概率读出，正值为节省百分点。没有新 BD-rate 或速度结果。

- [插值曲线](profiles.csv) · [任务分解](summary.csv) · [逐点](trials.csv) · [整数载荷](stage.csv)。k=2 为 Cover37，k=5 为常规行以 0.75 插值，k=6 为仅将常规行替换为 Joint24。
- [单字段](recovery.csv) · [联合抽样](subset.csv) · [多轮名义收益](recovered_summary.csv) · [历史分量](dual_summary.csv) · [地址选择](dual_keys.csv)。角色编号见[第 37 轮任务名](../sir_d6_37/roles_select.csv)。
- [实际重放](overlap.csv) · [逐点增量](overlap_points.csv) · [增量汇总](overlap_summary.csv) · [反馈训练](echo_summary.csv)。用于检查概率差与错误反馈的重叠。
