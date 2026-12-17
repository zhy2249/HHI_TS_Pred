# 实验文档索引

这里存放项目维护的 TS predictor 实验文档及独立编码理论研究。文件名和实验编号保持不变，便于沿用历史引用。
文档有各自的日期与状态；历史报告不因移动目录变成当前结论。

## 常用入口

- [E9.1–2　参考图信息与有限条件表](atg_e9/03_temporal.md) · [数据和来源](results/atg_e9_20261217/part1/README.md)

- [E9.3　块尺度条件与跨语法计算分配](atg_e9/06_relative.md) · [数据和来源](results/atg_e9_20261217/part2/README.md)

- [E9.3　研究包、构建与预检交接](atg_e9/05_build.md)

- [E9.4–8　多源预测与原生核验](atg_e9/08_fusion.md) · [数据和来源](results/atg_e9_20261217/part3/README.md)

- [E9.4–7　信息来源与消融](atg_e9/07_sources.md) · [E9.8 构建与交接](atg_e9/09_build.md)

- [E9.9　预测预算和载荷价格界](atg_e9/10_budget.md) · [数据和来源](results/atg_e9_20261217/part4/README.md)

- [E9.9　源码与脚本预检](atg_e9/11_build.md)

- [E9.10　按前缀选择参考图观测范围](atg_e9/12_stencil.md) · [数据和来源](results/atg_e9_20261217/part5/README.md)

- [E9.10　源码及脚本交接](atg_e9/13_build.md)

- [E9.11–12　独立片名、主动信令与等价实现](atg_e9/15_ritual.md) · [数据和来源](results/atg_e9_20261217/part6/README.md)

- [E9.11–12　实际信令](atg_e9/14_signalling.md) · [等价实现和测试建议](atg_e9/16_review.md)

- [E9.13　末位置几何与风险集校准](atg_e9/18_spectrum.md) · [数据和来源](results/atg_e9_20261217/part7/README.md)

- [E9.13　风险集推导](atg_e9/17_risk.md) · [运行和短窗预检](atg_e9/19_build.md)

- [E9.14　联合校准与中心标签](atg_e9/21_joint.md) · [数据和来源](results/atg_e9_20261217/part8/README.md)

- [E9.14　价格边界与证明](atg_e9/20_price.md) · [运行和短窗预检](atg_e9/22_build.md)

- [E9.15　旁路位与符号关系](atg_e9/23_bypass.md) · [数据和来源](results/atg_e9_20261217/part9/README.md)

- [E9.16　共享预测误差和分批更新](atg_e9/25_score.md) · [数据和来源](results/atg_e9_20261217/part10/README.md)

- [E9.16　多时钟误差证明](atg_e9/24_drift.md) · [编译和预检](atg_e9/26_build.md)

- [E9.17　高密度区域的开销与收尾](atg_e9/27_close.md) · [数据和来源](results/atg_e9_20261217/part11/README.md)

- [E9　统一信息表示与视频编码（2026-12-17）](atg_e9/README.md) · [可见性与价格诊断](atg_e9/01_probe.md) · [固定路径数据](results/atg_e9_20261217/part0/README.md)

- [E85-ClassB-1　Class B 三帧验证及 CP3 微调（2026-12-16）](atg_e85/09_classb.md) · [原理](atg_e85/10_cp3.md) · [程序与交接](atg_e85/11_classb_validation.md) · [明细](results/atg_e85_classb_20261216/README.md)

- [ATG-E8.5　低复杂度跨语法概率预测（2026-12-16）](atg_e85/README.md) · [原生码率](atg_e85/04_rates.md) · [逐组消融](atg_e85/05_attribution.md) · [解码时间](atg_e85/07_time.md) · [版本与交接](atg_e85/08_delivery.md) · [数值与来源](results/atg_e85_20261216/README.md)

- [ATG-E8.4　E8.3-F 的等价解码加速（2026-12-16）](atg_e84/README.md) · [CPU 时间](atg_e84/01_time.md) · [等价证明](atg_e84/02_mechanism.md) · [筛选过程](atg_e84/03_research.md) · [构建与回退](atg_e84/04_delivery.md) · [逐次数据](results/atg_e84_20261216/README.md)

- [ATG-E8.3　接触边的频率覆盖与跨语法预测（2026-12-16）](atg_e83/README.md) · [码率与时间](atg_e83/01_summary.md) · [边界测度](atg_e83/02_model.md) · [整数校准](atg_e83/03_calibration.md) · [消融](atg_e83/04_evidence.md) · [构建与交接](atg_e83/05_delivery.md) · [数据](results/atg_e83_20261216/README.md)

