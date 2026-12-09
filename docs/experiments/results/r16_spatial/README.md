# R16 本地结果与恢复入口

[研究报告](../../TS_Predictor_R16_20261208.md)记录假设、控制变量、实现、结论和脚本交接。[冻结目录](catalog.json)列出有限批次、源码提交、实际编解码程序指纹与测试用途。[参考身份](baseline.json)保留父工作树和独立修复参考的快照。

| 数据 | 可核查内容 |
|---|---|
| [18:24 新到 RE1 完整 CE](re1_received_ce/ce_overview.csv) · [R8-17 七序列](re1_received_ce/leader_sequences.csv) · [原件和执行指纹](re1_received_ce/identity.json) | 重新验收的独立站点批次，20 组 560 点。相对同一修复版 Current 的当前最低均值 |
| [60 个方法的双端计时](ce_complexity/groups.csv) · [420 条逐序列复杂度与分量曲线](ce_complexity/sequences.csv) | 时间由同一组正式工作点的原始秒数求比，每个参考点的 RD 与时间均与修复归档相等 |
| [60 个完整方法](re1_received_ce/complete_ce_60.csv) · [两种父方法的工作点组合](re1_halves/groups.csv) · [逐序列](re1_halves/sequences.csv) · [逐 QP](re1_halves/qp_bdrate.csv) · [逐点父程序计时](re1_halves/parent_times.csv) | 1,680 个站点实测点的固定版本排名；两种预定组合来自父程序的完整已编码曲线 |
| [R16-12 独立九帧曲线](independent_pps9/sequence_bdrate.csv) · [直接比较 R8-17](pps12_vs_parents_short/sequences.csv) · [原生遍界与 PPS](fixedq_independent_pps9/per_stream.csv) · [两种局部选择的真实符号代价](parent_costs_independent/per_sequence.csv) | RaceHorsesC、Johnny 各 QP22/27/32/37 |
| [R16-13 独立九帧](independent_sparse9/sequence_bdrate.csv) · [逐点逐图一致性](independent_sparse9/paired_picture_identity.csv) · [真实系数与 Lean](independent_sparse_verification.json) | RaceHorsesC 与 Johnny 各四点，两父规则逐图比特、重建及码流身份；1,431 个独立观测状态 |
| [16 种四点父分配](parent_masks/uniform.csv) · [留一与事后下界](parent_masks/groups.csv) · [D 开发点迁移](mask_dev3/sequences.csv) | 56 个已编码父点，分别报告设计集、按序列留一和跨素材验证 |
| [同一工作点的双父支配筛选](dominance_ce/groups.csv) · [逐点率与三分量质量差](dominance_ce/points.csv) · [开发点检查](dominance_dev3/groups.csv) | 允许整段重编两个父方法、先按零信令开销估计，列出双编码的时间 |
| [相邻 CG 策略的机会](group_parents_dev/per_sequence.csv) · [保留历史的可达界](group_memory_dev/per_sequence.csv) · [九帧条件界](group_memory_independent/per_sequence.csv) | 原生逐 CG 顺序、全部变秩位置的真实 Q15 CF2/CF10 差分、Lean 因果模型和回放 |
| [组内已解码系数的秩反馈](within_group_dev/per_sequence.csv) · [可执行状态检查](within_group_dev/identity.json) | 从本组第一次观测分歧之后才可选择，实际固定系数费用及条件下界 |
| [精确二候选求值](binary_verification.json) | 16 项 Lean 性质、1,773 个真实状态和 230,400 个合成状态；C++ 两父决策、原生价格查询数和边界条件 |
| [R16-14 两边 PPS 与 TS-RDOQ](pps_r8_dev_verification.json) · [v9/v10 原生实流与量化试算](binary_pps_dev.json) · [两个方向的交叉解码](pair_exact3/equivalence.json) | 768 次实际有序量化候选差分，八个三帧快慢程序点保持流字节和重建 |
| [R16-13 稠密与稀疏、真实 TS-RDOQ 差分](minimax_sparse_verification.json) · [v8 发布兼容性](compat_v8.json) · [v9 模式开关矩阵](switches_v9.json) · [v9 共用语法验证](verification_v9.json) | 本地构建、开关和模型核验；按配置提供源程序与码流指纹 |
| [非零位置分支比较](parent_costs_dev/per_sequence.csv) · [按分量及实际遍界](parent_costs_dev/strata.csv) | 控制流为实编 R8-17，冻结最终量化值和组入口代价，对照稠密分支中 R8-11 与 R8-17 的不同作用 |
| [R8-17 同条件开发编码](incumbent3/sequence_bdrate.csv) · [逐点](incumbent3/rd_points.csv) · [真实状态和 Lean 分数](minimax_verification.json) | 两条开发序列三帧，每条四个新 R8-17 点。局部最小最大遗憾、幅度还原与 1,115 个 Rice 边界的独立核验 |
| [设计集描述](corpus_evidence.csv) · [第一轮](screen.csv) · [第二轮](rank2_screen.csv) | 旧 R13-1 已核验系数的设计与留出数据、幅度分布、单位 bin 代理、正负结果、来源 SHA256 |
| [逐点](prefix3/rd_points.csv) · [逐序列](prefix3/sequence_bdrate.csv) · [逐 QP](prefix3/qp_bdrate.csv) · [均值与直接比较](prefix3/group_summary.csv) | BasketballPass、BQSquare 的三帧开发前缀，Current、七个 R16 方法、历史 R8-16 同条件复测，共 72 个点 |
| [独立逐点](transfer3/rd_points.csv) · [逐序列](transfer3/sequence_bdrate.csv) · [逐 QP](transfer3/qp_bdrate.csv) | BasketballDrill、KristenAndSara 三帧，独立检查已冻结的中值规则，共 16 个点 |
| [迁移分量消融](transfer_components3/sequence_bdrate.csv) · [逐点](transfer_components3/rd_points.csv) · [逐 QP](transfer_components3/qp_bdrate.csv) | 同两条独立序列，16 个新增三帧测点，分别只在 Y 或只在 U/V 上使能 |
| [额外幅度同状态评分](level_audit.csv) · [应用实验](extra3/sequence_bdrate.csv) · [逐点](extra3/rd_points.csv) | 两种基础映射、四 QP。实际应用多一个 TS-RDOQ 候选后与各自基础映射逐条比较 |
| [开发集原生 CABAC 重放](fixedq_prefix/per_stream.csv) · [开发分量与 CU 类型](fixedq_prefix/components.csv) · [迁移集原生重放](fixedq_transfer/per_stream.csv) · [迁移分量与 CU 类型](fixedq_transfer/components.csv) | 实际选定 q 与 TU 入口上下文下的四种映射开销，逐 bin 对照原生，码流和日志指纹可追溯。单位为估计比特或 1/32768 比特 |
| [逐 TU 两者取优与旁路标志成本](fixedq_oracle_prefix.csv) · [九种模式验证](verification_cu.json) | 四条短样本的事后估计下界；含帧间、帧内、IBC、调色板作用域的 Lean 与原生验证 |
| [开发集按 CU 类型编码](dev_cu3/sequence_bdrate.csv) · [16 条门控码流的原生 CABAC 验证](fixedq_dev_cu3/per_stream.csv) · [IBC 互补门控证明与原生验证](verification_ibc.json) | 8/9 号真实短帧效果、原生末态，以及 10/11 号的 32 项定理审计 |
| [迁移集按 CU 类型编码](transfer_cu3/sequence_bdrate.csv) · [实际原生重放](fixedq_transfer_cu3/per_stream.csv) · [开发集 IBC 互补对照](dev_ibc3/sequence_bdrate.csv) · [固定 QP 二因素差](dev_ibc3/factorial_qp.csv) | 8/9 号独立素材的验证及 10/11 号开发集编解码、直接配对和交互量 |
| [独立 IBC 互补对照](transfer_ibc3/sequence_bdrate.csv) · [二因素逐 QP 差](transfer_ibc3/factorial_qp.csv) · [实际 CABAC 重放](fixedq_transfer_ibc3/per_stream.csv) | BasketballDrill 和 KristenAndSara 16 条三帧码流，2,709 个 TS TU |
| [v5](compat_v5.json) · [v6](compat_v6.json) · [v7 发布版与总开关兼容性](compat_v7.json) · [带外配置错配的对照](profile_compatibility.json) | 匹配配置的相同码流与重建，以及错配时两个方向的逐图 MD5 差异 |
| [PPS 门控开发集](dev_pps3/sequence_bdrate.csv) · [逐点](dev_pps3/rd_points.csv) · [真实 PPS 与 CABAC 重放](fixedq_dev_pps3/per_stream.csv) · [33 个性质与原生差分](verification_pps.json) | 12 号门控使用已传输的初始 QP，报告已选 TU 的实际 PPS 值及按工作点配对的码流 |
| [稀疏反事实代价](sparse_cost.csv) · [R16-13 四臂直接比较](sparse_minimax3/sequence_bdrate.csv) · [同 QP 二因素差](sparse_minimax3/factorial_qp.csv) | 稀疏轴向 min/max 与稠密总价/minimax；数据包含四种组合、共同 Current 和全部公开负结果 |
| [完整 RaceHorses 三种实编对照](pps_r8_race150/sequence_bdrate.csv) · [逐点](pps_r8_race150/rd_points.csv) · [前缀](pps_r8_race150/windows/curves.csv) · [逐图分歧](pps_r8_race150/picture_differences/per_point.csv) · [门控遍界](pps_r8_full_verification.json) | R16-14、纯 R8-17、修复版 Current，各四个独立 150 帧点 |
| [R16-12 完整父流对两套新实编](pps12_vs_parents_full/sequences.csv) · [四个来源](pps12_vs_parents_full/selected.csv) · [R8-17 真实秩价格](parent_costs_race150/per_sequence.csv) · [非末组出口](quant_budget_chosen_race150/per_sequence.csv) · [严格支配](dominance_race150/groups.csv) | 各个机制保持自己的比较父方法，计时注明所选程序 |
| [整段父选择](group_parents_race150/per_sequence.csv) · [保留最近非等价组](group_memory_race150/per_sequence.csv) · [组内秩](within_group_race150/per_sequence.csv) · [单 QP 策略迁移](mask_race150/groups.csv) · [等价计算验证](binary_pps_full.json) | 完整 RaceHorses 的 R8-17 与门控原生观测，覆盖 150 帧四 QP |
| [正式 CE 输入清单](ce_preflight.csv) | 独立完成 7 条序列、28 个点的本地预检 |
| [RaceHorses 150 帧四点](lb150/sequence_bdrate.csv) · [逐点](lb150/rd_points.csv) · [逐 QP](lb150/qp_bdrate.csv) · [参考核验](lb150/archive_check.csv) · [前缀](lb150/windows/curves.csv) · [原生重放](fixedq_lb150/per_stream.csv) | 独立完整 INI 长度，配对的八条码流，参考四点与修复归档一致 |
| [完整两序列原生编码](formal_summary.csv) · [BlowingBubbles 250 帧](bubbles250/sequence_bdrate.csv) · [各工作点的前缀](bubbles250/windows/curves.csv) · [实测结果图](median_bdrate.png) | 两条独立 D 序列，共 3,200 个图像，八个 Current 元组均与修复归档相等 |
| [四点的高低 PPS 组合](working_point_halves.csv) · [实际跨配置读回](pps_equivalence.csv) · [GOP16 非零偏移与 VLC](gop16_pps.json) | 区分原生门控重编、被选完整父流和不同 GOP 配置 |
| [冻结程序复编](pair_rebuild.json) · [复算入口](../../../../scripts/ts_r16/rebuild_pair.py) | 从原生产提交还原有变更的翻译单元，重链程序与冻结的编解码器逐字节一致。私有探针更新后的分支另做两个 PPS 分支的实编和交叉解码 |
| [同号与无条件提升](sparse_sign_dev/per_sequence.csv) · [逐点逐分量](sparse_sign_dev/strata.csv) · [原生符号、价格及定理](sparse_sign_dev/identity.json) | 独立核对常规路径当前系数和唯一直接邻居的符号，覆盖两个开发序列 |
| [TS-RDOQ 非末组计数](quant_budget_dev/per_sequence.csv) · [量化器逐点](quant_budget_dev/per_point.csv) · [归档身份与定理](quant_budget_dev/identity.json) | 两个开发序列 QP22/37 的原生量化试算，4,397,484 个非末组出口 |
| [利用剩余位置的组内 cutoff](suffix_cut_dev/per_sequence.csv) · [分 QP](suffix_cut_dev/per_point.csv) · [原生边界与定理](suffix_cut_dev/identity.json) | 旧估价 ≥8 的父码流位置；给出对任意显著后缀都必为 CF2 的充要判定和原生覆盖 |
| [组内 cutoff 2 核验](cf2_state_dev/per_sequence.csv) · [逐点与非零触发](cf2_state_dev/per_point.csv) · [真实 reader 与 Lean](cf2_state_dev/identity.json) | 两种父语法的四 QP、两条开发素材，9,238 组和 147,808 个语法位置 |
| [整段旁路判据](cf2_state_race150/per_point.csv) · [整段 CF10 判据](suffix_cut_race150/per_point.csv) | 独立 RaceHorses 150 帧四 QP 的两种原父流，逐组对应真实 reader，覆盖 731,536 个位置 |
| [CF2 量化四臂开发实编](dev_cf2_3/sequence_bdrate.csv) · [逐 QP 原始数据](dev_cf2_3/rd_points.csv) · [同 QP 二因素差](dev_cf2_3/factorial_qp.csv) · [实际修正流](cf2_changed_dev/per_point.csv) · [跨版本解码](cf2_cross_dev.json) | 两种父映射分别打开和关闭相同的估价修正，两个序列各三帧 |
| [CF2 双侧价格的全部命中](cf2_trial_prices/per_component.csv) · [两侧原生代价及 Lean](cf2_trial_prices/identity.json) | 两条开发片段、两种修正配置的 QP22 全部试算，另有 2,526 个真实分层样本逐位重算 |
| [帧间独立分量的成对试算](cf2_owner_dev/per_component.csv) · [原生价格与回放](cf2_owner_dev/identity.json) · [四臂逐图首个差异](cf2_onset_dev/first_difference.csv) | BasketballPass QP27、BQSquare QP37 合计 49,822 次合格帧间试算，比较后提交原 R8-17；四臂完整开发点另按 POC 对齐 |
| [早期 CF10/CF2 的原生双侧选优](suffix_trial_prices/per_component.csv) · [开发的生产前缀与扣费差分](suffix_native_dev/identity.json) · [完整 RaceHorses 的生产前缀](suffix_native_race150/identity.json) | 四条 QP22 开发观察轨迹，分别为两种父预测的两条素材；真实开发和全长组状态逐位核验 |
| [早期修正逐序列](dev_suffix_cf2_3/sequence_bdrate.csv) · [工作点](dev_suffix_cf2_3/rd_points.csv) · [双向读回](suffix_cross_dev.json) · [实际早期掩码](suffix_native_changed/per_point.csv) | 两个原父与两项独立早期估价修正，三帧、32 个实测点、96 幅交叉解码 |
| [Lean 独立进程复检](lean_20261209.json) | 当前 19 个模块的源文件指纹、独立退出码和组合调用异常 |
| [四位小数的数值敏感度](precision/formal_perturbed_means.csv) · [真实未舍入积分](precision/native_curves.csv) · [来源](precision/identity.json) | 构造扰动仅检验报表记录精度；D 类由真实逐图比特与十六进制 PSNR 另算 |
| [原实现与等价快算的完整 RaceHorses](pair_exact_race150/sequence_bdrate.csv) · [逐点](pair_exact_race150/rd_points.csv) · [双向读回](pair_exact_race150/equivalence.json) | 四条 150 帧码流与父程序字节相同，记录两种程序各自的 CPU 时间 |
| [秩条件价格的开发覆盖](rank_cut_dev/per_sequence.csv) · [完整 RaceHorses](rank_cut_race150/per_sequence.csv) · [价格、选优及复核](rank_cut_race150/identity.json) | 仅在原估价 ≥8、仅用剩余长度仍无法保证 CF2 时统计新增位置，低秩可实际走 CF10 |
| [Rice 商置换开发](rice_tail_dev/per_sequence.csv) · [独立九帧](rice_tail_independent/per_sequence.csv) · [完整 RaceHorses](rice_tail_race150/per_sequence.csv) | 原生解码 EP 事件、编码器的精确分数比特和 Lean 的双向余值及状态核验 |
| [五种 Rice 码字的开发集](rice_codes_dev/per_sequence.csv) · [九帧独立片段](rice_codes_independent/per_sequence.csv) · [完整段](rice_codes_race150/per_sequence.csv) | 已发余值、截断 Rice 的原生打包和解包、Lean 逐码字核验、分量和遍界分项 |
| [早期五个模式验证](verification.json) · [七模式预算验证](verification_budget.json) · [含额外候选的最终验证](verification_full.json) | Lean 版本和使用的公理、编译开关矩阵、逐模式原生重放和组预算、真实量化候选、交叉解码与复编码指纹 |

原始日志、码流和完成标记在本工作树 `runs/ts_amp/`。每个逐点表中的 `result` 为相对此目录的文件名前缀，指定 `.encode.log`、`.decode.log`、`.bin` 和 `.done.json` 即可定位。每个阶段的 `sources.json` 给出输入文件、两份配置和两个程序的内容指纹。逐点表另给码流、双端日志指纹、时间、峰值虚拟内存以及纳入计算的图像数。

同一方法与 Current 的全曲线比较按 `anchor=current` 筛选。其他 `anchor` 行是重新计算的直接配对结果。表中比率为百分数，100 为等时；BD-Rate 为百分数，负数为改善。所有逐 QP 替换值保留自己的公共质量区间。每个汇总文件都可用 [results.py](../../../../scripts/ts_r16/results.py) 在新目录复算。
