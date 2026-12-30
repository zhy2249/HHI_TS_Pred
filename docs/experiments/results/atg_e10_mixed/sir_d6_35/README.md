# SIR-D6-35　系数路径与校准写回

[理论和完整说明](../../../atg_e10_mixed/sir_d6_35.md) · [版本标识](catalog.csv) · [布局和摘要](versions.csv) · [技术起点](../sir_d6_34/README.md)

## 固定决策 CTC 短窗

- [源点及计费总量](ctc.csv) · [历史对照](historical.csv) · [逐片四点](bd.csv) · [平均](bd_summary.csv) · [单个 QP 替换](qp.csv) · [分 QP 平均](qp_summary.csv)。新增 Pool35、End35、Line35，参考 Current、567、Radius34。A4、Joint27、Slim30 复用同条件记录。CTC 仅用于冻结后验证。负值为节码。
- [原始码量差](raw_rate.csv) · [直接逐点比较](matched.csv) · [同 QP 均值](matched_qp.csv) · [逐次剔除一片](omit.csv)。单点替换积分与实际同点码率差分列，均不相加。
- [逐语法费用分解](component.csv) · [逐点](component_points.csv)。Pool、End、Line、total 分别指 Radius34 到 Pool35、Pool35 到 End35、End35 到 Line35、Radius34 到 Line35 的名义费用节省。每条流都按同一 Current 计费比特归一，正值为改善。
- [初批原始计时](timing.csv) · [反序复测](reversed.csv) · [分点](dual_points.csv) · [合并和配对](dual.csv) · [单位收益](efficiency.csv)。两批各一次预热和六轮正式计时。AB 逐点合并十二次有效计时重取各程序中位数。保留两批反向趋势，不声称稳定提速。

## 设计与独立复核

- [片源分区](split.csv) · [读出槽分配](allocation.csv) · [任务与上下文](incidence.csv) · [开发调用](use.csv) · [冻结权值干预](policy.csv) · [训练设置](options.csv) · [18 个结构](roll.csv) · [校准合并](gradient.csv)。增量用 Current 整流文件归一，正值为改善。
- [投影](projection.csv) · [首轮公式](formula.csv) · [首轮验证](chain_total.csv) · [后续公式](fit.csv) · [整数重放](more_total.csv)。最终 Line35 对应 Together_line2，第一级后使用两组 24 维参数及 18 个行号项。
- [实际样例](example.csv) · [投影输入](basis.csv) · [整数边界](limits.csv) · [资源](resources.csv) · [事件次数](path_counts.csv) · [逻辑运算](operations.csv)。次数以常规位为分母。软件计时与硬件关键路径分开分析。
- [开发预检](deployed.csv) · [逐点](fee_select.csv) · [按片](seq_select.csv) · [配置](net_select.csv) · [历史复核](native_check.csv) · [逐点](fee_check.csv) · [按片](seq_check.csv) · [配置](net_check.csv) · [信令反例](final_negative.csv) · [复训](repeat.csv)。
- [开发计时](pilot_roll.csv) · [紧凑布局](flat_roll.csv) · [删轮](sensitivity.csv)。Line35 在首批开发计时使用原始实现。最终冻结应用采用 Front 紧凑实现。未执行完整视频重编码、正式全帧或服务器队列。
