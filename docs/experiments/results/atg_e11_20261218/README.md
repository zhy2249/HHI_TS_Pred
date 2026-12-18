# E11　实验复核索引

[研究报告](../../atg_e11/README.md) · [程序清单](verification/programs.csv) · [实验包摘要](verification/archives.json) · [样本清单](lab/cases.csv) · [参考身份](lab/identity.json) · [资料目录摘要](catalog.json)

所有百分数按每个片名和每对方法分别积分。QP 表在完整参考曲线中一次替换一个点。原始点表同时列出实际码率、分量 PSNR、摘要和相对 Current 的码率差。计算采用 `scripts/ts_results_ledger.py` 的 `sequence_result`。未补点。筛选表中相同语义的别名可对应不同软件实现，不应再将改名后的行作为独立样本。

| 范围 | 原始指标 | 四点 BD-rate | 汇总 | QP 分析 |
| --- | ---: | ---: | ---: | ---: |
| 主窗 | [逐点](main/points.csv) | [逐片](main/curves.csv) | [平均](main/means.csv) | [单点替换](main/qp.csv) |
| 独立时间位置 | [逐点](main/cross_points.csv) | [逐片](main/cross_curves.csv) | [平均](main/cross_means.csv) | [单点替换](main/cross_qp.csv) |
| B 类三帧和八帧 | [逐点](main/B_points.csv) | [逐片](main/B_curves.csv) | [平均](main/B_means.csv) | [单点替换](main/B_qp.csv) |
| 筛选与机制 | [逐点](lab/points.csv) | [逐片](lab/curves.csv) | [平均](lab/means.csv) | [单点替换](lab/qp.csv) |
| 局部量化与滤波前估计 | [逐点](decisions/points.csv) | [逐片](decisions/curves.csv) | [平均](decisions/means.csv) | [单点替换](decisions/qp.csv) |
| 全路径量化更改与旧模型重放 | [逐点](decisions/reuse_points.csv) | [逐片](decisions/reuse_curves.csv) | [平均](decisions/reuse_means.csv) | [单点替换](decisions/reuse_qp.csv) |
| 解析公式 | [逐点](extra/Phys_points.csv) | [逐片](extra/Phys_curves.csv) | [平均](extra/Phys_means.csv) | [单点替换](extra/Phys_qp.csv) |
| 计算预算 | [逐点](extra/Budget_points.csv) | [逐片](extra/Budget_curves.csv) | [平均](extra/Budget_means.csv) | [单点替换](extra/Budget_qp.csv) |

- `CE32` 为四条 C 类与三条 E 类各 32 帧。`CE3` 为两个开发位置。`alt3`、`alt32` 为其他已见过的历史位置。`new3` 是本轮未用于拟合和筛选的两段历史样本。`B3`、`B8` 各自单列。B 类不进七片平均。
- 固定路径资料包括[程序与模型对应](main/registry.csv)、[逐流解码](verification/decoded.csv)、[复编码抽查](verification/encodes.csv)、[跨位置](verification/cross_decoded.csv)、[B 类](verification/B_decoded.csv)、[首帧和后续差值](main/segments.csv)、[各语法族区间对数差](lab/families.csv)。最后一项包含继承区间的影响，不能解释为独立增量。
- 闭环资料包括[局部候选](decisions/closed.csv)、[共同区间交互](decisions/interaction.csv)、[量化重定价](decisions/active.csv)、[改变选择后的真实逐帧值](decisions/frame.csv)、[旧模型传递核验](decisions/reuse_decoded.csv)与[共同区间交互](decisions/active_interaction.csv)。Q3 和 H2 是独立编码输出。旧编码方法加 Q3 是在新闭环路径上的重写。`enc_log_sec` 仅为日志保留值，涉及检查点恢复的运行不宜用于公平计时。
- 量化与表示另附[匹配覆盖](decisions/coverage.csv)、[价格下包络](decisions/envelope.csv)、[有限枚举](decisions/finite.json)、[局部失真](decisions/local.csv)、[预测投影](decisions/projection.csv)和[先后观测](decisions/resolution_means.csv)。理论量不能直接当成 BD-rate。
- [逐树折叠](lab/Front_budgets.csv)、[联合定价](lab/Joint_budgets.csv)、[每轮损失](lab/objective.csv)、[空间几何拟合](extra/exposure.csv)、[频域与占用趋势](extra/slopes.csv)、[受控分层](extra/controlled.csv)以及[模型分裂统计](extra/indications.csv)用于复核选择依据。

## 计时与资源

[交付版本相对锚点的源码变化](verification/changes.csv) · [CommonLib 编译选项](verification/flags.csv)

- [短窗增量判断](time/marginal.csv) · [旧方案配对](time/historical.csv) · [计时前核验](time/identity/before.csv) · [被替代的原记录](time/identity/superseded.csv) · [重复性](time/identity/sensitivity.csv) · [额外动态大小](resources/abi.csv) · [参数与运算](resources/costs.csv) · [程序段大小](resources/sizes.csv) · [合成样本编码计时](time/encoder.csv)
- [WPP 与 Tile](verification/parallel.csv) · [关宏及拒绝错误标识](verification/fallback.json) · [各包回退](verification/runtime_off.csv) · [两帧样本清单](verification/portable.csv) · [选择变化后的配对计时](time/selection/pairs.csv)

| 同一轮内对照 | 每次原始 CPU | 逐点双向 | 按类、片和 QP | 汇总 |
| --- | ---: | ---: | ---: | ---: |
| 主要基准和高容量 | [记录](time/main/clock.csv) | [点表](time/main/per_point.csv) | [分组](time/main/groups.csv) | [秒数和总比](time/main/totals.csv) |
| 同流等价与压力 | [记录](time/pilot/clock.csv) | [点表](time/pilot/per_point.csv) | [分组](time/pilot/groups.csv) | [秒数和总比](time/pilot/totals.csv) |
| 优化及联合定价 | [记录](time/next/clock.csv) | [点表](time/next/per_point.csv) | [分组](time/next/groups.csv) | [秒数和总比](time/next/totals.csv) |
| 解析概率压力点 | [记录](time/scale/clock.csv) | [点表](time/scale/per_point.csv) | [分组](time/scale/groups.csv) | [秒数和总比](time/scale/totals.csv) |
| 历史效率与新增开销 | [记录](time/increment/clock.csv) | [点表](time/increment/per_point.csv) | [分组](time/increment/groups.csv) | [秒数和总比](time/increment/totals.csv) |
