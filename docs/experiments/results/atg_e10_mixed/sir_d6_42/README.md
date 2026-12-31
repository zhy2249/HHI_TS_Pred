# SIR-D6-42　Link42 节点与路径的共享误差估计

[方法与结论](../../../atg_e10_mixed/sir_d6_42.md)

[身份与来源](catalog.csv) · [原始计费码量、帧数、PSNR、程序指纹](ctc.csv) · [历史版本对照点](../sir_d6_35/historical.csv) · [Link42 转换和验证记录](native_ctc.csv)。固定决策及相同重建，无新视频重编码或正式全帧测试。

- [直接四点均值](bd_summary.csv) · [逐片](bd.csv) · [单 QP 置换](qp_summary.csv) · [逐片置换](qp.csv) · [实际各点](points.csv) · [相同 QP 码量均值](same_qp.csv) · [其他历史记录](raw_rate.csv)。
- [逐点载荷和转义变化](billing.csv) · [合计](total.csv) · [同名 C 片](matched.csv) · [逐片对数改善](log_gain.csv) · [均值差异分解](decomposition.csv)。
- [计时顺序与原始读数](clock.csv) · [逐点](point_cpu.csv) · [均值](time_summary.csv) · [轮次波动](sensitivity.csv) · [相对 567 的单位收益](efficiency.csv) · [实际布局](layout.csv) · [计入口径](footprint.csv) · [程序常量](program.csv)。
- [开发](stats_select.csv) · [开发点](held_select.csv) · [载荷逐字节核验](proof.csv) · [冻结后历史复核](stats_check.csv) · [复核点](held_check.csv) · [错误标识](bad.csv)。
- [时空状态消融](summary.csv) · [路径筛查](comparison.csv) · [筛查点](policy_points.csv) · [权值选择](choices.csv) · [路径访问](counts.csv) · [语法分解](role.csv) · [定点对比](sparse_summary.csv) · [定点逐点](sparse_points.csv)。
- [整数边界](bounds.csv) · [回跳反例](reversals.csv) · [映射穷举](monotone.csv) · [备选公式](impact_summary.csv)。单次舍入的替代公式只是 BVI 离线对照，不属于冻结码流。
