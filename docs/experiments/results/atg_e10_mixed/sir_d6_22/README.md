# SIR-D6-22　解码等价实现和 RA 分段对比

[算法与分析](../../../atg_e10_mixed/sir_d6_22.md) · [程序身份](catalog.csv) · [错误输入](negative.csv) · [前一轮](../sir_d6_21/README.md)

## 原生短窗验证

- [重建核验](proof.csv) · [当前方案与 567 耗时](times.csv) · [六个点](point_times.csv) · [330 次轮换](paired.csv) · [删轮](drop.csv) · [单位资源收益](efficiency.csv)。时间按点取 CPU 中位数后等权，cycle 0 为预热。
- Split21、Reuse22、Fuse22 均识别 0xD699，同一条曲线只登记一次。复用 D6-21 [逐 QP 码率及分量](../sir_d6_21/ctc.csv)、[逐片曲线](../sir_d6_21/bd.csv)、[汇总](../sir_d6_21/bd_summary.csv)、[单点替换](../sir_d6_21/qp.csv)。Current 的 0xFFFF 为工具内编号，原始参考不含本实验扩展。
- [编码顺序与帧类型](ctc_structure.csv) · [逐点分段](ctc_segments.csv) · [分段汇总](ctc_contrib.csv) · [逐对分解](mix_segments.csv) · [混合效应](mix_scope.csv)。正值为节省，分段采用计费字节。RA32 为 RaceHorsesC，RA64 为另外三个 C 类片源，32、64 表示帧内周期。总帧数都为 33。

## BVI 机制对照

- [读取次数](life_summary.csv) · [各流](life.csv) · [等价核验](exact.csv) · [开发解码](causal_summary.csv) · [开发逐点](causal_points.csv)。类别 0 为普通非系数，1 为显著性，2 为幅值，3 为其它旁路，4 为专用符号。same11 表示从 0 到 10 跳过 5 的十个键同时命中。
- [行数与指纹](reference.csv) · [粗分](profile_summary.csv) · [逐点](profile_points.csv) · [细分](layer_summary.csv) · [细分逐点](layer_points.csv)。诊断程序用外部行作控制，不得作为候选的时间。
- [末级校准](outlet_summary.csv) · [分任务名义费用](tail_roles.csv) · [基础和及差分](axes_summary.csv) · [同源配对](pair_summary.csv) · [分片](pair_sources.csv) · [逐对](pair_points.csv) · [逐任务](pair_tasks.csv)。名义与整数费用分开，先片内后片间等权。配对差取 LB 的节省减 RA 的节省。
- [原始 BVI 图像类型](bvi_structure.csv) · [首帧与后续](period_summary.csv) · [分层](layer_gains.csv) · [前两帧](head_summary.csv) · [逐流](head_pairs.csv)。拟合和开发分开。历史验证来源仅核对结构。未重训或重编码视频，未开展正式全帧。