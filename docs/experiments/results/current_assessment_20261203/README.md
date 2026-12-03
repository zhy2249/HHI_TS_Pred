# 当前版本收益与复杂度复核 · 数据批次2026-12-03

[主报告](../../TS_Predictor_Current_Gains_Complexity_20261203.md)。固定输入提交`e893fb9a1f2e8d8900c991cf014ce5bb9aa202f1`。此目录是分析附表，不替代正式结果台账。

| 文件 | 内容 |
|---|---|
| `method_results.csv`、`sequence_results.csv` | 新旧方法的完整/部分曲线、YUV与6:1:1、留一与去最好两条诊断；`summary_scope`和`status`区分完整CE与已齐曲线子集 |
| `pair_summary.csv`、`pair_sequences.csv` | 直接重新积分的方法比较，不用对Current的两个百分数相减；缺类别覆盖时正式C/E/CE为空 |
| `same_node_selected_pairs.csv` | 关键方法同序列/QP/匿名节点匹配，编码、解码分别记录总比、中位数、范围及具体点 |
| `same_node_all_pairs.csv`、`same_node_pair_points.csv` | 新轮全部有向方法对及匹配逐点证据；不同对照可能使用不同子集 |
| `historical_anchor_descriptive_only.csv` | 对归档Current的描述性计时，不能当隔离后的算法开销 |
| `missing_q22_scenarios.csv` | R8-9/R14-5未知QP22的显式假设；保留实测点并重新积分完整曲线，仅预测情景 |
| `missing_q22_backtests.csv`、`missing_q22_backtest_summary.csv` | 完整方法相同缺点掩码的预测误差；禁止借自己的真实缺点；不是独立样本置信区间 |
| `sources.json`、`source_checks.py` | 输入Git blob身份与源码证据清单，复算前拒绝不同数据快照 |
| `validation.json`、`timing_validation.json`、`missing_q22_metadata.json` | 数值误差、匹配规则和情景边界 |

## 复算

依赖Python、NumPy、pandas、SciPy。从仓库根目录执行：

```bash
python3 -B docs/experiments/results/current_assessment_20261203/audit.py
python3 -B docs/experiments/results/current_assessment_20261203/timing.py
python3 -B docs/experiments/results/current_assessment_20261203/missing_q22_scenarios.py
```

三个脚本只重建本目录分析输出，不修改原始RD、正式缺失值、编码器或实验任务。源数据更新后应另建分析快照，不能悄悄覆盖本次结论。

R8-9的−0.105%～−0.098%是四种缺点假设的范围，不是实测、置信区间或承诺。当前正式完整CE仍为空。同节点计时没有控制运行时负载、频率和顺序，无法单独验收相对Current≤100.8%。

源码分析指向R13/R8的固定q映射缓存、R14已确定零幅值跳过等精确优化方向；本次没有实施这些优化或生成新的速度结果。

