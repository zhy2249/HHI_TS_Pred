# SIR-D5　BVI-DVC 从零训练与离线费用复核

[报告、方法和交接](../../../atg_e10_mixed/sir_d5.md) · [旧 567 来源](../nj3/q2/points.csv) · [较早的研究](../sir_d4/README.md)

## 联合表示的离线分析

[数学推导](../../../atg_e10_mixed/sir_d5_paths.md) · [现有读出选择的费用上界](path_budget.csv) · [相邻任务对](path_limits.csv) · [同向与反向协方差](path_lags.csv) · [统一线性系数上界](path_linear.csv)

预算只依据历史主窗口汇总表。其余三表来自 BVI 102 条拟合轨迹的统计量。间距为显式位置的间隔，间距 32 无合格样本。上限只针对文中指定的概率比与观测样本，未生成或验证新码流。

## SIR-D5-R1 的解码计时补充

[实测说明](../../../atg_e10_mixed/sir_d5_speed.md) · [六点](speed_short.csv) · [均值](speed_summary.csv) · [码流和程序身份](speed_cases.csv) · [逐版本结果](speed_all_points.csv) · [计时明细](speed_cpu.csv)

本节单列复用 64 点中的 6 个旧点。按 case 和版本名称关联，round=0 为预热，其余四轮取 CPU 秒中位数。以 Current 为 100%。编码占比为对照量级估算，未测原生编码。逐点码量取固定决策重放流，不含 SEI，Y/U/V 取哈希一致的原参考。以下保留此前离线费用研究的原始结论。

## 结果

- [冻结版本汇总](bv_show.csv) · [五种读出](bv_summary.csv) · [范围与点编号](bv_scope.csv) · [分片](bv_sequence.csv) · [各 QP](bv_qp.csv) · [逐点](bv_primary.csv)。正数表示节省。base、total、inc 为以原始 Current 流比特为分母的名义费用节省、候选总节省及其差值。relative 用原始比特扣去 567 名义节省后的估计值归一。所有列都不是新测的 BD-rate 或原生编码结果。
- [接收任务归因](bv_units.csv)按主范围分别列出 37 项及旁路。首帧与后续、常规与旁路、各接收任务各自构成完整分解。不同维度的分解不重复相加。core 是 LB 七片各四点和 RA 四片 C 各四点，old_audit 为此前较少探索的窗口，all 按片名等权，main、extra 为原窗标签。
- [历史码量](bv_measure.csv)按 case 与旧 NJ3-Q2 的 Current 和 V-F 两条记录关联，沿用原 PSNR 和重建核验。diff 为 567 旧码量节省减去名义节省。[历史轨迹复核](bv_guard.csv)含地址、因果扰动及第一帧旧费用。
- [BVI 清单](bvi.csv) · [训练轮次](bv_epochs.csv) · [完整开发集选择](bv_selection.csv) · [开发集逐点](bv_development.csv)。开发集选择的 LB/RA 各自按片源等权，再对配置等权。开发组未用作新参数拟合，历史 R1 见过该组。CTC 只进入冻结后的数值验证，早期探索不进入最终训练。
- [读出干预](bv_effects.csv)中 small、h、addr、full 为基础、增加历史、增加地址、完整读出。memory_effect 和 address_effect 为另一项已开启时的边际值。interaction 为差中差。[诊断实现和主评估的计费漂移](bv_drift.csv)为 bit 及百分点。
