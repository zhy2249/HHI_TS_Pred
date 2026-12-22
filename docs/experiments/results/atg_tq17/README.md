# TQ17　离线历史数据、分项和边界

[研究与交接](../../atg_tq17/README.md) · [范围](catalog.csv) · [逐窗口摘要](report.csv) · [分组均值](public_mean.csv) · [按片名](titles.csv) · [稳定性](statistics.csv)

正值为等效节省，各组按原完整码量逐点归一再等权。沿用原始重训练 Current 的观察，未新增实际码流、分量 PSNR、Y/U/V 或 6∶1∶1 BD-rate。表中没有 AI 实验点。

- [L 的旧输入](inputs.csv)、[Q 的旧输入](inputs_q.csv)和[原软件指纹](origin.csv)。L 编号 6 至 31，Q 编号 0 至 5。L 的 12 学习、5 筛选和 9 留出对应 `learn`、`select`、`eval`。LB8 和 RA1 是留出子组。全 26 窗含历史用过的片名。L 原始码量和 Q 的六个三帧分母不互换。
- [原 MTS 位置](census_mean.csv)中 `cap` 为原索引名义位数占该范围码量的百分比，包括无法全部省去的第三位。`I`、`B` 是窗口内帧型，`intra`、`inter` 是预测类别。`P0` 及 `poc0` 只用首帧自己的参考位数。
- [主对照](points_mean.csv)、[独立增量](ablation_mean.csv)、[收费拆分](decompose_mean.csv)、[同一方向表差界](bounds_mean.csv)。A 为旧基旧编号，B0 只隐式，Cg 只在密度门内换基，D0 联合。BA 为 B0 相对 A，DC 为 D0 相对 Cg，DB 为 D0 相对 B0，CA 为 Cg 相对 A，interaction 为 DC 减 BA。后缀 e、f、r 依次复核旧局部误差、最终误差、替代费用。`last` 仅适用于有原分数位记录的 17 个开发位置，缺记录的内部零偏移不作独立结果。
- [原价格与可恢复边界](qbound.csv)按固定原变换的 Q 入口核对。`noFallbackUpper` 允许每个候选取最有利的可达标签，`possible` 进一步允许免费放弃损失。`noFallbackLower` 留空表示不能保证每个入口可行。不得将空值填零。
- [学习表](placements.csv)、[事后枚举](limit.csv)、[换价重选](sensitivity_mean.csv)、[一次前驱替换](splice_mean.csv)、[限量策略](gate_mean.csv)、[单点实例](witness.csv)。面积指标是候选规模，不能替代整机时间。
- [参考时间预算](resources.csv)、[数值核时间](kernel.csv)和[数值核验](checks.csv)。核时间为预先整理的幅值与位置数组上的统计运算。旧 CPU 对照仅匹配 21 个 LB 码流。完整原始数据和大表仅随本地复算材料提供。
