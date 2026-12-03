# 修复版 LB 结果明细 · 2026-12-03 10:20

Bugfix20 已收齐 560/560 个 CE 点。Next10 已收到 276/280 个 CE 点，两个 B 方法为 0/40，另行生成的 Current B 为 0/20。所有正式 CE 参考都逐点匹配同一份独立修复版 Current。收件位置分别为 `experiments/test_bugfix20_LB_CE/reports`、`experiments/test_bugfix10CE_2B_20261202`。[分析报告](../../TS_Predictor_Bugfix20_Next10_Results_20261203.md) · [正式结果台账](../../TS_Predictor_Results_Ledger.md) · [上一批 454 点](../bugfix20_lb_ce_20261202_1838/README.md)

| 查询 | 内容 |
|---|---|
| [原 20 组逐点 RD](bugfix20/rd_points.csv) · [四点与逐 QP BD](bugfix20/bdrate.csv) · [来源指纹](bugfix20/sources.json) | 20×7×4 个计划点，1,000 行序列或类别 BD 全部可计算。21 份工作簿的指纹、各分表 Test/Reference 单元格、服务器上报的源 CSV 指纹 |
| [新 10 组及两组 B 逐点 RD](next10/rd_points.csv) · [四点与逐 QP BD](next10/bdrate.csv) · [来源和任务证据](next10/sources.json) | 320 个方法计划点，含参考点和覆盖状态。560 行序列或类别 BD 中 482 行有效，78 行留空。另测的 B_Current 在参考列及来源清单中单独标识 |
| [两轮汇总](overview.csv) | 每轮、方法和测试范围一行。含测试点与曲线数、改善条数、各分量和 6:1:1、QP22/27/32/37、CE 留一和重采样范围、双目标所需 B、完整组的总编码/解码时间比 |
| [20 对方法的直接比较](paired_methods.csv) | 以 `reference` 方法为参考重新积分。含共同实测点、相同 RD 元组数、改善/完整曲线数、C/E/CE 和分量、具体序列、同节点匹配的编码时间比。部分组只输出满足覆盖条件的序列或类别 |
| [原 20 组直接对 Current](bugfix20/direct_comparisons.csv) · [领先方法的逐序列图](ce_leaders_by_sequence.png) | 前者同时保留首批延续的三对方法比较，图中各格为序列四点的 6:1:1 BD-rate，单位 % |

`rd_points.csv` 里用 `experiment, sequence, qp` 查询总码率、Y/U/V PSNR、时间、源表位置。新轮还保留 `run_id`、目标与参考状态、计划帧数、服务器报告的 MD5 核验帧次与日志指纹。`node_group` 是新轮内同一节点的匿名标识，可配对相同序列和 QP。在 `bdrate.csv` 里用 `experiment, scope, qp_or_curve` 选择四点或 QP22/27/32/37。逐 QP 指标仅替换该点，其余三个 QP 均用 Current。类别摘要要求该类别所有应测序列有效。

## 本批核验

- **原 20 组**逐行核验 20 个方法的 Test/Reference、总表和全部 28 个独立参考 RD 元组。上批 454 点的测试及参考 RD、编解码时间全部复现。本轮新增 106 点，未使用补点。该批上报的模式定位来自目录及计划，正式远端程序、逐帧解码日志和节点仍缺独立核验。[原轮来源](bugfix20/sources.json)
- **新 10 组**按冻结 catalog 检查 12 个测试目录及 B_Current 的方法、宏、运行名、源码与构建指纹、测试条件和回执。两份 B 方法计划与参考使用相同 B 条件。340 份回执全部为 accepted 且作业 ID 唯一。其中 276 个 CE 点有成功回调，与逐点表和方法表相符。它们报告编码帧数合计 72,900，每点 10 次解码，累计 729,000 次帧 MD5 核验。复查使用所交付的回调记录，原始日志、二进制和 YUV 文件未在本地重验。[新轮来源](next10/sources.json) · [冻结 catalog](../bugfix_next10ce_2b_20261202/catalog.csv)
- **参考与缺失**。独立 CE 原始 CSV 指纹为 `416731989ceb81ff8c84307ea0f38d2e1967c5f7d6d16f2292b40a19e39bb408`，规范化 28 个 RD 元组指纹为 `9bc040c36f515e5cd49761b53cb6dce2c3b001241a6d70874e7343bdfa4acbe6`。新轮的总表实际含总览、逐点结果和 BD-rate 三页，总览截至 K 列。单元格定位按实际分表建立，时间比由逐点秒数复算，运行身份和指纹取自 `plans-and-sources.json`。B 回传中参考和测试均无 pass 点，所有 B 数值留空。
- **统计单位**。在共同 PSNR 区间逐分量进行四点 PCHIP 积分，再按 6:1:1 加权。完整 CE 按七条序列等权。完整方法重采样在 C 内取四条、E 内取三条，有放回枚举 6,912 种有序组合，取 2.5% 与 97.5% 分位数。该区间描述这七条序列对结果的影响。计时为记录秒数之和的比值，同节点子集另标分母，站点负载未受控。
- **复核结果**。两轮共 1,560 个序列或分组表行，1,482 行可计算，其余 78 行的覆盖和空值均通过核对。分量 PCHIP 与独立工作簿公式在两轮的最大差分别为 4.37×10⁻¹³、4.00×10⁻¹³ 个百分点以下。使用冻结设计提交中的已跟踪依赖独立通过两轮收件和派生表复算。台账及制表的 43 项单元测试通过，在临时副本把一个成功回调的 hash 帧次减一后，核验程序按预期拒绝该点。

## 复算

从仓库根目录执行。只用 Git 内的派生数据即可重算两轮 1,560 行分量及加权 BD、覆盖、两轮汇总及直接比较。计算复用项目的 PCHIP 和独立工作簿公式。可选 `--plot` 用 Matplotlib 重新生成图。

```bash
python3 -B docs/experiments/results/bugfix_20261203/analyze.py
```

有本批原始工作簿、Next10 的来源清单和独立参考 CSV 时，还可验证来源与归档数值。以下两条默认只读检查，独立参考也可用 `--anchor-csv` 指向同指纹副本。

```bash
python3 -B scripts/bugfix20_results_ledger.py \
  --reports experiments/test_bugfix20_LB_CE/reports \
  --out docs/experiments/results/bugfix_20261203/bugfix20 --check
python3 -B docs/experiments/results/bugfix_20261203/verify_next10.py \
  --reports experiments/test_bugfix10CE_2B_20261202
```
