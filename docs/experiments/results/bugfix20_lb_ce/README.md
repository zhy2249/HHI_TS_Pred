# 修复版 Current 的 LB CE 数据（首批）

2026-12-03 已收齐 560/560 个原轮实测点。[原轮终版与新轮数据入口](../bugfix_20261203/README.md) · [第二批 454 点快照](../bugfix20_lb_ce_20261202_1838/README.md)。本目录对应首批的 215 点，也供跨版本分析复现当时的预测。

2026-12-02 收件，方法目录按 `nonexpert-v2` 的 20 个固定编号登记。当前有 215/560 个 pass 点、345 个空位、36/140 条完整序列曲线。对照为 `anchor_bugfix_20261201`。历史轮次保留各自原参考。[总结果台账](../../TS_Predictor_Results_Ledger.md) · [本批分析](../../TS_Predictor_Bugfix20_Partial_20261202.md)

| 查询文件 | 内容 |
|---|---|
| [rd_points.csv](rd_points.csv) | 20 个方法 × 7 条序列 × 4 个 QP。实验与 Current 的 kbps、Y/U/V PSNR（dB）、编码和解码秒数、实验点状态、分表名、两张 sheet 的单元格范围、总表逐点行号 |
| [bdrate.csv](bdrate.csv) | 每个方法按 7 条序列和 C/E/CE 三种范围列出四点整体及 QP22/27/32/37 的 Y/U/V 和 6:1:1 BD-rate，单位 %，共 1,000 行。有效序列的名称和数量均保留。未覆盖整组时，该组均值留空 |
| [direct_comparisons.csv](direct_comparisons.csv) | 仅对七条序列两侧曲线均完整的比较。reference 表示直接积分的参考。含 C/E/CE、改善条数、中位数、逐一去除序列后的均值范围、按类别重采样区间及七条序列的结果 |
| [sources.json](sources.json) | 独立参考 CSV 指纹、规范化 28 个参考 RD 元组的指纹、本地 21 个收件工作簿的 SHA256。各方法的原始 CSV 指纹与模式匹配状态取自服务器总表 |

收件在 `experiments/test_bugfix20_LB_CE/reports/`。复算逐行核对总表、各分表与独立参考 CSV。实验缺点不补，整体仅取实测四点曲线。逐 QP 每次仅替换该 QP 的完整 RD 元组，其余三点使用修复版 Current。逐分量 PCHIP 后按 6:1:1 加权，CE 为七序列等权。

从归档的逐点 CSV 用项目内按工作簿 VBA 公式独立转写的实现复核 1,000 行 BD 表。348 行可计算，其余 652 行的覆盖和空值均一致，分量及加权数值的最大差低于 4 × 10⁻¹³ 个百分点。

此次另核对了先前放在仓库根目录的 `AJ2017_2.csv`。其 SHA256 为 `d87d9642face64f7c0f9a8d04e8ca65d5836c0552b0eb47223d371f0906838d9`，与总表的 R3-2 原始 CSV 指纹相同，28 条记录的十个字段均匹配。该副本计入同一次运行。其余方法的服务器原始 CSV 未随这批工作簿交付。服务器实际程序、帧数、节点及逐帧 hash 沿用未独立核验状态。

复算首批需要保存的上午原始工作簿。将 `--reports` 指向该批工作簿所在目录，默认 anchor 来自同级参考仓库，也可通过 `--anchor-csv` 指定同 SHA256 的独立副本。检查时只读输入和已登记文件。

```bash
python3 scripts/bugfix20_results_ledger.py --reports /path/to/first-batch/reports --check
```

下一次收件可先复算到临时目录，与本次快照对比。

```bash
python3 scripts/bugfix20_results_ledger.py --out runs/bugfix20_next_review
```
