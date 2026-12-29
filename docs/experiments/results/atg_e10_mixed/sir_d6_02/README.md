# SIR-D6-02　条件差分与 44 点短窗复核

[技术报告](../../../atg_e10_mixed/sir_d6_02.md) · [上一阶段](../sir_d6_01/README.md) · [原 567](../nj3/q2/points.csv)

## 主要结果

- [版本与来源目录](catalog.csv) · [输入窗口](panel.csv) · [码量及分量](ctc.csv) · [逐点摘要](match.csv) · [实际与名义变化](raw_rate.csv)。完整 Current 和 567 与原档逐字节一致。计入新标识，排除 SEI。PSNR 沿用重建哈希一致的 Current 值。Flux8 为八位主候选，Mix4 为四位轻量候选。原始文件和完整日志不上传。
- [四点 BD-rate](bd.csv) · [按片等权](bd_summary.csv) · [逐片逐 QP 替换](qp.csv) · [分 QP 汇总](qp_summary.csv)。LB7 为七片，LBC、LBE 各为其中四片和三片，RAC 为四片 C。先积分 Y、U、V 再作 6∶1∶1 加权。负值有利。单点替换只将该点的完整 RD 元组换为实测，另三点保留参考。非三点补测，不相加还原整体。
- [CPU 时间比](time_summary.csv) · [逐点](time_points.csv) · [逐轮](times.csv) · [负向标识](negative.csv)。六个同名 Class C 计时点，预热后五轮中位数。逐点时间比等权，pooled 另按合计时长计算。每点同核，LB 和 RA 并行两路。时间不是全序列性能。
- [接收方向](ctc_units.csv) · [37 项和旁路](ctc_credit.csv)。本项使用名义费用，增量为相对 567 的百分点，正数有利。delta 为八位相对 A4 的变化。仅用于解释已冻结版本，未从中回选参数。

## BVI-DVC 研究边界

- [位置和幅值筛查](fields.csv) · [非空组实际比例](rates.csv) · [延后符号敏感性](delay_cost_total.csv)。前两项的 anchor=0、1 对应 567 和 S16-Q8，by=0、1 对应语法层级和原上下文。字段标签是脚本内同序号的一组候选，同列在不同语法中含义可不同。详见本地材料包 first.hpp。符号敏感性是假设性费用，没有改变实际时序。
- [四源选型](q_summary_select.csv) · [六源历史复核](locked_summary_check.csv) · [BVI 复核流整数计费](arithmetic_totals.csv)。前两表为冻结决策名义费用，S4 为原结构四轮，S6 为同结构六轮，半量和限幅对照另列。BVI 的 actual 为重放文件相对 567 的额外节省，total 为相对 Current 的整体节省，分母为原始文件比特，包含 SEI，正数有利。这些数值不能作为新测 BD-rate。6 个复核源此前在 S16 中已被观察，且被 A4 用作开发源。
- [BVI 原流内的现场概率复算](live.csv) · [附加内核计时](timings.csv)。后者只计数值读写，单位为 ns/事件。新技术是对原 567 的附加改动，保留旧依赖。未改动训练与验证的分组。
