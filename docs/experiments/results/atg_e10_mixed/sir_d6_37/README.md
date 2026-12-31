# SIR-D6-37　旁路前缀子树的选择

[数学推导、实现和局限](../../../atg_e10_mixed/sir_d6_37.md) · [身份](catalog.csv) · [Shift 参考](../sir_d6_36/README.md)

## 短窗与核验

- [各 QP 码量、总码率、PSNR、帧数与来源](ctc.csv) · [本轮原生转换和独立解码记录](native_ctc.csv) · [A4、Joint27、Slim30 历史对照](../sir_d6_35/historical.csv)。
- [类别汇总](bd_summary.csv) · [逐序列 BD-rate](bd.csv) · [单 QP 置换](qp.csv) · [置换汇总](qp_summary.csv) · [实际点对照](raw_rate.csv)。曲线只使用完整四点。新程序未导出名义总费用，相关列留空。
- [相对 Shift 的码量](total.csv) · [逐点实际载荷、计费和转义](billing.csv) · [有限范围测试](proof.csv) · [信令拒绝](bad.csv)。

## BVI-DVC 研究边界

- [36 对同片同 QP 身份](panel.csv) · [轨迹指纹](tapes.csv) · [跨任务线性历史](regular.csv) · [高容量参照通路](channels.csv) · [逐任务开发](roles_select.csv) · [逐任务拟合](roles_train.csv)。
- [初值](leaves.csv) · [父子关系与统计](parents.csv) · [决策](tree.csv) · [算例](example.csv) · [候选范围](cuts.csv) · [独立载荷汇总](cut_results.csv) · [逐点](cut_points.csv) · [开发集回放交叉核验](cross_check.csv)。
- [开发集](native_select.csv) · [冻结后 35 点](native_check.csv) · [复核逐点](held.csv) · [按源](held_source.csv) · [按配置](held_summary.csv)。复核是历史非 CTC 数据，不作为曲线主结论。

## 计时和资源

[逐轮记录](clock.csv) · [逐点](point_cpu.csv) · [配置均值](time_summary.csv) · [剔轮敏感度](sensitivity.csv) · [与 567 的单位资源收益对照](efficiency.csv) · [存储及程序段](layout.csv)。仅 6 个 C 类代表点，未测正式全帧或原始编码用时。
