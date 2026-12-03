# TS-RE1 冻结设计与全量库存

这是基于20261203数据的分析与未来计划，不是新编码结果。数据/源码快照 `b29a351f86569426299fc79048560d5cbddbeaa1`，方案 `TS-RE1-20CE-2B-v1`。

主报告：[TS_Predictor_RE1_Inventory_and_Plan_20261203.md](../../TS_Predictor_RE1_Inventory_and_Plan_20261203.md)。

| 文件 | 内容 |
|---|---|
| catalog.csv | 唯一默认执行表：20个CE＋2个B，宏、runtime、顺序、560＋40点 |
| selected_ce.csv / selected_b.csv | 执行表分视图；全部planned_not_submitted |
| experiment_inventory.csv | 132公开方法的新旧测量状态、严格CE、历史决策、复杂度与本轮选择 |
| family_summary.csv / summary.json | 分轮及总数；不把补点、部分或离线审计当真实完整CE |
| complexity_catalog.csv / complexity_catalog.json | Current＋132方法的源码结构审查；52后置不代表实测超时 |
| remaining_28_candidates.csv / deferred_52_methods.csv | 其余候选与后置方法，逐项理由 |
| historical_decision_evidence.csv | 11/17/20层级的精确历史引文、固定commit链接；三者不能相加 |
| historical_native_worse_than_anchor.csv | 23个旧真实完整CE正BD方法；22未修复版复测 |
| never_formal_rd.csv / non_formal_studies.csv | 12个从未正式RD方法及不纳入132的离线/草案/缓存说明 |
| old_new_complete_ce.csv / old_new_stats.json | 25组真实完整跨版本配对及去R3家族敏感性；不是随机重复或翻转概率 |
| sources.json | 固定输入版本、Git blob与原始来源URL |
| script_handoff.txt | 可直接转发的本轮脚本需求 |
| audit.py / validation.json | 只读复核及实跑输出；无新编码、无缺点替代 |

CE/B各分量四点PCHIP后6:1:1，类别按序列等权；所有单位为百分数。未知收益留空。脚本窗口按完整catalog执行，不把候补专家加入默认任务，不重复旧4个CE缺点、B方法40点或B_Current20点的已接收作业。

复核：`python3 -B docs/experiments/results/ts_re1_design/audit.py`。输入数值表和注册源码应与sources.json中的冻结blob一致；后续源码/结果改变时建立新快照，不改写此计划的历史状态。
