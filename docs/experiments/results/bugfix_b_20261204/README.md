# 修复版 LB B 与同批 CE 明细 · 2026-12-04

本次收件位于 `experiments/test_bugfix10CE_2B_20261202/`。两份 B 方法分表各含 17/20 个通过点，新轮十组 CE 共 280/280 个通过点。此前已收的 276 个 CE 测试点及其参考 RD、编解码时间、回调日志摘要和帧核验次数与前次快照一致。[分析报告](../../TS_Predictor_Bugfix_LB_B_20261204.md) · [数值台账](../../TS_Predictor_Results_Ledger.md) · [12 月 3 日快照](../bugfix_20261203/README.md)

| 文件 | 内容 |
|---|---|
| [本次四种方法原始状态的派生明细](intake_points.csv) | 两份 B 各 20 行，两份刚完整的 CE 各 28 行。含实际码率、Y/U/V PSNR、同表参考、分表位置、回调摘要和缺失状态。CE 其余八组可查前次快照 |
| [B 的登记版 Current 与本轮核验](current_b.csv) | 20 行。含独立 CSV 物理行号、全部四元组、本轮 Current 状态及已收到的回调摘要 |
| [用于暂估的 B 测试和参考](b_estimate_inputs.csv) | 40 行。分别保存测试端原始状态、参考来源和四点估算实际输入。`anchor_imputed` 表示授权代入 |
| [序列、类别及逐 QP BD-rate](b_bce_bdrate.csv) | 两种 B 方法对应的 B/C/E/CE/BCE 及十二条序列，每个范围均含 Y、U、V 与 6:1:1，记录样本数、序列名、实测与补点数 |
| [三点敏感性检查](b_qp27_37.csv) | 仅比较各自实测的 QP27、32、37。对五条 B 序列使用相同 QP 范围，另列 B 均值 |
| [补齐的两种 CE 方法](ce_completed_bdrate.csv) | R8-9、R14-5 的全套四点和逐 QP 结果，七条序列及 C/E/CE |
| [来源指纹及任务覆盖](sources.json) | 十二份本次实际采用的分表、总表、回调清单 SHA256，每个方法的构建指纹和通过数量。文件中的 `anchor_rd_sha256` 对应 CE28 |

## 分母与补点

参考取自用户已登记的 `anchor_bugfix_20261201.csv`，SHA256 为 `416731989ceb81ff8c84307ea0f38d2e1967c5f7d6d16f2292b40a19e39bb408`。在本轮 Current 全部 17 个通过点上，两张 B 分表与独立登记表的总码率和三个 PSNR 在表格保存精度下逐值相同。其余三个独立参考的已登记数值如下。

| LB 序列与 QP | 独立 CSV 行 | kbps | Y dB | U dB | V dB |
|---|---:|---:|---:|---:|---:|
| MarketPlace QP22 | 265 | 9258.5056 | 40.5860 | 44.4465 | 45.0604 |
| BasketballDrive QP22 | 277 | 13113.4832 | 39.5592 | 44.2569 | 45.5735 |
| BQTerrace QP22 | 281 | 28647.8672 | 38.2230 | 42.9402 | 45.3845 |

这三点用于暂估和构造完整参考曲线。两份实验的实测测试值及本轮 Current 的日志字段仍为空。独立登记表缺少这三点与本轮程序、输入及帧数身份相同的单独回调证明。本批回传的 R13-2、Fixed-NoPred、Current 各有 20 份作业回执、17 个通过回调，每组报告 4,750 编码帧和 47,500 次解码帧核验。本地核验覆盖总表、分表、回执、配置与回调指纹，未重跑编解码。

在 `b_bce_bdrate.csv` 中，`four_point_measured` 只纳入四个测试点均实测的序列，B 为 2/5，BCE 为 9/12。`four_point_estimate` 使用授权补点，B 为 17 实测＋3 补点，BCE 为 45 实测＋3 补点。22、27、32、37 各行仅替换一个实测测试点。B 的 QP22 只含两条，其他 QP 各五条。`subset` 表示均值只覆盖所列序列，`missing` 的数值为空。`registered_only_anchor_points_used` 统计进入相应参考曲线且缺本轮回调的登记点，每条入选序列分别计数。三点检查另列，使用各分量实测公共质量区间。

## 复算

在仓库根目录运行以下命令，仅依赖 Python 标准库和 Git 中的派生表。

```bash
python3 -B docs/experiments/results/bugfix_b_20261204/recalculate.py
```

本地另有该批原始回传和登记表时，可逐项对照来源。可用 `--reports` 和 `--anchor-csv` 指定迁移后的路径。

```bash
python3 -B docs/experiments/results/bugfix_b_20261204/recalculate.py --verify-intake
```

以上两种核验均已在只含本分支已跟踪脚本的独立目录中通过。44 个有效 B 序列四点或逐 QP 结果与工作簿 VBA 的独立公式实现相比，最大分量或加权差为 3.7×10⁻¹³ 个百分点。将任一 B 方法的一个已通过 Current 码率改动 0.001 kbps，核验即拒绝该输入。项目既有台账的 40 项单元测试通过。
