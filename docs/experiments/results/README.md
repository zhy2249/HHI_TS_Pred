# 实验结果明细

- [R142 编译期开关](r142_compiled/checks.json) · [交付指纹](r142_compiled/sources.json) · [资源记录](r142_compiled/resources.json)　只检查启动、SPS 和已有 RA 码流。

- **R142 短窗交付** [身份](r142_mix/short_release/identity.json) · [分类](r142_mix/short_release/groups.csv) · [匹配 C 类](r142_mix/short_release/matched.csv) · [逐点](r142_mix/short_release/points.csv) · [J](r142_mix/short_release/normal.csv) · [时间](r142_mix/short_release/time.csv) · [交叉计时](r142_mix/cross_a26c/identity.json) · [负载](r142_mix/load_a26c/summary.json)

- R142 [LB 普通编码](r142_mix/lb_normal/points.csv) · [完整 C 33 解码](r142_mix/timed_c16_a26c/sequences.csv) · [两个 65 帧点](r142_mix/timed_c65_2_a26c/sequences.csv) · [同核编码](r142_mix/enc_a26c_ba/combined.json)

- R142 [RaceHorsesC 普通写端](r142_mix/writer_race37/identity.json) · [CTU 分布](r142_mix/writer_race37/distribution.csv)

- R142 [单宏默认构建](r142_mix/macro/identity.json) · [52 个回读结果](r142_mix/macro/receiver.csv)

- R142 [两个基础版本的增量补丁指纹](r142_mix/enabled_patches.json) · [编码首对](r142_mix/enc_a26c_ab/points.csv)

- R136 [C 33 帧全表](r136_symmetric/timed_c16_a26c/sequences.csv) · [C 65 帧两点](r136_symmetric/timed_c65_2_a26c/sequences.csv) · [编码正反序](r136_symmetric/enc_a26c_ba/combined.json)

- [R142 RA C 16 点](r142_mix/fixed_c16/knots.csv) · [四条曲线](r142_mix/fixed_c16/curves.csv) · [分量归因](r142_mix/attribution_c16/effects.csv) · [RA 与 LB 覆盖](r142_mix/cohort_c16_b1/coverage.csv) · [R136 对照](r136_symmetric/fixed_c16/curves.csv)

- PartyScene 320 QP37 65 帧 [预测误差](r136_symmetric/party65_validation/error.csv) · [R136](r136_symmetric/party65/points.csv) · [R142](r142_mix/party65/points.csv)

- R142 [解码逐点](r142_mix/dec_d14a/points.csv) · [C 33 帧](r142_mix/timed_c15_d14/sequences.csv) · [B 辅测](r142_mix/timed_b1_d14/sequences.csv) · [C 65 帧](r142_mix/timed_c65_d14/sequences.csv) · [R136 编码首对](r136_symmetric/enc_a26c_ab/points.csv)

- R142 [正常编码 J](r142_mix/writer_c37/identity.json) · [LB 逐点](r142_mix/lb_ce7/receiver.csv) · [含 B 辅测的覆盖表](r142_mix/cohort_c15_b1/coverage.csv)

- R142 [正式状态直接核对](r142_mix/direct17/identity.json)，含旁路和所有重放位置。

- R142 [复现信息](r142_mix/build.json) · [RA C 33 帧](r142_mix/fixed_c15/knots.csv) · [曲线](r142_mix/fixed_c15/curves.csv) · [B 33 帧](r142_mix/cactus37/knots.csv) · [C 65 帧](r142_mix/mall65/knots.csv) · [分量归因](r142_mix/attribution_c15/effects.csv)

- [R136 统一覆盖表](r136_symmetric/cohort_c15_b1/coverage.csv) 含 RA B 类辅测单点及 LB 载荷回执核验，D 不计。

- [R141 风险](r141_regret/first/points.csv) · [R142 计分](r142_mix/first/points.csv) · [重写](r142_mix/wire16/points.csv) · [压缩证书](r142_mix/wire16/compressed.txt)

