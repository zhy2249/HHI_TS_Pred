# 2026-12-09 · RE3 与 Class B 实测更新

RE3 首批 313/340 个方法点已通过服务器回调。原七组 B 新增 14 点。此快照收录 480 行计划点，包含 RE3 新十组 CE 的 280 行，以及全部十种 B 方法的 200 行，其中 B 实测 169 行。三组新 B 的 QP22 均未回，缺少完整四点曲线。全部 70 种方法的 CE 可从已提交的本期与历史点复算。[分析报告](../../TS_Predictor_RE3_Results_20261209.md) · [数值台账](../../TS_Predictor_Results_Ledger.md) · [上期快照](../re1_re2_20261208/README.md)

| 文件 | 内容 |
|---|---|
| [rd_points.csv](rd_points.csv) | 方法、配置、序列、QP、总码率、Y/U/V PSNR、Current 四元组、实测状态及可定位到源工作簿的单元格、帧数和回调日志指纹。31 个缺点的 Test 四元组留空。 |
| [sources.json](sources.json) | 四个回传目录的来源摘要、冻结方案及源码身份、构建/回调与工作簿指纹、历史点核验和跨组回执计数。 |
| [ce_bdrate.csv](ce_bdrate.csv) | 10 组新 CE 的逐序列及 C/E/CE 结果，含各分量、四点、四种逐 QP 结果和序列公共质量区间。 |
| [ce_ranking.csv](ce_ranking.csv) | 修复版 70 种完整 CE 的分量、逐 QP、七序列敏感性、双目标所需 B。 |
| [ce_direct.csv](ce_direct.csv) | 26 组方法间直接四点积分，各组有七条序列、C/E 及 CE 分量。 |
| [b_summary.csv](b_summary.csv) | 十种 B 的实测点数、完整序列数、引用 Current 的点数、B/BCE 分量与加权主成绩，以及所需 B。 |
| [b_bce_bdrate.csv](b_bce_bdrate.csv) | 逐 B 序列、B/C/E/CE/BCE 的四点及单目标 QP；所有方法均附有效分母和名单，区分完整类别和可用子集。 |
| [previous_18_points.csv](previous_18_points.csv) · [b_imputed_points.csv](b_imputed_points.csv) | 先前获准暂估的 18 个点逐条列出当前实测/缺失状态、源表和四元组。第二张表仅列仍需使用 Current 的 4 个点及其证据。 |
| [changes_since_dec8.csv](changes_since_dec8.csv) · [bce_changes.png](bce_changes.png) | 原七种方法 B 各序列及 B、BCE 的 12 月 8 日值与本期值、补点数和差值（百分点）；图显示五种有回传变化的方法。 |
| [b_mask_backtest.csv](b_mask_backtest.csv) | 用四个全实测 B 方法分别遮去三组旧方法当前仍缺的位置。差值定义为补点减实测，单位为百分点。 |
| [b_qp27_37.csv](b_qp27_37.csv) | 仅用 QP27/32/37 三个实测点对公共区间积分的诊断。覆盖 0/5 时保留空值。 |

### 数值约定

- 每个序列分别对总码率和 Y、U、V PSNR 的公共区间做 PCHIP 积分，再按 `(6Y+U+V)/8` 加权。CE 七序列、B 五序列、BCE 十二序列等权。所有百分数列已乘 100。
- B 明细中 `measured4` 表示要求四个实测 Test 点。`anchor_fill4` 只对原七种方法输出，使用原 18 点清单中仍未回传的位置。原来就齐全的方法及本次补齐的方法这两种成绩相同。RE3 的 27 个新缺点保持空白。
- QP22/27/32/37 各列仅以该 QP 的真实 Test 替换对应 Current，曲线的另外三个点取 Current。目标点缺失时留空。覆盖不足时 `bd_*` 为空，`subset_bd_*` 和 `available_sequences` 给出有效子集。新 B 的 BCE 子集包含已有的七条 CE，不能用来代表十二条 BCE。
- 60 种已归档方法的 CE 直接复用旧实测点；新三种 B 对应的 84 个 CE 点逐行核对旧文件、实验编号、序列、QP 与码率/PSNR。独立的 [B Current 20 点](../re1_re2_20261208/current_b.csv) 在各轮回传中指向同一批作业。

### 复算

从仓库根目录运行。第一条只依赖 Git 中的逐点文件。第二条还需要四份原始回传目录，默认使用 `experiments/` 下的 Bugfix10、RE1、RE2、RE3，可用 `--next10`、`--re1`、`--re2`、`--re3` 指到其它位置。CE 参考 CSV 取 RE3 回传副本，SHA256 与此前独立登记的参考相同。第三条可选，需 Matplotlib。

```bash
python3 -B docs/experiments/results/re3_20261209/reproduce.py
python3 -B docs/experiments/results/re3_20261209/intake.py
python3 -B docs/experiments/results/re3_20261209/reproduce.py --plot
```

默认只读核对；仅显式传入 `--write` 才重建对应派生 CSV/JSON。两个计算脚本复用项目的台账、工作簿和历史校验实现。编码、逐帧解码哈希通过次数来自服务器回调，本地只做收件核验及独立数值复算。

另用工作簿积分算法的独立 Python 译本从四元组重算，覆盖新 CE 的逐序列与逐 QP、十种 B 的完整/部分口径、70 种 CE 排名和 26 组直接对照。4,961 个非空数值的最大差异为 4.06 × 10⁻¹³ 个百分点以内，并检查了不足分母时的空值。台账 40 项单元测试、12 月 4 日和 8 日归档的数值复算均通过。
