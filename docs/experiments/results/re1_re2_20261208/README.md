# 2026-12-08 · 修复版 LB 的逐点记录与 BD-rate

RE1 的 20 种、RE2 的 10 种方法各有 28 个完整 CE 实测点。另有七种方法的 122/140 个 B 测试点，参考 B Current 的 20/20 个点已通过回调。本目录保存 980 条计划方法点中的 962 条实测数据及 18 条缺失记录，另附参考曲线。算入更早两批，完整 CE 方法共有 60 种。[分析报告](../../TS_Predictor_RE1_RE2_Results_20261208.md) · [结果台账](../../TS_Predictor_Results_Ledger.md)

| 文件 | 查询内容 |
|---|---|
| [rd_points.csv](rd_points.csv) | 按轮次、实验、序列和 QP 查 Test/Current 总码率、Y/U/V PSNR、状态、帧数、源工作簿、单元格及回调日志 SHA256。包含旧两组 B 和新两轮的 CE/B。18 个缺点的 Test 四元组留空。 |
| [current_b.csv](current_b.csv) | 所有 20 个独立 B Current 的四元组、状态与回调 SHA256。`previous_run_status` 沿用最初 17/20 的参照列。12 月 4 日在 RE1 已核到 18/20，本次三份回传指向同一个完整作业集。 |
| [ce_bdrate.csv](ce_bdrate.csv) | 本次 30 种 CE 方法的逐序列、C/E/CE 分量和 6:1:1 四点及逐 QP 结果。序列行附重叠 PSNR 范围和与工作簿算法的最大差值。 |
| [ce_ranking.csv](ce_ranking.csv) | 修复版 60 种全实测方法的 C、E、CE、Y/U/V、逐 QP、获益序列数、敏感性和达到 B/BCE 双目标所需的 B。早期方法的逐点来源见[历史快照](../bugfix_20261203/README.md)及[其后补齐的 CE](../bugfix_b_20261204/README.md)。 |
| [ce_pairs.csv](ce_pairs.csv) | 23 组方法间直接重算的四点 BD-rate，各自有共同质量区间，按序列和 C/E/CE 提供。 |
| [b_bce_bdrate.csv](b_bce_bdrate.csv) | 七种方法的 B 各序列及 B/C/E/CE/BCE 的 Y/U/V 和加权 BD-rate、计划/有效序列数、可用序列名、实测/补点计数。 |
| [b_imputed_points.csv](b_imputed_points.csv) | 估计时替换的 18 个 B 点，每行附原缺失状态、位置、替代用的 Current 四元组及指纹。 |
| [b_qp27_37.csv](b_qp27_37.csv) | 只取 QP27/32/37 三个都实测的点，在较窄的公共区间独立积分。`available_B_subset` 表示有效序列不足五条。 |
| [imputation_backtest.csv](imputation_backtest.csv) | 在两个已收齐的 B 对照上分别应用五种候选的缺点位置。差值以百分点表示。 |
| [r8_11_vs_r14_3.csv](r8_11_vs_r14_3.csv) | R8-11 以 R14-3 为参考的逐序列与 B/CE/BCE 直接比较，三处共同缺点在双方均使用同一 Current。 |
| [sources.json](sources.json) | 设计和源码标识、工作簿与回传清单指纹、登记参考的指纹、对历史点和跨轮转列回执的校验计数。 |
| [b_sequences.png](b_sequences.png) | 七种方法在五条 B 序列的四点 6:1:1 结果；星号数量表示该序列引用了几个 Current 补点。 |

## 如何读四点、逐 QP 和不完整覆盖

- 数值为百分数单位，每条序列用四个码率与每个分量 PSNR 的公共区间积分，再算 `(6Y+U+V)/8`。B、C、E、CE、BCE 分别有 5、4、3、7、12 条序列，类内序列等权。
- `curve_or_qp=measured4` 要求每条参与序列的四个 Test 点全部实测。`anchor_fill4` 对明细列出的缺点使用同序列同 QP 修复版 Current。全实测方法的两行数值相同，`imputed_test_points=0`。
- `curve_or_qp=22/27/32/37` 使用该 QP 唯一的实测 Test 点，并让另外三点取 Current，得出该 QP 的独立影响。目标点缺失时不给它赋零。每个 QP 独立积分，四个数不能相加还原整条曲线。
- 在 B/BCE 表，`bd_*` 仅在该行计划序列均有效时填写；覆盖不足时把可用序列的均值放入 `subset_bd_*`，分母和名单与结果同行。在序列行中缺少目标点时两类数值都留空。CE 排名中的删除最优两条、留一和重采样指标仅描述七条序列的敏感性。

## 复现与来源复核

从仓库根目录运行下列命令。第一条直接读取已提交的逐点 CSV，重算并逐字节核对八张派生数值表。第二条从原始收件重新核验数据、清单和参考指纹。可选图由第三条重新绘制，需要 Matplotlib。

```bash
python3 -B docs/experiments/results/re1_re2_20261208/recalculate.py
python3 -B docs/experiments/results/re1_re2_20261208/verify_sources.py
python3 -B docs/experiments/results/re1_re2_20261208/recalculate.py --plot
```

源表复核默认读取 `experiments/test_bugfix10CE_2B_20261202/`、`experiments/test_ts_re1_LB_CE_B/`、`experiments/test_ts_re2_LB_CE_B/`，参考 CSV 取同级基线工程登记的 `anchor_bugfix_20261201.csv`。部署在其他目录时分别传 `--next10`、`--re1`、`--re2`、`--anchor-csv`。源工作簿和回调清单为只读输入。两个脚本仅在显式传入 `--write` 时写数值表，`--plot` 仅另存图像。

复核涵盖冻结方法清单、程序模式、作业身份、Test/Reference 和汇总表交叉检查、通过回调的日志指纹与帧校验计数、旧实测点稳定性，以及 RE2 转列的 336 条旧回执。帧校验计数来自服务器回调。单凭相同的 RD 四元组无法判定两条码流逐字节一致。未将回传的运行时间用于复杂度结论。

独立用项目中工作簿 VBA 积分公式的 Python 译本，从实测四元组和补点清单复算 B/BCE 表全部 420 行。1,548 个非空数值的最大偏差为 4.38 × 10⁻¹³ 个百分点，18 个缺点的原始 Test 均为空。新 CE 的序列行与该公式最大偏差为 4.81 × 10⁻¹³ 个百分点以内。故意改动 Current、缺点范围或空 Test 中任一数值时，补点校验均拒绝生成结果。较早 RE1 快照可按旧入口复算，结果台账的 40 项测试通过。