- R136 [C 类 15 点](r136_symmetric/fixed_c15/knots.csv) · [三条曲线](r136_symmetric/fixed_c15/curves.csv) · [压力测试](r136_symmetric/stress_fixed_c15/scenarios.csv) · [解码配对](r136_symmetric/dec_d14a/points.csv)

- [R136 PartyScene 320 QP37 的 65 帧事前预测](r136_symmetric/party65_prior/forecast.csv)

- R136 [普通编码 J](r136_symmetric/writer_c37/identity.json) · [LB 兼容](r136_symmetric/lb_ce7/receiver.csv) · [PartyScene 27](r136_symmetric/party27/knots.csv)

- [R137 第二票](r137_surplus/first/points.csv) · [R138 条件分解](r138_incidence/first/groups.csv) · [R139、R140 变化下界](r139_breaks/first/points.csv)

- R136 [程序身份](r136_symmetric/build.json) · [C 33 帧](r136_symmetric/fixed_c13/points.csv) · [曲线](r136_symmetric/fixed_c13/curves.csv) · [B 辅测](r136_symmetric/cactus37/points.csv) · [C 65 帧](r136_symmetric/mall65/points.csv) · [条件区间](r136_symmetric/stress_fixed_c13/scenarios.csv)

- R136 [固定 R131 头重写](r136_symmetric/wire14/points.csv) · [RaceHorsesC 27 的 R131 点](r131_scale/race27/knots.csv)

- [R133 至 R135 固定 R131 头的算术重写](r135_joint/wire14/points.csv)

- R136 [分窗价格](r136_symmetric/c9/points.csv) · [等价检查](r136_symmetric/c9/identity.json)

- R131 [解码配对](r131_scale/dec_d14a/points.csv) · [C 33 帧](r131_scale/timed_c12_d14/sequences.csv) · [B 33 帧](r131_scale/timed_b1_d14/sequences.csv) · [C 65 帧](r131_scale/timed_c65_d14/sequences.csv) · [LB 兼容](r131_scale/lb_ce7/receiver.csv)

- [R133 静默机会](r133_trials/c9/points.csv) · [R134 同边和交换](r134_borders/c9/points.csv) · [R135 联合求解](r135_joint/c9/points.csv) · [近似误差](r135_joint/gap/groups.csv)

- R131 [普通编码逐图 J](r131_scale/writer_c37/pictures.csv) · [费用分布](r131_scale/writer_c37/distribution.csv)

- R132 [逐点区间上界](r132_range/first/windows.csv) · [行表](r132_range/first/caps.csv)

- R131 [RA C 33 帧](r131_scale/fixed_c12/knots.csv) · [完整四点](r131_scale/fixed_c12/curves.csv) · [B 辅测](r131_scale/cactus37/knots.csv) · [C 65 帧](r131_scale/mall65/knots.csv) · [范围](r131_scale/panel_c12/identity.json) · [敏感性](r131_scale/stress_fixed_c12/scenarios.csv)

- [R126 普通编码](r126_envelope/enc_d14a_ba/points.csv) · [PartyScene QP37](r126_envelope/party37/points.csv)

- [R131 静默数控制](r131_scale/phase/points.csv) · [分参考组](r131_scale/phase/roles.csv) · [R126 条件区间](r126_envelope/stress_fixed_c11/weighted.csv) · [R123 条件区间](r123_survival/stress_fixed_c11/weighted.csv)

- [R122 两组预测误差](r122_shift/mall65_paired/error.csv) · [R123 额外覆盖](r123_survival/mall65_paired/support.csv) · [R126 65 帧点](r126_envelope/mall65/points.csv) · [R129 费用拆分](r129_silence/phase/roles.csv) · [R130](r130_centre/phase/points.csv)

