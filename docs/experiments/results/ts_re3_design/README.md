# TS-RE3：独立审计与10 CE＋3 B冻结包

固定输入HEAD：`83fd167c52f2ff2bce6eabee311e4d104cc95b97`。方案`TS-RE3-10CE-3B-v1`，目录`test_ts_re3_LB_CE_B`。新280 CE＋60 B＝340点；已有18个B缺点单独续收。当前60组CE完整、Current B 20/20通过，没有已验证双目标达标者。[完整分析与交接](../../TS_Predictor_RE3_Analysis_and_Plan_20261208.md)

## 入口

| 文件 | 用途 |
|---|---|
| [catalog.csv](catalog.csv) | 唯一冻结执行表：10 CE与3 B，运行名、宏、顺序、来源及未提交状态 |
| [sequence_matrix.csv](sequence_matrix.csv) | QP、实际帧数、已半帧标记、配置与通道 |
| [existing_b_pending.csv](existing_b_pending.csv) | 旧18个B缺点及原轮编号；不是新整组作业 |
| [script_handoff.txt](script_handoff.txt) | 已填七项脚本需求 |
| [ce_summary.csv](ce_summary.csv)、[ce_sequences.csv](ce_sequences.csv) | 60组完整实测CE的分量、序列和敏感性 |
| [ce_direct_summary.csv](ce_direct_summary.csv)、[ce_direct_sequences.csv](ce_direct_sequences.csv) | 30个直接配对；不由对Current均值相减 |
| [b_bce_summary.csv](b_bce_summary.csv)、[b_sequences.csv](b_sequences.csv) | 全实测/覆盖不足/原有授权补值分列；不完整主成绩留空 |
| [b_three_point_summary.csv](b_three_point_summary.csv) | 27/32/37真实点诊断，不与四点CE拼接验收 |
| [new_b_candidates_thresholds.csv](new_b_candidates_thresholds.csv) | 双目标要求及固定B假设情景，不是预测 |
| [inventory_status.csv](inventory_status.csv)、[remaining_9_candidates.csv](remaining_9_candidates.csv) | 60已测＋10待测＋9保留＋51后置＋2范围控制＝132 |
| [complexity_review.md](complexity_review.md)、[current_and_next10_complexity.csv](current_and_next10_complexity.csv) | 当前及新候选源码工作量，不采用日志时间 |
| [proposed_next10_complexity.csv](proposed_next10_complexity.csv)、[source_complexity_catalog.json](source_complexity_catalog.json) | 10组预算和全部28项结构记录 |
| [remaining_18_complexity.csv](remaining_18_complexity.csv) | 选组前18库存的复杂度快照，不代表选后仍有18个未排 |
| [historical_current_ce.csv](historical_current_ce.csv) | 53个旧新真实完整配对；描述相关，不拟合新收益 |
| [previous_point_stability.csv](previous_point_stability.csv) | 1164个旧真实记录的RD稳定性 |
| [existing_fill_verification.csv](existing_fill_verification.csv)、[existing_backtest_verification.csv](existing_backtest_verification.csv) | 复核已授权18点与原有十个遮点回查，没有新增填补 |
| [sources.json](sources.json)、[source_manifest.json](source_manifest.json)、[complexity_sources.json](complexity_sources.json) | 输入Git blob/SHA256和源码链接；不依赖scratch绝对路径 |
| [validation.json](validation.json)、[plan_validation.json](plan_validation.json) | 数值复算及计划完整性检查 |

## 复现

从仓库根运行，需要Python、NumPy、pandas、SciPy。

```bash
python3 -B docs/experiments/results/ts_re3_design/verify_plan.py
python3 -B docs/experiments/results/ts_re3_design/audit.py --out /tmp/ts_re3_audit
```

第一条核对冻结输入、13组运行身份、340新点、18旧点去重及132方法分配，不编码。第二条独立PCHIP复算60组CE、七组B/已有暂估、直接对照与旧点稳定性，输出到显式临时目录。未指定`--out`时写此包的派生表；原始结果CSV始终只读。Git源码若后续变化，冻结源hash检查失败是正常的，应回到冻结快照核验，不能抹掉检查。

输入直接来自已提交逐点CSV。源工作簿、完整回调日志和码流没有在本轮重新下载；来源身份沿用当前提交的收件审计。完整实测B仅R13-2/NoPred；其它五种四点B沿用原来授权的15个QP22和3个QP27补值，单独标暂估。不可将其转录为实测。
