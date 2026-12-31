# SIR-D6-36　固定决策短窗与计算成本

[研究报告](../../../atg_e10_mixed/sir_d6_36.md) · [候选与指纹](catalog.csv) · [父版短窗](../sir_d6_35/README.md)

## 已冻结版本与逐点结果

- [逐点计费比特、总码率、PSNR、起点、程序与流指纹](ctc.csv)。复用重训练 Current、567、Pool35。A4、Joint27、Slim30 使用[历史曲线](../sir_d6_35/historical.csv)。
- [整体和分组](bd_summary.csv) · [逐片](bd.csv) · [逐 QP 置换](qp.csv) · [置换汇总](qp_summary.csv) · [直接计费差异](raw_rate.csv)。QP 单点只替换参考曲线的相应 RD 元组，其余点沿用指定参考。
- [机制贡献](effects.csv) · [对应点](components.csv) · [整数验证](check_math.csv) · [算例](example.csv) · [版本拒绝测试](negative.csv) · [独立 Current 回退](restore.csv) · [独立转换比对](roundtrip.csv)。

## 非 CTC 证据

- [配对身份](pair_sources.csv) · [同 POC 分段](pair_points.csv) · [配置均值](pair_summary.csv) · [图像权重分解](contrast.csv) · [配对分解](contrast_points.csv) · [时间层与参考](layers.csv) · [语法费用](mix.csv)。
- [训练及开发边界](cohort_train_select.csv) · [方向诊断](all_summary.csv) · [固定与同步更新](sharing_summary.csv) · [拟合源](effect_train.csv) · [开发源](effect_select.csv) · [按片开发](effect_select_seq.csv)。
- [开发载荷](integer_select.csv) · [逐源](integer_select_seq.csv) · [跨任务与跨基线](transfer_summary.csv) · [原生开发解码](dev_native.csv) · [历史复核逐点](held.csv) · [逐片](held_summary_seq.csv) · [复核汇总](held_summary.csv)。

## 资源

- [主比较](time_main.csv) · [与父版直接比较](time_parent.csv) · [逐点](timing.csv) · [配置均值](time_summary.csv) · [剔轮敏感度](drop_cycle.csv) · [未纳入的不完整点](interference.csv)。
- [固定及动态存储、程序布局](layout.csv) · [同批 567 归一的单位资源收益](efficiency.csv)。解码时间为每配置三个 C 类代表点。没有正式全帧或编码端复杂度数据。

## 2026-12-31 分类名称更正

依据 CABACReader.cpp 第 1712、1715 行和第 3690、3702 行，将 mix.csv 中的 Merge_EP 更名为 TruncBin，将 MergeSign 更名为 BVD_EP。两项分别属于截断二进制码与块矢量差的旁路部分。包含 I、B 前缀的同类字段同步更正。已逐行核对，数字及码流不变。
