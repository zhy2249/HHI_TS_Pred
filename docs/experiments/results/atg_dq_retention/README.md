# DQ 保留诊断数据

[报告和方法](../../atg_dq_retention/README.md)。main 为四个开发点，other 为两个追加点。每点三帧。以节省为正，所有带 pct 的主要收益均按对应 Current 三帧总 bit 归一。没有新 RD 码流，未计算分量、加权或正式全帧 BD-rate。

| 数据 | 字段与范围 |
|---|---|
| [输入](inputs.csv) · [记录核对](origin.csv) | 参考树、配置、原始输入字节段、码流与重建摘要。visits 为匹配访问，matched 为去重区域。changedSource 为前向系数与外部源估计存在差异的访问数 |
| [分层](attribution.csv) · [等权均值](means.csv) | G1 到 G5 分别是 B 到 F 相对 A 的合计。last、early、forced、threshold 为相邻层增量。raw 为按滤波前观察选字和计价，rawReal 为同一选字回到真实搜索失真后计价。low、high 为按不同入口复算的早期增量范围 |
| [分组](groups.csv) · [覆盖](volume.csv) | 按帧、变换、非零数、BIF 分组。相交分组不相加。volume 的 contribution 按组内合并等效 bit，Weighted 字段按合并参考 bit |
| [预算](budget.csv) · [共同限额](practical.csv) | budget 先补齐末列，再给中途 k 条。meanFrac 是各点回收比例等权。practical 让末列和中途合计 8 条，paidEight 和 gated 含终态重排。gated 只在原字至少 8 个非零时追加 |
| [获胜路径](structure.csv) · [汇总](topology.csv) · [收紧对照](control.csv) | structure 的支撑、坐标差与终态以原字为参照。control 的 moveLower、moveUpper 比较 D 与 C 的最佳字，单位为等效 bit。除以 early 得到比例。kind 0/1/2/3 为零、非零、起始、跳组。hit 允许分数，按不同入口的权重累计 |
| [相位移动](bridge.csv) · [支撑转移](shift.csv) | 固定入口的候选级模拟。full 是与 D 层原格点最优值直接比较。two 是在 F 之后增加有限双次替换的独立价格，同一窗口各行重复，不相加。netPct 只对 full 归一 |
| [符号成本](polarity.csv) · [终态映射](terminal_mapping.csv) | 以每个 TU 一个共享极性比较。动作 0 关闭、1 同号、2 反号。按终态 0 至 3 读取 r 后四位。paidSign 为收费选极性，paid 为再带关闭标志。与 shift 使用的重复访问去重字段略异 |

补充的候选级数据和诊断构建代码在独立分析资料包中。该表不包含原始视频、码流或大日志。