- [R126 正常写码 J](r126_envelope/writer_c37/identity.json) · [普通解码](r126_envelope/decoded_c11b_d14/points.csv) · [LB 兼容](r126_envelope/lb_ce7/receiver.csv) · [R127 符号](r127_rank/c11b/points.csv) · [R128 条件](r128_root/c11b/points.csv)

- [R126 双端 C 类](r126_envelope/fixed_c11/points.csv) · [同窗曲线](r126_envelope/fixed_c11/curves.csv) · [B 类 Cactus](r126_envelope/cactus37/points.csv) · [代码和程序指纹](r126_envelope/build.json)

- [R123 十一点配对](r123_survival/fixed_c11/paired.csv) · [两条完整短窗曲线](r123_survival/fixed_c11/curves.csv) · [覆盖和缺点](r123_survival/panel_c11/coverage.csv)

- [R123 实际 J](r123_survival/writer_c37/identity.json) · [恢复后负载](r123_survival/d14_resume.json) · [R126 算术对照](r126_envelope/wire_c10/points.csv)

- [R125 同轨迹实发费用](r125_neighbour/c10/points.csv) · [二阶矩](r125_neighbour/c10/moments.csv) · [R126 有序及最坏情形对照](r126_envelope/c10/points.csv)

- [R123 解码 80 对](r123_survival/decoded_c10_d14/points.csv) · [序列汇总](r123_survival/timed_c10_d14/sequences.csv) · [LB 接收端](r123_survival/lb_ce7/receiver.csv) · [65 帧预测](r123_survival/mall65_prior/forecast.csv)

- [R124 奇偶位逐窗静态价格](r124_parity/c9/points.csv) · [幅度分布](r124_parity/c9/histogram.csv)

- [R123 双端码率和 PSNR](r123_survival/fixed_c10/knots.csv) · [四点曲线](r123_survival/fixed_c10/curves.csv) · [实际增量与反例](r123_survival/fixed_c10/paired.csv) · [后续点和诊断](r123_survival/c10/points.csv)

- [R123 九窗费用](r123_survival/c9/points.csv) · [亮度覆盖率分组](r123_survival/c9/groups.csv) · [联合估计及 Lean 证书](r123_survival/c9/identity.json)

- [R122 正常编码 CTU 配对](r122_shift/writer_c37/identity.json) · [LB 33 点 R82 兼容性](r122_shift/lb_ce7/receiver.csv) · [65 帧事前预测](r122_shift/mall65_prior/forecast.csv)

- [R120、R121 诊断](r121_shape/c9/points.csv) · [R122 预估](r122_shift/c9/points.csv) · [双端核验](r122_shift/fixed_c9/paired.csv) · [实际曲线](r122_shift/fixed_c9/curves.csv) · [解码计时](r122_shift/timed_c9_cf3b/sequences.csv) · [LB 七条曲线](r114_budget/lb_ce7/curves.csv) · [当前覆盖](r122_shift/panel_c9/coverage.csv)

- [8 窗覆盖](r114_budget/panel_c8/coverage.csv) · [RA 8 点](r114_budget/c8/knots.csv) · [LB 6 条曲线](r114_budget/lb_c6/curves.csv) · [编码反序](r114_budget/enc_b31b_ba/combined.json) · [解码复测](r114_budget/timed_c8_b31b/sequences.csv) · [R118 面积](r118_selection/c7/points.csv) · [R119 模式](r119_mode/c8/points.csv)

- [前次序列覆盖](r114_budget/panel_c7/coverage.csv) · [C 类曲线](r114_budget/c7/curves.csv) · [LB 新增四点](r114_budget/lb_c5/curves.csv) · [R114 正常写端 J](r114_budget/writer_c37/identity.json) · [R115 至 R117 诊断费用](r117_centered/wire_c7/arms.csv)

**验收范围**　RA 正式 A/B/C，当前以 C 为主并补 B。LB 正式 B/C/E，当前以 C/E 为主。D 只保留原始研究参考。旧文档中任何含 D 的汇总均不作当前均值。

