# TQ9 数值记录目录

[研究报告](../../atg_tq9/README.md) · [目录](catalog.csv) · [来源](sources.csv) · [历史长窗误差投影身份](slope_inputs.csv)

只复算原始重训练 Current 记录。索引 i 为 [points.csv](points.csv) 从 0 开始的数据行号。0 至 5 是三帧 Q，6 至 17 为 L 拟合，18 至 22 为筛选，23 至 31 为留出。历史使用和后续重新分析的边界见报告第 2 节。本轮没有新码流、PSNR、BD-rate 或时间测量。以下等效节省均按正值为省，单位为占全窗参考比特的百分数。未授权任何补点。

| 表 | 内容 |
|---|---|
| [points](points.csv) · [summary](summary.csv) | 逐序列、起点、QP、帧数和整窗比特。gain 为 B 重选，paid 为假设标识费后，locked 保留旧幅值，oldfixed 保留原代理赢家，research 为其重选增量。actual_rescore_gap 为旧字到旧格点代理最优值的差，不是实测收益 |
| [effects](effects.csv) · [graphs](graphs.csv) · [stress](stress.csv) | 图、消融与价格压力。style 为 1 时使用对应门限，0 为扩展标签，3 锁幅值，4 锁非零位置，6 只允许零和一级互换 |
| [free](free.csv) · [matched](matched.csv) · [signed](signed.csv) | 末位置政策 0 固定、1 允许缩短、2 可清零。Q 输入核对、固定原字及原符号的独立检查 |
| [wide](wide.csv) · [robust](robust.csv) · [model](model.csv) · [ceiling](ceiling.csv) · [gscore](gscore.csv) | L 宽覆盖原字、支撑重选、投影误差、跨片名分组与连续位移估计。wide 中 G 的支撑重选只在 all 行报告 |
| [risk](risk.csv) · [rivals](rivals.csv) · [dual](dual.csv) · [p8](p8.csv) | 旧单点删除、候选池、访问预算和 P8。价格单位为等效 bit，来源为历史宿主分数位与局部失真 |
| [ops](ops.csv) · [scale](scale.csv) | 位置计数与假设成本折算。历史计时和访问计数来自 [DQ8](../atg_dq8_closed/README.md) |

来源另见 [TQ8](../atg_tq8/README.md)、[TQ7](../atg_tq7/README.md) 与[原 DQ 入口](../atg_dq_retention/README.md)。完整复算表及脚本在本地研究材料包。未收集新原始样本。