- [ATG-E8.2　E8.1 原码流解码时间优化（2026-12-15）](atg_e82/README.md) · [主结果](atg_e82/01_result.md) · [热点与等价性](atg_e82/02_engine.md) · [公共初始化对照](atg_e82/03_shared.md) · [构建复核与交接](atg_e82/04_delivery.md) · [逐点计时](results/atg_e82_20261215/README.md)

- [ATG-E8.1　跨上下文预测原生编解码实现（2026-12-15）](atg_e81/README.md) · [结论](atg_e81/01_summary.md) · [模型](atg_e81/02_model.md) · [整数混合证明](atg_e81/03_integer.md) · [三帧与归档](atg_e81/04_validation.md) · [复核和交接](atg_e81/05_reproduction.md) · [明细](results/atg_e81_20261215/README.md)

- [E8　编码路径中的隐含信息与跨上下文预测（2026-12-15）](atg_e8/README.md) · [总报告](atg_e8/01_theory.md) · [机制与验证](atg_e8/06_evidence.md) · [逐点价格](atg_e8/tables/points.csv) · [候选方法](atg_e8/07_candidates.md)

- [E7-A1　变换系数编码的预测信息选择与联合表示（2026-12-15）](atg_e7_a1/README.md) · [总报告](atg_e7_a1/01_theory.md) · [动态选择与表示](atg_e7_a1/02_dynamic.md) · [核对结果](atg_e7_a1/07_checks.md) · [候选方案](atg_e7_a1/09_candidates.md)

- [E6-A1　变换系数的无损表示与有限预测记忆（2026-12-15）](atg_e6_a1/README.md) · [总报告](atg_e6_a1/01_theory.md) · [显著性图极限](atg_e6_a1/04_support.md) · [数学与离线核对](atg_e6_a1/05_checks.md) · [候选算法](atg_e6_a1/07_candidates.md)

- [ATG 第五阶段　可逐级遗忘的信息表示（2026-12-15）](atg_e5/README.md) · [总报告](atg_e5/01_theory.md) · [数学证明](atg_e5/02_proofs.md) · [形式化与数值核验](atg_e5/06_verification.md) · [31 个视频编码候选方向](atg_e5/video_research_directions.md)

- [ATG-E4 跨上下文历史与有限状态（更新于 2026-12-15）](ATG_E4_Theory_20261214.md) · [HHI 双位置短测](ATG_E4_HHI_20261214.md) · [终止区间选择](ATG_E42_Terminal_20261214.md) · [两套方案的逐点与分组数据](results/atg_e4_20261214/README.md)

- [ATG-E3 从描述到重建对象的联合编码（2026-12-14）](ATG_E3_Observable_Theory_20261214.md) · [异长路径、完整视频实验和交接](ATG_E3_Video_System_20261214.md) · [独立系统的 420 个点及 HHI 等价核验](results/atg_e3_20261214/README.md)

- [ATG-E2 有限状态熵编码与跨段容量（2026-12-14）](ATG_Entropy_Theory_20261214.md) · [可逆系统、235 帧核验和交接](ATG_Entropy_System_20261214.md) · [逐流、逐子流与归因](results/atg_entropy_20261214/README.md)

- [算术张量几何与视频编码推导（2026-12-14）](ATG_Video_Coding_Theory_20261214.md) · [HIGH 符号预测、算法及交接](ATG_Sign_Coding_20261214.md) · [数学检查与未量化样本，非 RD](results/atg_sign_20261214/README.md)