- [当前覆盖表](r114_budget/panel_c6/coverage.csv) · [C 类 R109](r109_contrast/c6/points.csv) · [C 类 R114](r114_budget/c6/points.csv) · [C/E 兼容性](r114_budget/lb_ce/read.csv)

- [R107 前瞻验证](r107_phase/bubbles37_observed/error.csv) · [R109 逐序列码率和质量](r109_contrast/checked17/knots.csv) · [分量 BD](r109_contrast/checked17/curves.csv) · [正常写端 J](r109_contrast/writer_j/pictures.csv) · [R110](r110_pass/first/points.csv) · [R111](r111_interval/first/states.csv)

- [R102 正常写端配对](r102_prefix/writer_j/identity.json) · [LB 新增 B 类点](r102_prefix/lb_with_cactus/points.csv) · [R103 条件密度](r103_density/first/prices.csv) · [R104](r104_overlap/check13/prices.csv) · [R105](r105_sequential/first/prices.csv) · [R106](r106_layers/check13/prices.csv)

- [R99 与 R100 条件矩](r100_stopped/first/attribution.csv) · [R101 逐图](r101_mix/first/pictures.csv) · [R102 四版本首批](r102_prefix/verified10/points.csv) · [BlowingBubbles 码率和 PSNR](r102_prefix/bbl_curve/knots.csv) · [四点曲线](r102_prefix/bbl_curve/curves.csv)

- [R95 等价加速](r95_evidence/first/points.csv) · [R96 同程序计时](r96_fixed/timed9/points.csv) · [RA 逐点质量](r96_fixed/audit8/knots.csv) · [LB 29 窗](r96_fixed/lb29/points.csv) · [R97/R98 费用](r98_transfer/mirror/costs.csv)

- [R92 各分量和加权结果](r92_causal/checked8/curves.csv) · [逐点验证](r92_causal/checked8/points.csv) · [实际 J](r92_causal/writer_j/pictures.csv)

- [R89 正常编解码与逐阶段验证](r89_group/README.md) · [短帧各分量](r89_group/bqs4/curves.csv)

- [R85 双参考配对短帧数据及核验命令](r85_bracket/README.md)

- [R27–R38 的实发、原生 J、重建误差与验证状态](../TS_Decoder_RD_Recovery.md)

- [R24 逐字节验证](r24_odds/wire_initial/active.csv) · [R25 普通系数 J](r25_dq/first/points.csv) · [R26 原生、子模型和混合 J](r26_last/first/points.csv)

- [R22 整数归因](r22_attribution/development/attribution.csv) · [R23 首占用实测与概率校准](r23_nonempty/development/points.csv)

- [重训练 Current 上的 R20 固定 q 同入口 J](r20_interval/development/grouped.csv) · [原生程序与模型核验](r20_interval/verification.json)
- [R21 逐点奇偶预算上界](r21_parity/development/points.csv) · [有限差分与来源](r21_parity/development/identity.json)


更新时间：2026-12-01。仅数据登记，不含实验分析。

[返回总结果台账](../TS_Predictor_Results_Ledger.md)

