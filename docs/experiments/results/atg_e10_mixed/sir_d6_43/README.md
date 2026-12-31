# SIR-D6-43　Exact43 对 Link42 的码流等价简化

[方法与结论](../../../atg_e10_mixed/sir_d6_43.md)

[所有表项的取值界](bounds.csv) · [穷举对照](exhaustive.csv) · [反馈推导](arithmetic.csv) · [实际程序和状态布局](layout.csv)。

- [BVI 开发选型](ranking.csv) · [首批](pilot_points.csv) · [第二批](fused_points.csv)。独立选型只使用已授权开发点。
- [20 点开发](validate_select.csv) · [35 点冻结复核](validate_check.csv) · [44 点短窗](validate_ctc.csv)。文件内容与 [Link42](../sir_d6_42/README.md) 完全相同。保留程序和输入、输出摘要。
- [原始比特和各分量](ctc.csv) · [四点平均](bd_summary.csv) · [逐序列](bd.csv) · [实际各 QP](raw_rate.csv) · [单点置换](qp.csv) · [置换汇总](qp_summary.csv)。码率、PSNR 和 BD-rate 均与第 42 轮字节相同的记录一致。
- [原始计时](clock.csv) · [逐点](point.csv) · [均值](aggregate.csv) · [留一轮](sensitivity.csv) · [单位收益](unit.csv)。Current、567、Link42 和 Exact43 同核交替，本批独立计算。