- [重训练 CABAC 新基线、四组短码流与低延迟 P 解码复核（2026-12-11）](TS_Predictor_Retrained_CABAC_Anchor_20261211.md) · [逐 POC 与指纹](results/retrained_cabac_anchor_20261211.json)
- [RE3 十组 CE、三组部分 B 及既有七组 B 更新（2026-12-09）](TS_Predictor_RE3_Results_20261209.md) · [逐点、逐 QP、补点转实测与复算](results/re3_20261209/README.md)
- [TS-RE3：最新完整CE复核、源码预算与10 CE＋3 B（2026-12-08）](TS_Predictor_RE3_Analysis_and_Plan_20261208.md) · [冻结执行表、18个旧B缺点及独立审计](results/ts_re3_design/README.md)
- [修复版 RE1、RE2 完整 CE 与七组 Class B/BCE（2026-12-08）](TS_Predictor_RE1_RE2_Results_20261208.md) · [逐点、逐 QP、补点清单与遮点回查](results/re1_re2_20261208/README.md)
- [TS-RE2：当前收益、源码计算量与下一轮10 CE＋3 B（2026-12-04）](TS_Predictor_RE2_Analysis_and_Plan_20261204.md) · [冻结清单、直接对照与独立复算](results/ts_re2_design/README.md)
- [TS-RE1 首批十组 LB CE 结果与方法间比较（2026-12-04）](TS_Predictor_RE1_First_Results_20261204.md) · [逐点、逐序列、逐 QP 与回传校验](results/ts_re1_20261204/README.md)
- [修复版 LB Class B 首批结果与 QP22 补点分析（2026-12-04）](TS_Predictor_Bugfix_LB_B_20261204.md) · [逐序列、单 QP、补点及三点检查](results/bugfix_b_20261204/README.md)
- [TS-RE1：132方法盘点、历史停止决策与下一轮20 CE＋2 B](TS_Predictor_RE1_Inventory_and_Plan_20261203.md) · [冻结执行表与132方法状态](results/ts_re1_design/README.md)

- [当前修复版：收益机制与复杂度联合判断（2026-12-03数据）](TS_Predictor_Current_Gains_Complexity_20261203.md) · [直接对照、同节点计时与缺点情景](results/current_assessment_20261203/README.md)

- [原 20 组 LB CE 终版与新 10 组首次回传（2026-12-03）](TS_Predictor_Bugfix20_Next10_Results_20261203.md) · [逐点、逐 QP 及方法间配对](results/bugfix_20261203/README.md)
- [下一批10组CE＋2组B：冻结名单、双目标与脚本交接（2026-12-02）](TS_Predictor_Next10CE_2B_20261202.md) · [方法清单](results/bugfix_next10ce_2b_20261202/catalog.csv)

