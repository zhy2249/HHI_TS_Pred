# SIR-D6-20　Z4 条件信息与保留权值重估

[理论及边界](../../../atg_e10_mixed/sir_d6_20.md) · [拟合与打包身份](artifacts.csv) · [开发和复核对照](final_summary.csv)

- [分数可恢复比例](energy.csv) · [观察量和参数规模](plans.csv) · [使用自身历史](recover_avg.csv) · [费用按事件任务归属](recover_tasks.csv)。
- [删减排序生成的方案](sparse.csv) · [按共同口径计入补偿存储](trial_summary.csv) · [保留表重估](realloc_scores.csv) · [布局](realloc.csv) · [逐开发源](realloc_clips.csv)。sparse 中的字节数是用于排序的代理量，实际紧凑存储见 trial_summary 及 realloc。
- [分片](final_clips.csv) · [分点](final_points.csv) · [开发流计数](confirm_select.csv) · [历史复核流计数](confirm_check.csv)。

只使用 19 个 BVI 拟合源，另 4 个开发源及 6 个历史复核源。计数文件中 −3 是 Wave18，−2 是取消 Z4，−1 是清零历史的 56 项重建，10 和 18 分别是 266 表及 168 表候选。fee 是相对 Wave18 的整数算术载荷差，除以各自 Current 文件比特后乘 100。正数表示增加。没有正式 BD-rate、CTC、新视频编码或完整解码器计时。