下列轮次和 CSV 使用修复前 Current。修复版 Current 的 20 组 LB CE 复测有[独立数值明细](bugfix20_lb_ce/README.md)，后续 CE/B/BCE 的逐点归档按日期列在[实验文档索引](../README.md#常用入口)。

每个实验按配置、序列列出 QP22/27/32/37 的总码率（kbps）、Y/U/V PSNR（dB），
并并列 Current 参考点；每条序列单独列出 Y/U/V BD-rate 及 6:1:1 加权 BD-rate（%）。
整体 BD-rate 使用完整实验四点曲线。QP分析每列只替换对应实验点，其余三个点使用Current。两者分开登记，QP列不可相加还原整体BD-rate；负数为节省，不先加权PSNR。

CSV 的空字段和 Markdown 的“—”均为缺失/不可计算，不是零。补点逐点标记且保留原工作簿定位。
各组的 incomplete 整体实验曲线不计算整体 BD-rate；组级可用子集均值明确标记，不冒充完整 CE/BCE。
若参考点状态不是 pass，保留其原始数值和状态，但对应序列不计算 BD-rate。
用户明确排除的结果标记 excluded_unreliable，原数值留存但不参与任何 BD-rate 或效果均值。
逐序列/类别 CSV 的 measured_points 为收到的数值点数，包含该类排除点；是否纳入以 status/scope_status 为准。
CSV 主来源按 catalog 精确指定文件，行号保留为 CSV!B行:E行；不会据此声称存在独立的工作簿 Reference 核对。
这里只核验表内数值、指定 Current Reference 和可用配套 CSV；不认证服务器宏、帧范围或解码 hash。

## 查询文件

- [逐 QP 数据 CSV](rd_points.csv)：含实验、配置、序列、QP、两组 RD 值、来源单元格和补点状态。
- [逐序列 BD-rate CSV](sequence_bdrate.csv)：含分量、加权 BD、实测/补点/缺失数量及积分区间。
- [类别汇总 CSV](group_summary.csv)：按序列等权，含有效序列数及完整/子集标记。
- [QP 分析 CSV](qp_bdrate.csv)：逐实验/配置/序列/QP的分量及6:1:1 BD-rate、状态、积分区间与来源。
- [QP 类别汇总 CSV](qp_group_summary.csv)：每个QP单独统计有效序列、集合与均值；缺点不补零。
- [来源与核验记录](sources.json)：源文件 SHA256、配套 CSV 核对及 VBA 数值交叉检查。

## 按实验轮次

| 轮次 | 方法数 | 实测点 | anchor 补点 | 缺失点 |
| --- | --- | --- | --- | --- |
| [FIXED](fixed.md) | 3 | 220 | 0 | 0 |
| [CONDITIONAL](conditional.md) | 5 | 130 | 9 | 1 |
| [R2](r2.md) | 4 | 112 | 0 | 0 |
| [R3](r3.md) | 4 | 232 | 3 | 1 |
| [R4](r4.md) | 6 | 168 | 0 | 0 |
| [R5](r5.md) | 2 | 56 | 0 | 0 |
| [R6](r6.md) | 7 | 216 | 0 | 0 |
| [R7](r7.md) | 2 | 56 | 0 | 0 |
| [R8](r8.md) | 24 | 670 | 2 | 0 |
| [R9](r9.md) | 13 | 384 | 0 | 0 |
| [R10](r10.md) | 6 | 186 | 2 | 0 |
| [R11](r11.md) | 8 | 243 | 0 | 1 |
| [R12](r12.md) | 12 | 439 | 0 | 37 |
| [R13](r13.md) | 2 | 92 | 0 | 4 |
| [R14](r14.md) | 15 | 412 | 0 | 8 |
| [R15](r15.md) | 4 | 112 | 0 | 0 |

QP分析当前登记：R3、R6、R13、R14、R15。其目标必须为可靠实测；历史anchor补点目标留空，原整体曲线的补点与完整性状态不变。
QP分析Markdown的空白数值栏与CSV空字段均表示不可计算，原因列保留；不代表0%。

## 维护与复现

在仓库根目录运行（只读源表，生成本目录派生文件）：

```bash
python3 scripts/ts_results_ledger.py
python3 scripts/ts_results_ledger.py --date 2026-12-01 --check
```

新增实验在脚本 catalog 中登记身份和源表路径；历史补点白名单不自动扩展。
实际数值出现后优先使用实际值。`--check` 只比对当前输入生成的内容与已登记文件，不写文件。
旧汇总的补点替换等变更保留在总结果台账中；源工作簿、CSV 和外部原稿不改写。
