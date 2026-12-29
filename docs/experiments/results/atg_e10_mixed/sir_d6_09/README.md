# SIR-D6-09　Flow4 和 Flow8

[理论、推导及复算](../../../atg_e10_mixed/sir_d6_09.md) · [程序版本](catalog.csv) · [输入矩阵](panel.csv) · [重建校验](match.csv) · [身份负例](negative.csv)

## 短窗和同批资源比较

- [逐点比特、速率和参考 PSNR](ctc.csv) · [逐片](bd.csv) · [配置均值](bd_summary.csv) · [逐片替换](qp.csv) · [替换平均](qp_summary.csv) · [单点相对变化](raw_rate.csv) · [对不同基线的码量差](point_differences.csv) · [留一复算](stability.csv)。计费去除 SEI，保留身份。LB7 包含 LBC 和 LBE。RAC 限同名 C 类，32 和 33 帧分别比较。BD-rate 为负值有利。单点替换固定另三点，不能相加。
- [解码汇总](time_summary.csv) · [逐点](time_points.csv) · [原始轮次](times.csv) · [波动](sensitivity.csv) · [存储](memory.csv) · [实现分区](sections.csv) · [567 归一效率](value567.csv) · [访问](traffic.csv) · [旁路转入](ep.csv)。cycle 0 仅预热，使用进程 CPU 秒。归一效率分别按额外时间与完整固定存储计算，计时为各配置三个代表点。
- [分离的预测内核时间](kernel_all.csv) · [分配置](kernel_scope.csv) · [逐流中位数](kernel_points.csv) · [六轮次序](kernel9.csv)。8 条 BVI 开发流，direct 和 generic 为同一算法的展开及解释执行。所得时间不等于整机编解码时间。
- [费用层次](fee_total.csv) · [逐点](fee_points8.csv) · [逐片](fee_clips.csv) · [按 QP](fee_qp.csv) · [语法归因](task_gain.csv) · [历史同窗 D4 与 A4 名义对照](capacity8.csv)。whole 为相对 Current，其他文件增量相对 Proj4。CTC 原始计费比特不含 SEI。分支记录费用发生位置，没有拆开状态依赖。

## BVI-DVC 拟合与复核

- [历史复核流汇总](bvi_charges.csv) · [逐流码量](bvi_bits.csv) · [机制干预](effects.csv) · [干预逐点](isolated.csv)。固定分组为 19 个拟合、4 个开发、6 个历史复核片源。此前观察过旧 BVI 和 CTC 窗口。复核的 35 流按含 SEI 的原文件比特归一，正值有利。vs_independent 是两处使用与独立训练仅写入版在压紧前的比较，compressed 是偏置量化的影响，vs_ordinary 比较使用未来度量和普通等权的偏置量化。
- [路径灵敏度](depth.csv) · [初次聚类](books_score.csv) · [共用初值的估计](matched.csv) · [共用初值的费用](matched_score.csv)。horizon 取 −1 为等权，1 为下一完整路径，3 为全部未来。gain 表示引入拟合真值梯度的比例。体积为参数文件的写入部分。
- [更新训练](initial9.csv) · [两处共用训练](initial_dual.csv) · [六组实际行增量](final_score.csv) · [八组实际行增量](project_score.csv) · [写入表成本](compression.csv) · [写入压紧对照](joint9_score.csv) · [正式布局](packed_score.csv) · [整数上界](bounds.csv)。initial 为裸模型相对 567 的名义节省，score 为已接回完整状态后相对 Proj4 的开发名义节省。两版均使用 D16_6_6，Flow4 和 Flow8 对应 F40P4、F80P4。