- [给脚本窗口的实验需求模板](Codec_Experiment_Script_Handoff.md) · [编译、批量提交、续跑、收表与回传规范](../../scripts/README_批量测试规范.md)
- [修复版 Current 第二批 LB CE 分析（454 点、12 组完整，2026-12-02 18:38）](TS_Predictor_Bugfix20_Second_20261202.md) · [逐序列、逐 QP 及方法间直接比较](results/bugfix20_lb_ce_20261202_1838/README.md)
- [修复前后联合分析：方法有效性、未完成预测与双目标测试顺序](TS_Predictor_Two_Anchor_Robustness_20261202.md) · [配对数据、预测情景与复现脚本](results/two_anchor_20261202/README.md)
- [修复版 Current 的首批 LB CE 结果分析（2026-12-02）](TS_Predictor_Bugfix20_Partial_20261202.md) · [逐点、逐序列与逐 QP 数值](results/bugfix20_lb_ce/README.md)
- [修复版 Current 的 20 组非专家 LB CE 复测清单、选择依据与提交验收](TS_Predictor_Bugfix20_LB_CE.md) · [离线编译与提交](../../scripts/bugfix20/README.md) · [服务器结果汇总](../../scripts/bugfix20/README.md#汇总当前结果)
- [修复版 Current 的后续实验分支、源码差异与短码流验收](TS_Predictor_Fixed_Anchor_20261201.md)
- [实验结果台账（仅数据与 BD-rate）](TS_Predictor_Results_Ledger.md)
- [逐序列 / 逐 QP 明细与可筛选 CSV](results/README.md)
- [R13 / R14 / R3 / R6 QP 分析汇总（2026-10-24）](TS_Predictor_Results_Ledger.md#qp-analysis) · [分量与逐序列 CSV](results/qp_bdrate.csv) · [类别汇总 CSV](results/qp_group_summary.csv)
- [R9 逐序列 / 逐 QP 结果（仅汇总）](results/r9.md)
- [R10-1～6 CE 及 R10-3 完整 B 明细（仅记录）](results/r10.md)
- [R11 八组 CE 及 R11-2 部分 B 明细（仅汇总）](results/r11.md)
- [R12 十二组 CE 与七组部分 B 明细（仅汇总）](results/r12.md)
- [R13 两组 CE 结果分析（2026-10-23）](TS_Predictor_R13_LB_CE_Results_20261023.md)
- [R13-2 异常点诊断：Johnny 27/32/37、KristenAndSara 32](TS_Predictor_R13_Anomaly_Diagnosis_20261024.md) · [日志审计与本地短测派生数据](results/r13_diagnosis_20261024/README.md)
- [R13 异常后续分析指导：首次搜索分叉、Y→UV与滤波分离](TS_Predictor_R13_Anomaly_Followup_Guide_20261024.md)（基于6784c2b；仅指导，未追加运行）
- [R13 码流解码续查：首个保留划分、CCCM传播与滤波拆分](TS_Predictor_R13_Decoder_Followup_20261024.md) · [只读诊断派生数据](results/r13_followup_20261024/README.md)
- [Johnny QP32 POC16：2.762482 bit 的逐 predictor、remapping 与 CABAC 核对](TS_Predictor_R13_Pred_Rate_Trace_20261025.md)
- [典型反例 CE01：Johnny32 POC16 8×32低幅值评分误判](counterexamples/CE01_Johnny32_POC16_8x32.md)
- [后续设计：固定等权编码的RDOQ后评分审计＋历史众数候选](TS_Predictor_PostRDOQ_Score_Audit_History_Mode_Design.md)（TS-SCORE-AUDIT-HMODE-v1；设计，未接入编码器）
- [双码流审计解码器要求：R13-1／R13-2对称比较、只读回放与交付](TS_Predictor_Dual_Stream_Decoder_Audit_Requirements.md)（R13-DUAL-DECODE-AUDIT-v1；保留原需求状态，当前实现见下一项）
- [双码流审计解码器impl2：统计修复、码流整理与运行命令](TS_Predictor_Dual_Decoder_Audit_Implementation.md) · [schema 2与完整性/加权口径](TS_Predictor_Dual_Decoder_Audit_Schema.md)
- [impl2统计与交付验收](results/r13_dual_decoder_audit_impl2_20261025/README.md) · [impl1历史验收与96条复制清单](results/r13_dual_decoder_audit_20261025/README.md)
- [R13真实码流与解码器Git交付（用户本次例外授权）](../../deliveries/r13_decode_audit_impl2/README.md) · [远端重新下载验收](results/r13_dual_decoder_audit_impl2_20261025/remote_delivery.json)
- [全序列TS数据集与代价敏感训练：96流全量导出、内容留出、小树与状态更新](TS_Predictor_Full_Corpus_Training_Design.md)（TS-CORPUS-TRAIN-v1；参考代码会话交付，原生接入待验收，未训练真实数据）
- [61组规则与状态转移本地测试设计](TS_Predictor_Rule_Lab_Design.md) · [Git源码、96流运行与结果回传说明](../../scripts/ts_rule_lab/README.md)
- [61组规则全量结果：96流/754,151个TU，相对EQ的新增空间Weak](TS_Predictor_Rule_Lab_Results_20261026.md) · [全部表格、原生核验及资源记录](results/ts_rule_lab_20261026/README.md)（仅条件TSRC rate，非BD-rate）
- [后续设计：双值／短区间可逆映射与评分分离验证](TS_Predictor_Mapping_and_Score_Next_Design.md)（TS-MAPPING-SCORE-NEXT-v1；纯数学核对，尚无新回放收益）
- [静态评分逐级多目标映射：原21组冻结要求](TS_Predictor_Greedy_MultiMapping_Experiment_Requirements.md) · [R15连续1～18实现、既有3对照及宏](TS_Predictor_R15_Implementation.md) · [R15数学/原生/双来源短前缀验收](TS_Predictor_R15_Validation.md)（只读条件回放；全96流及闭环收益未测）
- [R13 逐序列 / 逐 QP 数据（仅结果）](results/r13.md)
- [R14 早期部分结果与状态机制分析（历史快照）](TS_Predictor_R14_Partial_Analysis_20261024.md)
- [R14 更新结果：14组完整CE、2的正确部分结果及QP分析](results/r14.md)
- [R14 当前CE多维分析：动态增量、初态、QP、分量与稳定性](TS_Predictor_R14_LB_CE_Analysis_20261024.md) · [配对与分布派生表](results/r14_analysis_20261024/README.md)
- [统一实验记录（过程、分析与决策）](TS_Predictor_Experiment_Log.md)
- [R9 实现、宏与运行命令](TS_Predictor_R9_Implementation.md)
- [R9 验收记录](TS_Predictor_R9_Validation.md)
- [R11 八组实现、宏与分阶段运行](TS_Predictor_R11_Implementation.md)
- [R12 十二组实现与首批六组运行](TS_Predictor_R12_Implementation.md)
- [R12 局部语法与量化验收记录](TS_Predictor_R12_Validation.md)
- [R12 等价复杂度优化与回归验证](TS_Predictor_R12_Exact_Optimization.md)
- [R3 / R6 等价复杂度优化、统计开关与局部计时](TS_Predictor_R3_R6_Exact_Optimization.md)
- [当前所有实验统计默认关闭：开关、脚本与续跑](TS_Predictor_Statistics_Defaults.md)
- [R13 KeepHit：统一 / 空间加权两组冻结设计](TS_Predictor_R13_Experiment_Design.md)
- [R13 实现、宏、默认关闭的观察与运行命令](TS_Predictor_R13_Implementation.md)
- [R14 v3：方向驱动的单／双状态，12组动态＋3组固定对照](TS_Predictor_R14_Experiment_Design.md)
- [R14 本地源码接入设计、同步/回滚和阶段A/B条件](TS_Predictor_R14_Engineering_Plan.md)
- [R14 实现、连续1～15编号与旧号对照、默认关闭观察及非视频验收](TS_Predictor_R14_Implementation.md)
- [R14 独立设计参考](reference/ts_r14_design_reference.py) · [纯函数检查记录，非编解码验收](reference/TS_R14_Design_Validation_20261023.md)
- [KeepHit 评分原始推导与工程指导](TS_Predictor_KeepHit_Score_Experiment_Guide.md)
- [R3 / R6 后续等价复杂度建议（与 R13 分开）](../external_inputs/R3_R6_Remaining_Complexity_Review.md)
- [脚本使用说明](../../scripts/README_TS_PRED.md)
- [外部分析和实验要求收件目录](../external_inputs/README.md)

## 按实验轮次查找

| 阶段 | 设计 / 实现 | 验证 / 结果 |
|---|---|---|
| 初始统计 | [实验设计](TS_Adaptive_Predictor_Experiment_Design.md) | [CE 结果](TS_Adaptive_Predictor_CE_Results.md) |
| 固定 predictor | [编码实验](TS_Fixed_Predictor_Coding_Experiment.md)、[目标与后续设计](TS_Fixed_Predictor_Target_Analysis_and_Next_Experiment.md) | [LB CE](TS_Fixed_Predictor_LB_CE_Results.md)、[LB BCE / RA CD](TS_Fixed_Predictor_LB_BCE_RA_CD_Results.md) |
| 条件 / 历史选择 | [设计](TS_Conditional_Predictor_Experiment_Design.md)、[实现](TS_Conditional_Predictor_Implementation.md) | [验证](TS_Conditional_Predictor_Validation.md)、[初步结果](TS_Conditional_Predictor_Preliminary_Results_20260918.md) |
| R2 | [前期方案](TS_Predictor_Revision2_Design.md)、[协议](TS_Predictor_R2_Experiment_Protocol.md)、[实现](TS_Predictor_R2_Implementation.md) | [验证](TS_Predictor_R2_Validation.md)、[CE 结果](TS_Predictor_R2_LB_CE_Results_20260919.md) |
| R3 | [设计](TS_Predictor_R3_Experiment_Design.md)、[实现](TS_Predictor_R3_Implementation.md) | [验证](TS_Predictor_R3_Validation.md)、[CE 结果](TS_Predictor_R3_LB_CE_Results_20260920.md)、[R3 B / R4 结果](TS_Predictor_R3B_R4_Results_20260921.md)、[已有 LB/AI/RA 的 QP 分析](results/r3.md) |
| R4 | [设计](TS_Predictor_R4_Experiment_Design.md)、[非消融扩展](TS_Predictor_R4_NonAblation_Extension.md)、[实现](TS_Predictor_R4_Implementation.md) | [验证](TS_Predictor_R4_Validation.md)、[结果](TS_Predictor_R3B_R4_Results_20260921.md) |
| R5 | [设计](TS_Predictor_R5_Experiment_Design.md)、[实现](TS_Predictor_R5_Implementation.md) | [验证](TS_Predictor_R5_Validation.md)、[CE 结果](TS_Predictor_R5_LB_CE_Results_20260923.md) |
| R6 | [设计](TS_Predictor_R6_Experiment_Design.md)、[实现](TS_Predictor_R6_Implementation.md)、[后续计划](TS_Predictor_Post_R6_Plan_20260924.md) | [验证](TS_Predictor_R6_Validation.md)、[CE 结果](TS_Predictor_R6_LB_CE_Results_20260924.md)、[逐点与 QP 分析](results/r6.md) |
| R7 / rate estimator | [实验编号](TS_Predictor_R7_Experiment_Design.md)、[评分研究与实现](TS_Predictor_Rate_Estimator_Study.md) | [shadow 结果](TS_Predictor_Rate_Shadow_Results_20260924.md)、[R7→R8 依据](TS_Predictor_R7_Evidence_for_R8.md) |
| R8 | [总设计](TS_Predictor_R8_Experiment_Design.md)、[首八组](TS_Predictor_R8_First8_Design.md)、[初版实现](TS_Predictor_R8_Implementation.md)、[全部24组实现](TS_Predictor_R8_All24_Implementation.md) | [初版验证](TS_Predictor_R8_Validation.md)、[首七组结果](TS_Predictor_R8_First7_Results_20260926.md) |
| R9 | [用户原始计划](../external_inputs/R9_Experiment_Plan.md)、[实施说明](TS_Predictor_R9_Implementation.md) | [验收记录](TS_Predictor_R9_Validation.md)、[结果台账](TS_Predictor_Results_Ledger.md)、[逐序列/逐QP明细（仅汇总）](results/r9.md) |
| R10 | [用户原始计划](../external_inputs/R10_Experiment_Plan.md)、[实现与运行](TS_Predictor_R10_Implementation.md) | [验收记录](TS_Predictor_R10_Validation.md)、[1～6 CE及3的完整B明细](results/r10.md)；7未登记 |
| R11 | [用户原始计划](../external_inputs/R11_Experiment_Plan.md)、[八组实现与运行](TS_Predictor_R11_Implementation.md) | [验收记录](TS_Predictor_R11_Validation.md)、[八组LB CE及2的部分B明细](results/r11.md)、[结果台账](TS_Predictor_Results_Ledger.md)；RA/AI未登记 |
| R12 | [最新原始计划](../external_inputs/R12_Experiment_Plan.md)、[十二组实现与运行](TS_Predictor_R12_Implementation.md) | [局部验收](TS_Predictor_R12_Validation.md)、[十二组CE/七组部分B明细](results/r12.md)、[结果台账](TS_Predictor_Results_Ledger.md)；无完整B/BCE，RA/AI未登记 |
| R13 | [KeepHit评分指导](TS_Predictor_KeepHit_Score_Experiment_Guide.md)、[两组冻结设计](TS_Predictor_R13_Experiment_Design.md)、[实现与验证](TS_Predictor_R13_Implementation.md) | [两组完整 CE 分析](TS_Predictor_R13_LB_CE_Results_20261023.md)、[修复前 B 与 CE 的逐点明细](results/r13.md)。R13-1 完整 BCE 为 −0.051269%，R13-2 的 8/12 子集为 −0.047465% |
| R14 | [v3：12组动态＋3组固定对照，NONE／PAIR2](TS_Predictor_R14_Experiment_Design.md)、[本地源码接入与分阶段计划](TS_Predictor_R14_Engineering_Plan.md)、[连续1～15及旧号对照](TS_Predictor_R14_Implementation.md) | [当前CE多维分析](TS_Predictor_R14_LB_CE_Analysis_20261024.md)、[整体及QP明细](results/r14.md)、[早期部分结果分析（历史）](TS_Predictor_R14_Partial_Analysis_20261024.md)；412实测/8缺失，除2外14组完整；2正确部分结果纳入；10最佳但未稳定优于R3/R6，无服务器状态计数 |
| R15 | [18组多目标映射与3个既有对照](TS_Predictor_R15_Implementation.md)、[真实RDOQ/Writer/Reader接入](TS_Predictor_R15_Codec_Implementation.md)、[编码命令](../../scripts/README_ts_r15_codec.md) | [离线审计验收](TS_Predictor_R15_Validation.md)、[真实库局部验收](TS_Predictor_R15_Codec_Validation.md)、[2、3、14、17 的修复前 LB CE 及逐点明细](results/r15.md) |

跨轮分析：[固定/条件/R2 多维复核](TS_Predictor_Cross_Round_Analysis_20260919.md)。

## 放置约定

- 新的项目设计、实施记录、验收和分析继续放本目录；维护实验记录及上方索引。收到新结果时同步更新独立结果台账，不在结果台账中加入分析。
- 外部原稿放旁边的 `external_inputs/`，本地核验或实施说明另写，不修改外部原稿的结论。
- 结果工作簿和日志继续放 `experiments/` / `runs/`，不放进文档目录。
- 所有运行命令默认从仓库根目录执行，不能在本目录直接照抄相对路径命令。
