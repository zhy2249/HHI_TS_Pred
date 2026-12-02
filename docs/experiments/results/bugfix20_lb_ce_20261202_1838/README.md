# 修复版 LB CE 数值明细 · 2026-12-02 18:38

20 个非专家方法，7 条 C/E 序列，QP22/27/32/37。收件来自 `experiments/test_bugfix20_LB_CE/reports/` 的 20 份方法工作簿及 `汇总.xlsx`。454/560 个方法×序列×QP 有实测值，106 个缺失。完整四点序列曲线为 93/140，12 个方法有完整 CE。[数值台账](../../TS_Predictor_Results_Ledger.md) · [第二批分析](../../TS_Predictor_Bugfix20_Second_20261202.md) · [首批 215 点](../bugfix20_lb_ce/README.md)

| 文件 | 查询内容 |
|---|---|
| [rd_points.csv](rd_points.csv) | 560 个计划点的状态。实验和修复版 Current 各自的总码率（kbps）、Y/U/V PSNR（dB）、编码和解码时间（s），包含工作簿、Test/Reference 单元格和总表行号 |
| [bdrate.csv](bdrate.csv) | 逐序列和 C/E/CE 的整体四点及逐 QP BD-rate。每行有分量、6:1:1、应有与有效序列数、有效序列名和状态。按 `experiment`、`scope`、`qp_or_curve` 查询 |
| [direct_comparisons.csv](direct_comparisons.csv) | 12 个完整方法对 Current 以及首批延续的 3 对方法的直接积分。含各序列、改善条数、中位数、留一均值范围，以及按类别重采样的百分位数 |
| [paired_methods.csv](paired_methods.csv) | 本批关注的 9 对方法。用 `reference` 列指定的方法作直接积分对照。含 CE 分量、C/E/CE、七序列结果、改善条数和两法完全相同的 RD 元组数（分母 28） |
| [sources.json](sources.json) | 21 份本地工作簿、独立 Current CSV 及规范化参考 RD 的 SHA256。逐方法记录服务器上报的源 CSV 指纹和身份定位状态 |
| [verify_tables.py](verify_tables.py) | 仅从归档的 RD 元组复算 1,000 行 BD 表，并核对上述 9 对方法。使用仓库内按工作簿 VBA 转写的积分函数，依赖 Python 标准库 |

独立修复版 Current 的 28 个码率和 PSNR 元组逐点匹配分表与总表。参考 RD 指纹为 `9bc040c36f515e5cd49761b53cb6dce2c3b001241a6d70874e7343bdfa4acbe6`。本批总表 SHA256 为 `22a748b974d6b2a0bcf5a590ac7279070a545f5e7e3c9957d808bd77502da181`。分表的来源标识采用服务器目录和任务计划，正式运行时的程序身份、帧范围、运行节点及解码 hash 尚缺独立核验材料。[来源清单](sources.json)

每条序列对 Y/U/V 分别计算公共 PSNR 区间的 PCHIP BD-rate，再以 `(6Y+U+V)/8` 加权。整体曲线要求四个 QP 全部实测。逐 QP 只把该目标点的实验 RD 元组代入 Current 四点曲线，缺目标点时留空。C/E/CE 分别要求 4/3/7 条有效序列。1,000 行中 767 行有效、233 行空缺，独立复算覆盖数和空值均一致，数值最大差为 `4.36e-13` 个百分点。重采样采用 C 内有放回取 4 条、E 内取 3 条的 6,912 种有序组合，区间反映这七条内容的敏感性。

只使用已提交的派生数据即可核验第二批数值。从项目根目录执行以下命令。

```bash
python3 -B docs/experiments/results/bugfix20_lb_ce_20261202_1838/verify_tables.py
```

如持有本批工作簿和独立修复版 Current 原始 CSV，可进一步复核收件与四份标准派生文件。下列命令默认从同级参考仓库读取已登记的 anchor CSV，也可用 `--anchor-csv` 指定同指纹副本。以收件时间命名输出目录，便于与后续快照逐点对比。

```bash
python3 -B scripts/bugfix20_results_ledger.py \
  --reports experiments/test_bugfix20_LB_CE/reports \
  --out docs/experiments/results/bugfix20_lb_ce_20261202_1838 --check
```
