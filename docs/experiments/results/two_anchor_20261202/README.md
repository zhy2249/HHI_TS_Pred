# 修复前后联合分析：派生数据与复现

本目录对应[联合分析报告](../../TS_Predictor_Two_Anchor_Robustness_20261202.md)。输入固定于 `zhy2249/HHI_TS_Pred@1bdfd4701185ffdf4681702b61c5d42333448e53`，不包含新增实测或正式补点。

## 文件

| 文件 | 含义 |
|---|---|
| `complete_method_summary.csv` | 五个完整方法新旧 CE、符号一致性、留一范围和达到双目标所需 B |
| `old_new_paired_sequences.csv` | 35 个旧新方法/序列配对，含分量与描述性差值 |
| `direct_method_pairs.csv` | 五法两两直接重新积分，双方向分别计算；不能把反向 BD 简单取负 |
| `anchor_version_changes.csv` | 修复版 Current 直接对旧 Current 的逐序列 BD |
| `common_support_log_decomposition.csv` | 四条曲线共同质量区间上的平均 log 码率精确分解；单位 log 百分点 |
| `old_new_qp_diagnostics.csv` | 每次只替换一个 QP 的旧新诊断；各 QP 不相加 |
| `new_quality_bands.csv` | 保留四点 PCHIP，分别在相邻 QP 的公共质量区间积分 |
| `coverage.csv` | 各方法实测数量及每条序列已有 QP |
| `historical_panel_groups.csv` | 二十法旧轮 C/E/CE/B/BCE 来源汇总及完整性标签 |
| `forecasts.csv` | 十五个未完成方法的三场景、中心与最终敏感性包络；均非实测 |
| `backtests.csv` | 按实际缺失位置人工遮住完整方法，留方法家族回测 |
| `sequence_forecasts.csv` | 每方法每序列的缺失 QP 与预测情景 |
| `donor_sensitivity.csv` | 五法、R3 家族合并、移除 R3-2 三种权重敏感性 |
| `missing_point_sensitivity.csv` | 仅改变某一缺点时的条件 CE 情景宽度，用于排期，不是最坏界 |
| `metadata.json`、`validation.json`、`paired_validation.json` | 预测范围说明、已测结果核验与来源指纹 |
| `source_files.json` | 七个输入的不可变 commit、Git blob、SHA256 和来源 URL |
| `FORECAST_METHOD.md` | 预测方法、假设、数值与限制的完整说明 |
| 两幅 PNG | 旧新方法收益与逐序列漂移的描述图 |

`forecasts.csv` 的最终范围请读取 `scenario_low_including_donor_sensitivity_pct` 与 `scenario_high_including_donor_sensitivity_pct`；不带该后缀的范围仅为主模型。零新点方法的中心没有实测辨识力，不应据此精细排名。误差/差值单位为百分点，BD 水平单位为 %。

## 复现

需要 Python、NumPy、Pandas、SciPy；图形额外需要 Matplotlib。在仓库根目录顺序运行：

```bash
python3 docs/experiments/results/two_anchor_20261202/source_checks.py
python3 docs/experiments/results/two_anchor_20261202/analyze.py
python3 docs/experiments/results/two_anchor_20261202/diagnostics.py
python3 docs/experiments/results/two_anchor_20261202/donor_sensitivity.py
python3 docs/experiments/results/two_anchor_20261202/plot.py
```

`diagnostics.py` 会重新生成主预测；`donor_sensitivity.py` 应在最后刷新最终预测范围。脚本只读正式输入，在本分析目录写派生结果。输入身份发生变化会拒绝继续，避免把后续收件混入本快照。

本次独立重算与原表的差异在约 `1.5e-13` 个百分点以内。预测情景不等于实测，范围不等于统计置信区间；同点新旧变化也不是特定修复的因果效果。本目录没有进行视频编解码、原生程序/bitstream 验证或受控计时。
