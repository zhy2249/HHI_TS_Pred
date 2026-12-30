# SIR-D6-28　直接概率与单次仿射状态更新

[研究报告](../../../atg_e10_mixed/sir_d6_28.md) · [版本身份](catalog.csv) · [记录和模型](cards.csv) · [重构前](../sir_d6_27/README.md)

## 冻结短窗

- [样本身份](panel.csv) · [计费码量和分量](ctc.csv) · [实测单点](raw_rate.csv) · [逐片积分](bd.csv) · [平均](bd_summary.csv) · [单点替换](qp.csv) · [替换汇总](qp_summary.csv) · [删片](stability.csv)。重训练 Current、567、Joint27 等以相同窗口直接积分，BD-rate 负值较好。单点替换不能相加。
- [算术摘要](packets.csv) · [重建核验](checks.csv) · [错误信令](negative.csv) · [分图像](frame_points.csv) · [分图像汇总](frame_summary.csv)。复用 1,320 个参考点。新增四版 176 点、5,696 帧次。分图像增量相对 Joint27，按 Current 归一，正数为节省。
- [逐轮耗时](times.csv) · [逐点](time_points.csv) · [同配置](time_summary.csv) · [留一轮](drop.csv) · [相对 567 单位开销](unit.csv) · [直接对 567 及删轮敏感性](effect.csv)。正式短窗使用 R2 构建，七程序同核轮换。
- [固定参数](memory.csv) · [软件对象](layout.csv) · [程序段](sections.csv) · [原生编译和旁路](stock.csv) · [定点检查](proof.csv) · [重算实例](example.csv)。递推向量单列，保留 567 基础状态。

## BVI-DVC 分区

- [教师和基础项](baseline.csv) · [单步拟合](autoregression.csv) · [连续投影](projection.csv) · [单层原型](pilot_roll.csv) · [原型解码](raw_points.csv) · [原型记录](raw_time.csv) · [独立码流检查](raw_check.csv)。Raw28 是开发计时诊断，不能与主面板混用。
- [整数化配置](round_plan.csv) · [整数化重放](round_roll.csv) · [合并](cluster.csv) · [训练结构](planned.csv) · [编号](share_plan.csv) · [合并前后重放](share_roll.csv)。正数表示载荷节省，单位为原文件百分点。
- [R1 预检](pre.csv) · [R2 预检](pre2.csv) · [紧凑与展开](audit.csv) · [历史复核](bvi_points.csv) · [历史片源等权](bvi_summary.csv)。独立片源拟合、开发和复核，历史流只做增量检验。CTC 未参与本轮参数和结构选择。没有原视频重编码、编码计时、正式全帧或 DQ8 续跑。
