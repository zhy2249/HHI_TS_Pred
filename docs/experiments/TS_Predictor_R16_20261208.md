# R16 · TS 幅度的空间支持、秩映射和闭环验证

**12 月 9 日 10:49 研究范围更新。** 按新的评价要求，三帧和九帧退出方案选择。已保存的四个 PartyScene 九帧工作点用于溯源，其余九帧待测和首 I 影子诊断暂停。后者在首次编码完成前终止，保留 `runs/ts_amp/deferred_intra_1049.patch` 和私有程序。新研究转入 [R17 的数学推导和不同区间的 32 帧实编](TS_Predictor_R17_20261209.md)。下文涉及这些未完成阶段的运行安排为此前登记。

2026-12-08。研究分支为 `codex/ts-amplitude-rd`，位于独立工作树 `/home/zhy/HHI/HHI_TS_amp_rd`。所有方法使用相同的修复版 Current 作为比较起点。R16-1 的正式实验冻结在 `15a8ec203caa6d0758acb1e451c3e61e530003db`。[数值和原始文件索引](results/r16_spatial/README.md)

## 运行检查点

2026-12-08 23:16。R8-17 在 60 个已验收完整站点 C/E 方法中均值最低，6:1:1 为 −0.132448%，编码、解码时间分别为修复版 Current 的 116.99%、109.77%。独立 D 类全长实编的 R16-1 在 RaceHorses 和 BlowingBubbles 为 +0.084120%、+0.054320%。R16-12 从真实父工作点取出的两条全长曲线为 −0.031212%、−0.111487%，八条所选流经门控解码器核验；正在独立重编 BlowingBubbles 四点和 RaceHorsesC、Johnny 的高 QP。R16-13 在独立九帧样本上对 R8-17 为 +0.021126%。R16-14 在完整 RaceHorses 实编对 Current 为 +0.079727%，对独立实编 R8-17 为 +0.011986%；按已见站点父曲线组成的七条 C/E 为 −0.167593%。[正式站点比较](results/r16_spatial/ce_complexity/groups.csv) · [整段 D 类实编](results/r16_spatial/formal_summary.csv) · [门控和父流交叉读回](results/r16_spatial/pps_equivalence.csv)

TS-RDOQ 的新阶段按真实两遍边界修正局部估价。原估价过早进入完全旁路的修正已完成开发四臂实编。在 Current 上使两序列平均退化 +0.105102%，与 R8-17 配合时直接对 R8-17 改善 −0.085052%，已启动下一阶段的独立素材安排。对另一种原估价仍为 CF10 的情况，Lean 已给出基于剩余位置数和已知前缀的充要判定。两种方法在 16 条原父流上分别核对了 500 和 569 个确定为 CF2 的位置。两类私有影子试验各重编四条三帧流，在同一实际候选序列上比较保留的量化幅度及原生 double 代价。[跨组试算](results/r16_spatial/quant_budget_dev/per_sequence.csv) · [原估价为旁路](results/r16_spatial/cf2_state_dev/per_sequence.csv) · [原估价为 CF10](results/r16_spatial/suffix_cut_dev/per_sequence.csv)

## 参考身份与实际编码路径

- 上级项目 `/home/zhy/HHI/HHI_TS_pred` 的起点为 `c7ac9afb53053f97cea80a884ef19609c63b78b7`，分支 `codex/ts-predictor-bugfix-anchor`。最近一次改变源码的提交为 `2605209416fd54ea510f2e5545be5a90ce2109da`。核验了源码、配置、批处理脚本、独立参考构建，并记录父工作树当时的未提交内容。原 `lean/` 是尚无提交的嵌套 Git 项目，本工作树使用其中已登记指纹的六个规格和构建文件作起点。[身份快照](results/r16_spatial/baseline.json) · [修复审计](TS_Predictor_Fixed_Anchor_20261201.md)
- 独立参考 `HHI_baseline_fixed_2@57cff82d05657681e6ea644447fcb8a72bef791d`。正式表为 `anchor_bugfix_20261201`，CSV SHA256 为 `416731989ceb81ff8c84307ea0f38d2e1967c5f7d6d16f2292b40a19e39bb408`。同一份 BasketballPass LB 五帧 QP27 码流与独立参考逐字节相同，SHA256 为 `65ae9c64e7eb1e0a92fbfdc86f2bb99ca6823f948a4cd66b41fcfd52fdcec35a`。独立参考与实验 Current 两个方向交叉解码的逐图三分量 MD5 均相符。最终源码另以总开关 0 全量编译，BasketballPass QP37 三帧与修复参考逐字节相同。[总关实测](results/r16_spatial/master_off.json)
- LBeu 使用 `encoder_lowdelay_nx2High.cfg` 和每序列配置。8-bit 4:2:0 输入，10-bit 内部精度，RDQ、RDQTS、TransformSkip、ChromaTransformSkip 和 DQ 开启，最大 TS 边长 32，BDPCM 配置为 0。每个码流保存 decoded-picture-hash SEI。常规 Release 使用 GCC 11.4.0，关闭链接时优化，保留当前 R36/R12 的精确加速设置。
- 研究开始时的完整 CE 最低均值是 R8-11 的 −0.131856%。运行期间上级目录收到完整 RE1 回传。我在隔离工作树复制原件，以项目验收程序重新对照 20 个正式 CE 方法、560 个点、逐方法分表、修复参考、运行模式和逐点回执。新最低均值是 R8-17 的 −0.132448%，源码 `b29a351f86569426299fc79048560d5cbddbeaa1`，模式 `r8_minimax`，公开宏 17。28 个成功回执覆盖 7,400 帧、74,000 次站点图像核验。在七条中五条改善，RaceHorsesC +0.105878%、FourPeople +0.118080%。编码与解码时间为修复版 Current 的 116.99%、109.77%。R8-11 的编码/解码为 112.53%/109.64%，三条改善。直接用 R8-11 作锚重新积分，R8-17 是 +0.000041%，两方法相对统一 Current 的均值相差 0.000592 个百分点。R8-16 七条均改善。[正式 20 组](results/r16_spatial/re1_received_ce/ce_overview.csv) · [R8-17 七序列与直接比较](results/r16_spatial/re1_received_ce/leader_sequences.csv) · [程序与原件身份](results/r16_spatial/re1_received_ce/identity.json)
- `DepQuant::quant` 在非普通残差语法上转交 `QuantRDOQ::quant`。启用 TS 专用语法和 RDQTS、BDPCM 为 NONE 时，执行 `xRateDistOptQuantTS`。候选阶段使用已经落定的前驱量化值。TU 码率估计与真正编码复用 `CABACWriter::residual_coding_subblockTS` 的幅度接口，解码端 `CABACReader::residual_coding_subblockTS` 在第三遍恢复幅度。R16 使用这三处已有分派，普通变换仍执行原有量化。[DepQuant](../../source/Lib/CommonLib/DepQuant.cpp) · [TS-RDOQ](../../source/Lib/CommonLib/QuantRDOQ.cpp) · [Writer](../../source/Lib/EncoderLib/CABACWriter.cpp) · [Reader](../../source/Lib/DecoderLib/CABACReader.cpp)

## 候选与选择依据

RE2 收件补全后，在父工作树的只读验收程序上用另存的三份回传原件重做身份核验，并逐表复算参考排名。60 个完整方法的 1,680 个 CE 测点中，R8-17 仍最低。RE1 与新排名中重复的 20 个完整方法均值逐项相等。R8-3 与 R8-1 仅在稀疏分支分别取 min 或 max，使用 R8-1 作锚时，七条平均 −0.029163%，其中两条改善。将 R8-17 与 R8-1 直接比较，七条平均 −0.042132%，其中五条改善。两种改动均偏向 C，独立贡献不能直接相加。这形成下一项可检验假设：保留 R8-17 稠密分支，仅在五邻居中恰有左、上两个非零前驱时改选较小幅度。先在原生 R8-17 真实规则生效的位置，按实际常规语法遍界比较两个幅度秩的冻结 Q15 开销；能与旧三臂比较的闭环开发素材固定为 BasketballPass 和 BQSquare，独立验证素材固定为 RaceHorsesC 和 Johnny。[核验所用源表与指纹](results/r16_spatial/catalog.json)

收到 R8-17 的完整 CE 后，另以相同冻结 v7 构建运行其两个开发序列、八个三帧点作机制对照。该模式按已有的 `TsR8Prediction.h` 和 CG 入口冻结的 Q15 分数选择幅度。独立 Lean 规格 `TSPred.R8Minimax` 模拟同一 CF10 代价、受限 Rice 长度、稀疏分支、候选集和同分次序。稠密分支固定 P0，再比较保留全部非零邻居与分别删除一个原始位置后的最大超额代价，位置重复仍计数。已证明预测在 P0 中、在这些情形的最大超额代价最小、逐位置删除等价于原生总分减该位置、15 位动态范围和 UInt32 入口开销下的总分可放入 int64。该目标刻画 R8-17 的局部规则；写码、重建及正式 CE 使用实际编解码器。[R8-17 实现](../../source/Lib/CommonLib/TsR8Prediction.h) · [Lean 规格与证明](../../lean/TSPred/Minimax.lean) · [真实解码入口回放](../../scripts/ts_r16/verify_minimax.py)

R8-17 本地八条三帧码流中，1,773 个抽样的非零常规位置覆盖 920 个稠密和 853 个稀疏状态。独立 Lean 重算 2,198 组候选总分与最大遗憾值、双向秩映射和重建幅度，均与 C++ 相符。原生 Rice 的 1,115 个截断和前缀边界也通过，故意改坏一个候选遗憾值会被拒绝。R8-17 相对 Current 在 BasketballPass 与 BQSquare 上为 +0.230047%、−0.432444%。直接用 R8-17 为锚，R16-1 为 −0.593683%、+0.137672%。两条短素材的排序不同。[逐点与直接比较](results/r16_spatial/incumbent3/sequence_bdrate.csv) · [七项已验定理、候选分数与实流指纹](results/r16_spatial/minimax_verification.json)

`L,U,D,LL,UU` 分别取左、上、左上、左二、上二位置的已重建系数绝对值。边界缺邻居取零。Current 的预测为 `H=max(L,U)`。若采用普通提升，零仍为零，等于预测的非零幅度映到 1，更小的正幅度加一，更大的幅度保持原值。逆映射把 1 还原为预测，对相应区间的其余值减一。预测为 0 或 1 时映射为恒等。

| 公开编号 | 运行名 | 进入 TS-RDOQ 的预测 | 语法估计、写入、解码使用的预测 |
|---|---|---|---|
| 0 | current | H | H |
| 1 | r16_median | M | M，M 为 L/U/D 三者中值 |
| 2 | r16_axial | A | A 为 M、min(L,LL)、min(U,UU) 中的最大值 |
| 3 | r16_rank2 | 与右栏配套 | 平时用 M。当 M≤1 且 H>2 时保留幅度 1，把 H 提升至 2，2 至 H−1 各加一 |
| 4 | r16_median_syntax | H | M |
| 5 | r16_median_quant | M | H |
| 6 | r16_median_y | Y 用 M，U/V 用 H | 与量化相同 |
| 7 | r16_median_uv | Y 用 H，U/V 用 M | 与量化相同 |
| 8 | r16_median_inter | 仅 `MODE_INTER` 的 CU 用 M | 同一 CU 门控；IBC、帧内和调色板走 H |
| 9 | r16_median_intra | 仅 `MODE_INTRA` 的 CU 用 M | 同一 CU 门控；IBC、帧间和调色板走 H |
| 10 | r16_median_ibc | 仅 `MODE_IBC` 的 CU 用 M | 同一 CU 门控 |
| 11 | r16_median_nonibc | 除 `MODE_IBC` 外的 CU 用 M | 同一 CU 门控，与 10 号互补 |
| 12 | r16_median_pps32 | 当前 PPS 的初始 QP ≥32 用 M，否则用 H | 同一 PPS 门控，使用已传输的有符号 `pps_init_qp_minus26` |
| 13 | r16_minimax_sparse_min | R8-17 稠密及默认分支，恰有左、上两非零邻居时取较小值 | 与量化共用五邻居条件、相同的秩提升和组入口 CF10 表；两端均从各自的 CABAC 状态取表 |
| 14 | r16_pps_minimax_reject | PPS 初始 QP≥32 用 R8-11，否则 R8-17 | 同一 TU 从已传输的 PPS 有符号字段选择同一父规则，共用五邻居、CF10 表和双向秩映射 |

实现用 `clamp(D,min(L,U),max(L,U))` 求 M。R16-3 的逆操作保留 0、1，把 2 还原成 H，3 至 H 各减一。纯旁路编码原幅度。BDPCM、普通变换和关闭 TS 残差语法沿用对应路径。作用域由 TU 与分量在两端确定，只有测试程序的固定配置需要带外匹配，码流内新增模式位为 0。接收方必须预先获知实验模式，跨配置的外部协商开销不在本批码流统计内。单独启用量化侧的 5 号可用原始 Current 解码器解码，4 号可用完整中值解码器解码，均作了独立实测。[C++ 决策与映射](../../source/Lib/CommonLib/ContextModelling.h) · [TU 作用域](../../source/Lib/CommonLib/ContextModelling.cpp) · [编译开关](../../source/Lib/CommonLib/TypeDef.h)

在 BQSquare 三帧 QP22 上，刻意把 Current 码流交给 M 配置、把 M 码流交给 Current 配置，两次解码均报告逐图 MD5 不匹配并返回 1。正常匹配两端的配对解码均通过。此项实测界定了零码流模式位所依赖的带外配置条件。[正反两向错配的程序与码流指纹](results/r16_spatial/profile_compatibility.json)

1. 设计集用 BQMall、FourPeople 的旧 R13-1 已核验最终系数，QP22、32。计数筛选限定宽和高均至少为 4。常规第一遍编码中，左、上邻居幅度均为零的 25,141 个非零位置有 23,145 个幅度为 1。即使同组前一非零幅度大于 1，也只有 75/1,200 个位置等于它。Current 全旁路位置共有 1,081 个。因而先检验空间支持，搁置孤立点复用上一幅度和只改旁路两条假设。[按序列计数](results/r16_spatial/corpus_evidence.csv)
2. 固定 q 时分别重算组内两遍常规预算、旁路余数及符号，统计单位 bin 数。在留出的 PartyScene QP22 上，M、A 相对 Current 分别少 5,431、4,753 个 bin。设计集 BQMall QP32 上 M 反而多 43 个。此代理使用相同的最终 q，省略公共组标志成本和算术编码概率。闭环结果另用实际码流计算。[第一轮全表](results/r16_spatial/screen.csv)
3. R16-3 检验弱支持的大幅度是否值得占用第二个秩。八个固定 q 点中，六个比 M 的 bin 数更少，两个持平。三帧四 QP 编码中它相对 M 的两序列平均 6:1:1 却为 +0.0772%。保留这项反例，筛选规则以实际编码结果为准。[第二轮全表](results/r16_spatial/rank2_screen.csv) · [方法直接比较](results/r16_spatial/prefix3/group_summary.csv)
4. R16-4/5 拆分量化候选估价与语法作用。R16-6/7 根据短样本的 U 结果追查跨分量影响。BQSquare 仅 Y 启用时，U 仍改善 2.4815%。BasketballPass 仅 U/V 启用时 6:1:1 改善 0.4223%，在 BQSquare 则退化 0.0107%。此实验能定位启用位置。究竟是哪一个 CU 决策、色度预测或时域参考传播造成某一分量变化，逐点 RD 表无法单独确定。[逐序列实测](results/r16_spatial/prefix3/sequence_bdrate.csv)

5. R16-13 的开发对照采用四个实编组合：R8-1 为稠密总价与稀疏 max，R8-3 只改为 min，R8-17 只改为稠密 minimax，13 号同时采用后两项。定参前的 R8-17 实流冻结 q 观察覆盖 76 个适用位置；BP 和 BQSquare 的四 QP 合计各多 6.05、4.37 估计比特。历史完整 CE 中原始稠密分支下改变稀疏规则仍有小幅均值收益，值得用闭环实测查明相互作用。[八条完整位置计数与原始流身份](results/r16_spatial/sparse_cost.csv)

## Lean 与原生实现的对应

| Lean 对象或性质 | 对应实现、适用条件与核验 |
|---|---|
| `hoodAt, predict, profileAction` | 光栅地址由原生分组扫描给出，使用实际宽度和坐标。读取绝对值，缺边取零。门控包含 TS、TSRC、BDPCM、角色和分量。检查所有被读地址均在当前扫描位置以前，给尚未解码的位置填入哨兵后再次对比。 |
| `greatest_supported, median_l1` | M 是 L/U/D 至少两者支持的最大幅度下界；A 允许沿一条轴连续两点支持。对任意整数非负预测 p，M 的三邻居 L1 损失加 `abs(p−M)` 仍不超过 p 的损失。局部目标是三个绝对误差之和，定义于同一组真实预测输入。 |
| `mapRank, unmapRank, legal_symbol, zero_iff` | 与 `deriveModCoeff/decDeriveModCoeff` 的整数秩提升逐项对应。证明正反两个复合均为恒等、零保持、合法幅度上界。带符号重建覆盖负最小值。 |
| `initialBudget, groupSize, passOne, passTwo, groupPlan` | 初始常规 bin 预算为 `w*h*7/4` 整除，从原生组大小表对应宽、高。显著性、最后位置推断、符号、gt1、奇偶和四个大于标志逐项扣预算。由完整映射幅度独立求每个位置的 10、2、0 或整组跳过标记，以及传给下组的剩余预算。证明每步扣减能容纳，组预算单调。 |
| `splitMagnitude, joinMagnitude, signed_reconstruction, scan_roundtrip` | 对应第三遍余数的整数除二、奇偶和旁路直接值，证明扫描状态中的重建幅度一致。符号取自真实语法。CABAC 的概率更新、上下文选择、Rice 算术码字和终止通过原生 Writer/Reader 对编码器实际写出的字节检查。 |
| `quantCandidates, quant_candidates_legal, quant_candidates_nodup` | 对应 `int64_t(abs(src))*qScale`、到 `INT32_MAX-half` 的限制、加半舍入、熵编码最大值、round/low/up 顺序和上探门控。证明正动态范围下候选合法且互异。与真实 TS-RDOQ 在打分前输出的有序列表逐项比较。浮点 D+λR、候选胜者、CG 清零、整帧失真和全局编码决策由原编码器执行。 |

规格针对本项目的 32 位 Intermediate_Int 正常配置，驱动数据为 10-bit 内部、变换动态范围 15。已证明空间前驱在原生分组对角线顺序中严格靠前，包括跨组读取；逐项将 Lean 的排序与原生 ROM 表对照。原生几何覆盖宽和高各取 2、4、8、16、32 的全部组合，幅度含 −32768、32767 对应的合法系数。原生重放在 TU 开头重置 CABAC 上下文，整帧中的历史上下文与时域传播另由真实序列编码检验。[Lean 规格](../../lean/TSPred/Supported.lean) · [独立差分检查](../../lean/CheckR16.lean) · [原生重放](../../scripts/ts_r16/replay.cpp) · [已检查性质与逐模式结果](results/r16_spatial/verification_budget.json)

## 可复算的闭环结果

同一序列用 QP22、27、32、37，在每个分量各自的公共 PSNR 区间内对对数码率做 PCHIP 积分，再算 (6×Y+U+V)/8。类别或子集按序列等权平均。逐 QP 列只替换指定的一个点，另三点沿用参考曲线。每个点检查配置、输入和可执行文件指纹、完整 POC 集合及三分量 MD5；完整性异常将终止正式制表。时间是同机应用报告的 CPU 秒之和相对对应 Current 的比值。[结果程序](../../scripts/ts_r16/results.py)

三帧选择集为 BasketballPass 与 BQSquare。每种方法有两条真实编解码曲线。下表是前缀平均 BD-Rate 与当次 CPU 时间比，单位均为百分比。各轮同时运行的任务数有差别，短帧耗时还包含进程启动。

| 方法 | Y | U | V | 6:1:1 | 编码时间/Current | 解码时间/Current |
|---|---:|---:|---:|---:|---:|---:|
| R16-1 中值 | −0.0349 | −1.9051 | −0.4895 | −0.3255 | 100.50 | 107.45 |
| R16-2 两步轴向支持 | +0.0585 | −1.4192 | +1.1522 | +0.0105 | 104.93 | 109.59 |
| R16-3 保留 1 | −0.2694 | +0.1590 | −0.5744 | −0.2540 | 121.41 | 120.32 |
| R16-4 仅语法 | −0.0098 | −0.9744 | +0.0163 | −0.1271 | 108.08 | 112.64 |
| R16-5 仅量化 | +0.0828 | −0.4874 | +0.1565 | +0.0207 | 118.62 | 121.67 |
| R16-6 仅 Y | −0.1151 | −1.3937 | −0.1180 | −0.2753 | 125.43 | 133.41 |
| R16-7 仅 U/V | −0.0409 | −0.8708 | −0.5299 | −0.2058 | 130.06 | 129.57 |
| 历史对照 R8-16 当次复测 | −0.0841 | +0.7252 | +0.2939 | +0.0643 | 130.22 | 115.46 |

R16-1 在该选择集的两条加权曲线上均改善，但 BQSquare 的 Y 退化 0.2025%。R16-1 相对仅语法和仅量化的直接配对平均分别为 −0.2032% 和 −0.3438%。固定 q、分量使能和角色消融都保留在结果库中，选择依据限于此次取样。[所有逐序列正负结果](results/r16_spatial/prefix3/sequence_bdrate.csv) · [逐 QP 替换分析](results/r16_spatial/prefix3/qp_bdrate.csv)

独立的 C/E 类别短验证在选择 R16-1 后执行。BasketballDrill 的 6:1:1 为 −0.1790%，其中 Y +0.0354%、U −0.2190%、V −1.4254%。KristenAndSara 为 +0.3255%，其中 Y −0.0010%、U +1.8513%、V +0.7583%。两序列等权为 +0.0732%。后者四个单 QP 替换均为正值，最大是 QP32 的 +0.1556%。本轮开发集的色度优势未能通过这两条素材的独立短帧平均检验。[逐序列](results/r16_spatial/transfer3/sequence_bdrate.csv) · [逐 QP](results/r16_spatial/transfer3/qp_bdrate.csv)

在两条 C/E 短样本上补做分量消融，共新增 16 个点。仅 Y 启用时两条加权分别为 −0.1686%、+0.3080%，而仅 U/V 启用时为 +0.0088%、+0.0076%。对 KristenAndSara，单独使能 Y 已使 U 退化 1.9062%，单独使能色度则使 Y 改善 0.1441%。这排除了“关闭色度侧改动即可消除 KristenAndSara 退化”的解释。[原始测点](results/r16_spatial/transfer_components3/rd_points.csv) · [逐分量与时间](results/r16_spatial/transfer_components3/sequence_bdrate.csv)

第二条完整长度独立序列为 Class D BlowingBubbles，按 INI 编 250 帧。冻结选择时尚未见 RaceHorses 四点终值。选择依据是同一组 RaceHorses 码流的前三帧、前十六帧和前三十二帧曾出现加权符号翻转。两条独立完整序列使用相同 v1 编解码程序配对测试；分别将 Current 四个元组与修复归档核对。完整四条 Class D 还包括作为开发素材的 BasketballPass、BQSquare。

## 完整长度四点结果

RaceHorses 150 帧的四个本地 Current 码率和 Y/U/V PSNR 元组均与修复归档逐值相等。两种模式的八条码流共 1,200 个图像完成逐分量 MD5 核验。R16-1 相对 Current 的 Y/U/V/加权分别为 +0.061217%、+0.464521%、−0.158864%、**+0.084120%**。四 QP 编码 CPU 时间比为 99.72%，首遍解码为 98.28%。每列只替换单个 QP 的加权结果依次为 −0.023520%、+0.138447%、+0.020485%、−0.051339%。QP27 的 U 为 +0.866380%；原始码率由 407.0784 升为 408.1648 kbps，U-PSNR 由 37.6713 降为 37.6333 dB。[逐点](results/r16_spatial/lb150/rd_points.csv) · [四个参考核验](results/r16_spatial/lb150/archive_check.csv) · [逐 QP](results/r16_spatial/lb150/qp_bdrate.csv)

从相同八条完整码流按 POC 的真实比特数和二进制双精度 PSNR 重建各前缀，150 帧终点与编码器汇总一致。加权值在 3、16、32、64、96、150 帧依次为 −0.2320%、+0.1265%、−0.1863%、−0.0496%、+0.1451%、+0.0841%。同一序列完整固定系数重放覆盖 7,193 个最终 TS TU；四 QP 合计，中值对 Current 源的估计为 +274.36 比特，对中值自己选出的 q 和入口为 −2,141.63 比特。这个反差与完整编码的正 BD-Rate 可以同时成立。[前缀及终点](results/r16_spatial/lb150/windows/curves.csv) · [逐码流的原生重放](results/r16_spatial/fixedq_lb150/per_stream.csv)

对这八个完整程序日志按低延时 GOP8 位置及十六进制 PSNR 再分解。四个 QP 上两种模式都从 POC0 出现重建差异，150 个 POC 的三个分量散列均与另一方法不同；同一物理画面在两方法中的 slice QP 均相等。QP22 总计仅少 48 比特，同时 Y/U/V 均改善；QP27 多 5,432 比特，平均 U 少 0.03796 dB。各 QP 的整段比特与三个平均 PSNR 可由原始 POC 精确复得，单个 POC 对跨 QP 的 BD-Rate 不作相加归因。[逐点重建差异与比特](results/r16_spatial/lb150/picture_differences/per_point.csv) · [GOP8 位置分解](results/r16_spatial/lb150/picture_differences/by_gop_position.csv)

BlowingBubbles 250 帧的四个本地 Current 元组均与修复归档完全一致。八个点共核验 2,000 个图像。R16-1 的 Y/U/V/6:1:1 为 −0.056794%/−0.582058%/+1.357383%/+0.054320%。其中 QP27 虽比 Current 少 1,104 比特，单点替换的 V 项却为 +1.255483%，加权 +0.171069%。同一批码流前三帧的加权是 −0.132926%，完整 250 帧为正。两条完整 D 序列等权平均 Y/U/V/6:1:1 为 +0.002211%/−0.058769%/+0.599260%/+0.069220%。四 QP 双序列 CPU 秒数求和，编码时间是 Current 的 100.16%，首遍解码为 102.39%。在 BlowingBubbles 的 15,500 个 Current TU 上，换用中值在固定 q 和实际入口下多 295.97 个估计比特；在中值流自己选择的 16,359 个 TU 上反而少 10,454.23 个。独立完整编码和单 QP 结果支持淘汰全 QP 中值。[原始四点](results/r16_spatial/bubbles250/rd_points.csv) · [完整长度分量和复杂度](results/r16_spatial/formal_summary.csv) · [各 QP 的图片差异](results/r16_spatial/bubbles250/picture_differences/per_point.csv) · [固定 q 的诊断](results/r16_spatial/fixedq_oracle_full.csv)

R16-12 在 BlowingBubbles 只对 QP32/37 使用中值的组合曲线为 −0.111487%，低两个 QP 使用中值的互补组合为 +0.165334%。RaceHorses 对应为 −0.031212% 和 +0.115183%。R16-12 解码器逐图正确读取全部八条被选择的完整父码流，共 1,600 个图像。两个九帧保留序列的实际门控编码也得到负加权值。这足以推进两个不同目的的实验。第一项用冻结 v7 实际编码 BlowingBubbles 全部四点，逐字节核验父码流关系并测量真实门控复杂度。第二项在已定的 RaceHorsesC 150 帧、Johnny 300 帧上实际编码两个高 QP，分别在 QP37 增加一次本机完整 Current 对照以核对归档；低 QP 用已传输 PPS 下直接执行的修复 Current 作为父点进行组合分析，原始测量表只登记实编项目。各项在六个物理核内分批执行。[工作点派生曲线](results/r16_spatial/working_point_halves.csv) · [实际配置、码流及重建](results/r16_spatial/pps_equivalence.csv)

## 已选系数、实际 CABAC 入口与 CU 对照

观测解码器从每个真正入选的 TS TU 复制 CABAC 入口概率、完整有符号系数和扫描几何。Current、M、A、第二秩各自重走全部系数组、三遍语法和概率更新。每条码流的原生策略必须逐 bin 对上上下文 ID、值与分数，逐组对上遍界与常规预算，最后对上全部概率状态；该码流还须与原编码日志逐图三分量 MD5 相同。计量单位为 1/32768 估计比特，替换分支的末态只存于副本。因而此测量条件是当下流的已选系数与 TU 入口，不能累加成跨 TU 重新编码结果。[解码接入](../../source/Lib/DecoderLib/tsaudit/R16FixedQ.h) · [复算入口](../../scripts/ts_r16/fixedq.py)

两条三帧开发序列的四种源模式、四个 QP 共 32 条码流，逐 TU 验证 4,317 次；两条 C/E 短验证的两种源模式共 16 条码流，验证 2,632 次。下表是 M 减 Current 的固定系数估计比特，按四 QP 相加。早期两类计数曾把 IBC 并入非帧内。下表已按实际信令区分普通帧间、帧内、IBC 与调色板，48 条流的调色板 TS 数均为零。[开发分量明细](results/r16_spatial/fixedq_prefix/components.csv) · [迁移分量明细](results/r16_spatial/fixedq_transfer/components.csv)

| 序列 | 源映射 | 普通帧间 CU | 帧内 CU | IBC |
|---|---|---:|---:|---:|
| BasketballPass | Current | +1.29 | +52.95 | −4.20 |
| BasketballPass | M | −20.39 | −16.59 | −4.91 |
| BQSquare | Current | +3.73 | +266.41 | −12.99 |
| BQSquare | M | −123.11 | −371.26 | −37.17 |
| BasketballDrill | Current | −0.45 | +94.86 | −3.62 |
| BasketballDrill | M | +1.17 | −372.32 | −8.60 |
| KristenAndSara | Current | +2.38 | +53.94 | +38.92 |
| KristenAndSara | M | −15.55 | +14.72 | −36.08 |

基于两种源编码器得到相反的帧内估价，新增 8、9 号对照。编码与解码共享已经确定的 CU 预测类型，不引入新信令。四个 QP 在同一开发与迁移取样上分别比较 Current、全分量 M、仅普通帧间 M、仅帧内 M。两种对照均在启动前冻结；IBC 与调色板均沿用 Current。门控是否值得扩展以重新编解码和分量 BD-Rate 决定。

新增 Lean 性质 `cu_roles` 对帧间、帧内、IBC、调色板逐类给出预测动作，覆盖量化与语法两种角色。原生两种新模式各检查 327 个 TU、42,732 个位置、2,209 个组预算；实际发生映射差异的常规位置分别为 64、1,120，全部位于对应 CU 类型。31 个定理的公理审计和 `leanchecker TSPred.Supported` 均通过。调色板合成输入用于验证作用域，真实调色板 CU 不携带这里的 TS 残差。[验证结果](results/r16_spatial/verification_cu.json)

8、9 号开发集闭环均值分别为 −0.0324%、−0.0156%。BasketballPass 上两者为 −0.0876%、+0.0199%，BQSquare 为 +0.0228%、−0.0512%。两者均留下了 IBC 这一类。这促成一个完整的二因素对照，即 Current、仅 IBC 用 M、仅非 IBC 用 M、全部用 M。真实 CU 的 `predMode` 在两端均已知；10、11 号没有调节参数。对每个开关分别比较“另一开关关”和“另一开关开”时的直接四点 BD-Rate；另在各固定 QP 算 `全部−仅IBC−仅非IBC+Current` 的码流字节数、码率、分量 PSNR，检查对搜索和重建的交互。四点 BD-Rate 的百分数不作可加性假设。[8、9 号开发数据](results/r16_spatial/dev_cu3/sequence_bdrate.csv)

10、11 号冻结在 `f61f21a907b23d5128389de950f35099a467f1a8`。`ibc_partition` 证明每个 CU 类型在两种互补配置上分别选出完整 M 或 Current 的动作，两种动作允许在数值上相同。新模式分别检查 327 个 TU、42,732 个位置和 2,209 个组预算。仅 IBC 模式有 48 个常规映射差异，均在 IBC；互补配置的 IBC 差异为零。32 个性质均通过允许公理审计。8、9 号另外在 16 条真实开发码流的 2,118 个最终 TS TU 上逐个验证了完整 CABAC 事件与末态。[11 模式验证](results/r16_spatial/verification_ibc.json) · [真实门控码流](results/r16_spatial/fixedq_dev_cu3/per_stream.csv)

8 号在独立 BasketballDrill、KristenAndSara 三帧上分别为 −0.0034%、+0.0086%。9 号为 −0.0989%、+0.4530%，其中 KristenAndSara 的 U 达到 +3.1989%。普通帧间门控在这两条上接近零，帧内门控放大了已知色度退化。[迁移闭环](results/r16_spatial/transfer_cu3/sequence_bdrate.csv) · [迁移原生重放](results/r16_spatial/fixedq_transfer_cu3/per_stream.csv)

开发集上仅 IBC 为 −0.0688%、+0.0190%，仅非 IBC 为 −0.0540%、−0.0886%。在已经启用非 IBC 的编码器上再启用 IBC，直接比较分别为 −0.3096%、−0.1905%，与从 Current 单独启用 IBC 的结果不同。四 QP 的码流字节二因素差在 BasketballPass 为 +162、−12、0、0，在 BQSquare 为 +109、−86、+35、0。[开发四种配置](results/r16_spatial/dev_ibc3/sequence_bdrate.csv) · [固定 QP 交互](results/r16_spatial/dev_ibc3/factorial_qp.csv)

在独立 BasketballDrill、KristenAndSara 上，仅 IBC 的加权结果为 −0.0482%、+0.1008%，仅非 IBC 为 −0.1036%、+0.4582%，相应两序列均值为 +0.0263%、+0.1773%。KristenAndSara 在非 IBC 已启用时再启用 IBC，直接比较为 −0.1294%；从 Current 单独启用 IBC 为 +0.1008%。两套真实码流合计核验 2,709 个选定 TS TU。CU 类型能改变作用位置，未能把短验证中的两序列平均变为节码。[直接比较和各分量](results/r16_spatial/transfer_ibc3/sequence_bdrate.csv) · [逐 QP 交互](results/r16_spatial/transfer_ibc3/factorial_qp.csv) · [真实状态](results/r16_spatial/fixedq_transfer_ibc3/per_stream.csv)

根据完整 RaceHorses 的 TS 块数随 QP 从 2,885 个降至 34 个，增加一项无需新增编码的工作点筛选。在 BlowingBubbles 完整曲线到齐前固定两种互补策略，仅在 QP22/27 用 M 或仅在 QP32/37 用 M，其余点用 Current。每个 QP 的码流独立编解码，因此可按工作点选取实际测量值并重新积分。各点的码流散列单列。这个实验只考察整条码流预先选择带外模式的情况，逐图或逐 CU 随 QP 切换需要独立编解码。四条三帧素材和 RaceHorses 的全模式结果此前已可见，BlowingBubbles 保留作完整长度复核。[四点重新积分](../../scripts/ts_r16/operating_points.py)

另一条假设是每个目标 TU 用一个旁路标志选择 Current 或 M。对已经选好的 TU，分别从真实入口计算两个分数，取较小者，再加一个等概率旁路 bin。这个事后选择器在两种既定映射中给出了该 TU 的最低估计代价。相对于 Current，在 BasketballPass、BQSquare、BasketballDrill、KristenAndSara 的 Current 源码流上，即使允许逐 TU 取较小者，四 QP 合计仍分别多花 96.6、679.9、757.3、229.9 比特。对 M 源流，相对于其原有 M 映射也都要多花比特。由此搁置“对每个 TU 固定付一位”的显式标志。只对部分块信令、按上下文编码标志及让新状态传播至下一 TU，成本模型各不相同。[带开销的逐序列和 CU 上界](results/r16_spatial/fixedq_oracle_prefix.csv)

低 QP 策略在 BasketballDrill、KristenAndSara、完整 RaceHorses 上为 +0.0725%、+0.0884%、+0.1152%。互补的高 QP 策略分别为 −0.2492%、+0.2332%、−0.0312%。把高 QP 策略登记为 R16-12。在编码器和解码器中均比较当前 PPS 字段与 6，在所测低延时 GOP8 配置下，默认 PPS 初始 QP 等于命令行工作点。新验证预先选定 C 类 RaceHorsesC 和 E 类 Johnny，各编 I 图像和一个完整 GOP，共九帧，Current 与 R16-12 各自独立编码全部四个 QP。两条此前均未用于 R16 的闭环开发。开发集的另八条实编码流用于与选取的原始 QP 码流逐字节核对。依据两条新序列和仍在编码的完整 BlowingBubbles 检验高 QP 的方向性，可重复的跨素材收益才有理由扩大正式批次。PPS 切换、RPR 或其它 GOP 配置按实际 PPS 字段执行，本文的 QP 码流选取只适用于已核验的一致工作点。

12 号源码冻结在 `15c643c9fad3bf35fc432e2a9f2d3b56eae1a817`。`pps32_roles` 对任意整数 PPS 差值和两种角色证明门控，已检查 33 个性质的依赖和 Lean 内核。原生 CABAC 检查固定 CU QP、几何、已量化值，在 PPS 字段 −14、5、6、37 各运行 327 个 TU、42,732 个位置和 2,209 组预算。后两档使 Y/U/V 常规映射实际改变 509/375/396 次，前两档均为零。[PPS 字段的写入](../../source/Lib/EncoderLib/VLCWriter.cpp) · [读取](../../source/Lib/DecoderLib/VLCReader.cpp) · [12 模式原生与 Lean 检查](results/r16_spatial/verification_pps.json)

## 量化候选的额外实验

在真正的 `xRateDistOptQuantTS` 中，候选通常为舍入幅度、低一级及满足门控的上探幅度。若预测幅度 p>1 仍在列表外，语法会把 p 放到很靠前的秩。为判断遗漏的候选是否值得搜索，观测构建 `44a63cbb93fd8fbd55a1efe68f0a1d88a2f7439d` 复制当前有序列表，追加 p，再调用同一个 `xGetCodedLevelTSPred`。原候选次序、同一时刻的分数上下文、λ、失真缩放、Rice、符号、末位置规则都相同。保护原生整数左移与熵编码幅度上界，只检查常规预算仍至少为 4 的位置。

在 BasketballPass、BQSquare 的三帧 QP22/32 中，四个观测码流与对应发布版逐字节相同。89,561,591 次常规 TS-RDOQ 调用中，预测大于 1 的有 2,128,868 次，列表外 1,262,214 次。351,089 次会从真实评分器的零幅度分支提前返回。剩余 911,125 次实际比较出现 11 次严格改进，均为 QP22 的 Y，均在舍入幅度上方。各次局部 J 差除以当次每比特的 λ 后合计 6.63295。计数包含编码器尝试后丢弃的 TU 和 CU 分支。[逐序列、QP、分量及码流指纹](results/r16_spatial/level_audit.csv)

下一个独立编码构建 `TS_R16_LEVEL_AUDIT=1, TS_R16_LEVEL_APPLY=1` 把严格胜者的幅度、浮点总代价、显著性代价和常规 bin 消耗交给原编码循环，继续走 CG 清零、TU 选择和后续参考图像。该开关仅改编码器，使用相应基础预测模式的 DecoderApp。以 Current 基础预测和 R16-1 分别建立新增候选的编解码对照。可执行 Lean 规格 `extraCandidates` 检查真实候选顺序、提前返回、动态范围及移位界；`chooseTrial` 直接用从原生分数复制的 binary64 位模式检查严格比较和所选状态。证明包含原列表、保持唯一性、额外系数合法以及发生替换必有严格改善。

这次应用实验在 Current 映射下实评分 3,462,911 次、严格胜出 330 次；中值映射下分别为 1,460,391 和 76 次。每种映射的八条最终码流与各自对照逐字节相同，两个序列的 Y/U/V 及 6:1:1 差均为 0.000000%。因此淘汰该额外搜索。实际比特流不能从树搜索中的局部获胜次数或累加 J 差推导。第一组 Current 探针因将内部 0 误作 Current 而缺失激活标识，已隔离在 `runs/ts_amp/invalid_level_control_1515/`。改为按运行名激活并通过双模式预检后重测；表中只计修复后的指纹。3,072 条有序候选和 1,239 次 binary64 胜者连同显著性代价与 bin 数均通过 Lean 检查，人工破坏胜者 bin 数时检查按预期失败。[应用对照](results/r16_spatial/extra3/sequence_bdrate.csv) · [逐点相同码流与局部胜者](results/r16_spatial/verification_full.json)


## 稀疏轴向幅度与稠密 minimax 的实际交互

两个非零直接邻居且另三个前驱为零时，R8-17 提升较大幅度，R16-13 将较小幅度规范化后提升到 1。其他位置仍使用已冻结的 R8-17 规则。双方沿用原来的有符号重建、受限 Rice 和常规／旁路选择。量化器在每个系数组冻结自己的估计入口，真正写入与解码在该组实际 CABAC 入口各自冻结；同端多个位置共享同一张表。跨 TU 无新状态，每个实验使用预先匹配的配置，码流中新增 0 位模式信令。[预测与实际表选择](../../source/Lib/CommonLib/ContextModelling.h) · [稀疏、稠密及可逆性质](../../lean/TSPred/Minimax.lean)

| 改动与直接参考 | BasketballPass 三帧 6:1:1 | BQSquare 三帧 6:1:1 |
|---|---:|---:|
| R8-3 对 R8-1，稠密总价相同时把 max 换成 min | +0.41608% | −0.07414% |
| R8-17 对 R8-1，稀疏 max 相同时改稠密 minimax | +0.41921% | −0.54281% |
| R16-13 对 R8-3，稀疏 min 相同时改稠密 minimax | −0.17631% | −0.37713% |
| R16-13 对 R8-17，稠密 minimax 相同时把 max 换成 min | −0.17795% | +0.10174% |

改变稠密决策以后，换用稀疏 min 在两条素材的闭环作用都翻转。R16-13 对 Current 的 6:1:1 分别为 +0.04912% 和 −0.33659%，八条码流均与各自的 R8-17 控制流不同。BQSquare 对 R8-17 的 Y 为 +0.43442%，尽管 U 为 −1.64398%，其 6:1:1 仍退化。独立九帧验证选用事先指定的 RaceHorsesC 和 Johnny，各从 POC0 编一帧 I 和一个完整 GOP，两种被比较的方法均用 v8，Current 复用同素材的 v7 验证流。[四臂逐序列、分量和时间](results/r16_spatial/sparse_minimax3/sequence_bdrate.csv) · [八组同 QP 交互](results/r16_spatial/sparse_minimax3/factorial_qp.csv)

独立九帧的 R16-13 相对 R8-17 在 RaceHorsesC 和 Johnny 分别为 +0.042253% 和 0%，两条平均 Y/U/V/6:1:1 为 +0.001760%/+0.032487%/+0.125964%/+0.021126%。Johnny 四点的逐图比特、十六进制 PSNR 和重建三分量均相同；QP27 的两个 26,485 字节码流有字节差异，其余三点字节相同。RaceHorsesC 仅 QP37 字节相同。两条九帧均值的编码／解码 CPU 时间比为父方法的 95.75%／100.69%，属于当次测量。对 13 号八条独立码流，Lean 按原生输入重算了 1,431 个位置、1,237 组分数与遗憾值，覆盖 27 个稀疏分支改变选择的位置，故意破坏一个遗憾值会被拒绝。开发集的微小平均收益未迁移，保留 R8-17 的稀疏规则。[九帧分量及时间](results/r16_spatial/independent_sparse9/sequence_bdrate.csv) · [逐点流和图像一致性](results/r16_spatial/independent_sparse9/paired_picture_identity.csv) · [原生轨迹与内核检查](results/r16_spatial/independent_sparse_verification.json)


## R8-17 与 R8-11 的预定工作点对照

RE1 完整 CE 上，R8-11 的单 QP32 替换约为 −0.1076%，而 R8-17 为 −0.0564%；QP22/27 的既有排序相反。第 12 号先前已冻结 PPS 初始 QP32 这个分界。下轮先固定两种父方法及这个分界，主假设是在 QP22/27 采用 R8-17、QP32/37 采用 R8-11。将高低两组交换作为机制对照。用原始站点双端通过的整条码流测点独立计算四点曲线；这七条 CE 已参与提出假设。若主假设能改善先前完整均值，再用其余研究中已有完整修复参考的 Class D RaceHorses 150 帧独立核验。R8-11、R8-17 共同使用同一稀疏分支、同一 P0 及 CG 冻结 CF10 表，只在稠密决策上分别应用逐位置删一拒绝或最小最大遗憾。该对照与 13 号的稀疏改动相互独立。

站点父码流组合的 Y/U/V 分别为 −0.100164%、−0.280698%、−0.459062%，七条中五条对 Current 改善，RaceHorsesC 和 FourPeople 各退化 +0.156527%、+0.161292%。互换高低 QP 两组得到 −0.096656%。以 R8-17 直接作锚，新组合为 −0.035213%，三条改善、三条退化、一条相同。KristenAndSara 贡献 −0.318913%，剔除它后余六条平均为 +0.012070%。从所选父码流累计得编码与解码时间 115.33%、110.18%（Current 为 100%）。这些时间来自站点父程序，新门控程序的复杂度另用本地实测。[逐序列](results/r16_spatial/re1_halves/sequences.csv) · [168 个单 QP 替换](results/r16_spatial/re1_halves/qp_bdrate.csv) · [父程序计时](results/r16_spatial/re1_halves/parent_times.csv)

公开实现为 `59fba81`，两端从 TU 的 PPS 读取 `pps_init_qp_minus26`，阈值为 6，额外码流位为零。外部实验模式仍须配套。Lean 的正余量条件当且仅当相对 Current 的五邻居 CF10 总价严格下降，且逐一删除任一原位置后仍严格下降。稀疏分支与已有 R8-17 相同；稠密分支按真实整数同分规则选定 raw，非 Current 的 raw 在余量非正时回退到恒等预测。该性质、预测范围、int64 余量边界和符号重建均已通过 Lean 内核。开发阶段的八条新门控码流逐一对照选中的独立实编父流，完整 D 阶段另以旧版父解码器读取新码流；正式登记以实际逐图结果为准。[Lean 规格与证明](../../lean/TSPred/PpsRegret.lean) · [原生对照程序](../../scripts/ts_r16/verify_pps_r8.py)

### 两种父预测发生分歧时的诊断

在读取这项诊断的数据前，固定两种选择条件，分别检验 R8-11 的收益主要来自稳定匹配还是拒绝不可靠匹配。共同起点为 R8-17，仅在稠密位置改变其预测。第一种条件在 raw 相对 Current 的逐位置删一余量严格为正时采纳 raw。第二种条件在余量非正、raw 既非 Current 又非零、R8-11 确实拒绝 raw 时采纳零。两种条件只依赖编解码两端已有的信息。用 R8-17 实流的最终系数、真实遍界和组入口 Q15 表给秩变化计价，并保留两种父预测产生同一实际符号的位置。先汇总 BasketballPass、BQSquare 的三帧开发样本，再检查预定的 RaceHorsesC、Johnny 九帧。在两条开发素材均降低冻结系数代价且能迁移时，才进入相应的闭环候选；出现相反方向或有效符号极少时留存分量及遍界明细。此处可检验局部机制，正式收益仍以重新编码为准。

开发八条实流共 6,032 个常规非零位置，其中稀疏 4,874 个。正余量条件在 93 个位置成立，只改变一个预测，实际符号变化为零。该例出现在 BQSquare QP32 的 Y 分量，五邻居下 Current 为 7、raw 为 0、minimax 为 5，余量为 50,746 个 Q15 单位。实际幅度为 6，两种预测都映射为 6。第二种条件在两条序列分别引起 −0.393 与 +0.489 估计比特。开发两条素材没有同时节省，因此此轮不新增这两种局部门控的公开编号。独立码流上仍按同一规则观察，用于界定这个负结果的适用范围。[原生逐序列](results/r16_spatial/parent_costs_dev/per_sequence.csv) · [逐 QP](results/r16_spatial/parent_costs_dev/per_qp.csv) · [分量与遍界](results/r16_spatial/parent_costs_dev/strata.csv)

同一历史排名另从原站点工作簿和带指纹的 RE2 逐点表补核复杂度。1,680 个测点的参考码率、三个 PSNR、编码秒、解码秒逐一对齐修复 CSV，重新计算 420 条完整序列曲线并核对 60 个均值。R8-17、R8-11、R8-16 的加权值依次为 −0.132448%、−0.131856%、−0.120534%，其编码 CPU 比率为 116.99%、112.53%、113.08%，解码为 109.77%、109.64%、108.07%。R8-16 在七条素材均改善，幅度最小的 PartyScene 为 −0.002426%。这些时间保留各站点批次的原始环境。[方法总表](results/r16_spatial/ce_complexity/groups.csv) · [420 条序列的四分量与时间](results/r16_spatial/ce_complexity/sequences.csv)

### 四个既定工作点的父方法选择空间

R16-14 在两条新实编的 D 类三帧开发曲线上均退化，BasketballPass +0.163142%，BQSquare +0.147860%。R8-17 与 R8-11 在相同两个序列上分别为 +0.230047%/−0.432444%、−0.168775%/−0.007312%。为了检验素材相关性是否足以否定继续调整统一 QP 门限，下一次低成本筛选先固定候选空间。对四个已测 QP，仅允许逐点选两个完整站点父码流之一，共 16 种统一分配。分别计算七条 C/E 同用一种分配的曲线，以及每次只用另外六条选取平均 6:1:1 最低分配时留出序列的表现。平局优先少切换、再优先较少使用 R8-11、最后使用数值较小的掩码。另列每条序列事后可达到的最小值作为该候选空间的乐观界。考察逐条符号、选择的一致性和剔除最好序列后的均值。此筛选预先知道四个站点工作点，原始预算只含已编码父流；独立 D 类整段和实际运行的门控仍按既定方案完成。[开发四臂原始曲线](results/r16_spatial/dev_pps_r8_3/sequence_bdrate.csv)

七折中有六折选择仅在 QP32 用 R8-11，全体七条共同最低为 −0.183696%。留一结果相对 R8-17 为 −0.026537%，三条改善、两条相同、两条退化，剔除改善最大的 KristenAndSara 后为 +0.022193%。实现独立的复算另取 D 类开发点，同一单点分配对 Current 为 BasketballPass +0.163142%、BQSquare +0.022864%，直接对 R8-17 为 −0.067059%、+0.455469%。后续只用已冻结的完整 RaceHorses 父码流检验这一分配。现有数值不支持把 QP32 推广到任意视频或相邻的未测 QP。[七折选择](results/r16_spatial/parent_masks/folds.csv) · [枚举全部 16 种分配](results/r16_spatial/parent_masks/uniform.csv) · [D 类短样本](results/r16_spatial/mask_dev3/sequences.csv)

### 两次整段编码的严格支配筛选

16 种组合中的逐序列事后最低值使用了同一序列多个 QP 的结果，单个工作点的实际编码器通常没有这些信息。为检验较便宜的判定是否支持进一步研究显式序列标志，固定一个无需其它 QP 的条件：同一序列和 QP 已分别用 R8-17、R8-11 完整编码，只有 R8-11 的测量码率严格较低且 Y、U、V 的报告 PSNR 都不低于 R8-17 才选用 11。主表再单列三个 PSNR 都严格提高的保守版本，以界定四位小数相等的影响。先按零信令开销给这两种规则最有利的筛选条件，合计两次实编码的耗时，并对已登记的开发和正式 D 点作对照。若信令前就没有可用的整段收益，保留这项开销分析。实际发送选择位、封装开销和原生解码只有在进入实现后才可列为正式方案。

站点 28 点中，仅 KristenAndSara QP32 同时支配：R8-11 比 R8-17 少 0.4240 kbps，Y/U/V 分别高 0.0041/0.0863/0.0182 dB。两种严格度的选择完全相同。理想零开销曲线相对 R8-17 为 −0.045559%，七条中六条持平；两次整段编码的站点 CPU 合计为修复 Current 的 229.52%。D 类开发的八个新点全部保留原父方法，完整 D 控件为 R8-17 对已实编的 R16-14，两者在低 PPS 上均执行 17。优先核验有机会变化的两个高 PPS 点。[站点逐点判定](results/r16_spatial/dominance_ce/points.csv) · [设计集曲线与计时](results/r16_spatial/dominance_ce/groups.csv) · [开发实编对照](results/r16_spatial/dominance_dev3/groups.csv)

### 以前一个已完成系数组选择父预测

为判断同一 TU 的相邻系数组是否有可利用的相关性，筛选一个因果规则。每个 TU 第一个 CG 使用 R8-17。对刚完成的组，按两种父预测在这个组的相同已解码系数、实际 cutoff、冻结入口 Q15 表估算差额；仅当 R8-11 总价严格更低时，下一个 CG 使用 R8-11。空组和代价相等都恢复 R8-17。TU 结束后丢弃历史，整组选择不读取本组系数。对照是始终使用 17、始终使用 11、以及事后逐组选择较低代价。先查看两条开发素材，再查预定两条九帧及完整 RaceHorses 测点。重放须逐图 MD5 对齐，并逐条对齐旧观察器的原始幅度和价格。若可改变符号的组极少或两条开发素材效果相反，仅登记机制诊断。若保留，将在真实 RDOQ 的候选 CG 清零后重放最终状态，并检查编码/解码同步。该试验要区分“当前 CG 事后可选”与“来自前一已完成 CG 的信息可预测”的差距。

开发实流的 1,107 个 TU、4,745 个 CG 里，这个规则选 R8-11 的 25 个组中，两个父方法对实际非零幅度产生的秩全部相同。两条序列都得到零估计比特变化。事后逐组选取可比 R8-17 少 5.409 和 61.351 比特。针对空组或等价组会冲掉已知方向这一具体现象，再检验一种改动：父方法价格相等时保留原选择，直到下一个非等价组或 TU 结束。所有以 R8-17 起步且在两价格相等时不能首次触发切换的策略，在第一个出现价格差的组结束前都只能用 R8-17。计算该组之后允许预知最优父方法所能达到的条件界，判断继续尝试不同记忆长度的价值。先在相同开发记录上计算，再使用已登记九帧和完整 D 流。[组重放](results/r16_spatial/group_parents_dev/per_sequence.csv) · [全部变秩位置的 CF2/CF10 差分和因果证明](results/r16_spatial/group_parents_dev/identity.json)

在上述开发样本上，保留最近一次非等价选择的策略在 BQSquare 多花 2.782 个估计比特，BasketballPass 为零。只允许看见首个父价格差之后才切换时，即使后续组决策预知未来，其可节省的上限也只有 1.771 比特和零。同样的真实九帧检查中，RaceHorsesC、Johnny 的该上限为 0.194 比特和零，保留历史分别多花 2.411、1.460 比特。Lean 已证明这一条件界覆盖所有从 17 起步、相同代价时不会首次切至 11 的两状态转移；并在全部已重放 TU 上重新计算。零开销下几乎缺少相关机会，保留完整 D 观察，未分配新公开号。[开发数据](results/r16_spatial/group_memory_dev/per_sequence.csv) · [九帧保留集](results/r16_spatial/group_memory_independent/per_sequence.csv) · [界的规格和证明](../../lean/TSPred/GroupParents.lean)

### 同一系数组内按已恢复幅度更新

上一个 CG 的结果极少赶上另一个有分歧的 CG。下一项诊断把状态重置移到每个 CG 开头，观察尺度缩短到一个已恢复的系数。初始选 R8-17。在每个已恢复非零幅度上计算两父方法的常规秩，如果不等，在下个位置用刚才给出较小秩的父方法；秩相等则保留原选择。这里更新只看幅度秩，不需要提前知道本组第二遍能编码到哪里。零系数两秩都为零。每组的纯旁路后缀之后没有同组常规位置，组末丢弃状态。筛选读取已有逐 CG 原生记录，用当时的截止值、同一 q 和组入口概率给本次选择计价。另算从第一次秩分歧以后才准许预知最便宜父方法的条件下界。在读取结果前固定筛选口径：先观察 BasketballPass 与 BQSquare，若两条都能省估计比特，再以独立 RaceHorsesC 和 Johnny 的九帧复核；有任一开发素材未降低时保留诊断，并用已登记完整 D 流检验机会大小。只有跨素材一致才增加实际编码模式，任何固定系数结果均不登记为 BD-Rate。

两条开发流共有 4,745 个 CG、6,032 个常规非零位置。BasketballPass 有 11 个出现秩分歧的组，每组都只有一次，按已见分歧作决定的上限和实际节省均为零。BQSquare 有 23 个组至少出现两次分歧，整段四 QP 的条件上限为 17.113 个估计比特；实际规则仅省 0.443 个，QP22 和 QP32 的作用方向相反。因开发集未通过既定条件，暂存固定系数的诊断；完整四点沿用同一规则。可执行 Lean 模型逐个对照选择状态、真实 CF2/CF10 费用与条件下界；第一次选择被篡改时检查失败。[各 QP](results/r16_spatial/within_group_dev/per_point.csv) · [实流与证明](results/r16_spatial/within_group_dev/identity.json) · [因果状态与信息上界](../../lean/TSPred/WithinGroup.lean)

### 仅有一个直接邻居时的符号条件

稀疏 min/max 适用位置少，组内历史也受首次分歧限制。另一项假设是在五邻域仅有一个非零前驱，且该位置为左或上、幅度大于 1 时，当前系数与它同号可能提高幅度相同的概率。R8-17 在这些位置使用恒等秩。测试规则仅在两者同号时把该幅度提升至 1；另外记录忽略符号、总是提升的控制组，以及异号位置的费用。常规非零的符号在第一遍已经传输。检查第三遍尚未整体写回符号时的取值与原生解码器完成本组后的有符号值是否一致。先用 BasketballPass、BQSquare 的 R8-17 真实 q、真实遍界与冻结分数筛选，四个 QP 等额收全，每条序列汇总估计比特；两条都省才推进保留素材及编码改动。任何一条损失则记录各 QP、命中与代价作为停止这一具体方法的依据。该规则不增加码流信令的前提是双方配置匹配、可获得当前非零系数的实际符号。

已在八条实编 R8-17 开发流上核对了 383 个适用系数，其中 326 个与直接邻居同号。早期符号视图与整组写回后的值逐个一致。四 QP 合计，同号才提升在 BasketballPass、BQSquare 上比恒等秩多 6.917 和 168.883 个估计比特；无条件提升分别多 7.849 和 202.956 个。这项符号筛选降低了错误提升的代价，却没有在两条开发序列上超过 R8-17，停止该具体规则的实编。Lean 已证明带已传输符号的正反映射、合法秩及异号恒等，独立重算每个真实 CF2/CF10 费用，并检查篡改符号或价格会失败。[分量、方向和同异号分层](results/r16_spatial/sparse_sign_dev/strata.csv) · [各 QP 的固定系数费用](results/r16_spatial/sparse_sign_dev/per_point.csv) · [原生符号与内核验证](results/r16_spatial/sparse_sign_dev/identity.json)

### R8 两个候选时的等价计算

正式 R8-17 的站点编码、解码时间分别为 Current 的 116.99%、109.77%。在 R8-17 的八条开发实流上，实际常规非零位置的 4,874/6,032 个使用稀疏回退；此前按决策分层抽取的 1,773 个原生状态中，另有 191 个稠密状态的 P0 仅含零，321 个仅含零和一个大于 1 的值 v。此项研究只检验能否以更低计算代价复现相同预测，正式码率目标继续由独立全长实测决定。大小超过二的 P0 使用原程序。其余情况下每个原非零位置的分数差是 d = C(秩₀)−C(秩ᵥ)，全支持和为 G。纳入全支持、删除每个原位置两类情形后，两者的最大超额代价分别是 max(0,G−min(0,dᵢ)) 与 max(0,max(0,dᵢ)−G)。所有 dᵢ 源于同组三项真实 CF10 价格 C(1)、C(2)、C(v)，同分次序沿用父方法。此项使用独立编译开关 `JVET_BJUT_TS_R8_PAIR_EXACT_OPT=1`，原冻结构建保持可复现。预定检查包括范围与两父决策的形式化、原生整型与修复后的符号码流差分、已测短流的重编码，以及同一个全长码流的交错解码计时。若仅改善局部用时，不据此报告端到端加速。

实现冻结于 `58177089c80d3f94da29e68fb3c09a18ea6dba82`。Lean 从实际五邻域扫描构造 P0，证明相同的整数 CF10 价格下，稀疏、单候选、双候选和通用回退均与 R8-11、R8-17 各自的带平局规则决定相同；在 15 位动态范围、至多五个支持样本与 UInt32 代价下，累加和与删一差均落在 int64 内。原生 C++ 差分覆盖 1,773 个已解码状态，其中双候选 321 个、平局 21 个、R8-11 拒绝非零 raw 16 个，另检查 230,400 组合状态。双候选只读取两或三个价格。原始 RDOQ/语法和两端状态由真实运行记录校验。闭环预先固定 v9/v10 在两条开发序列三帧及 RaceHorses 150 帧的四 QP 实编，用逐字节相等、每帧比特/十六进制 PSNR、交叉解码及固定核计时检验。另固定 BasketballPass QP27 与 BQSquare QP32 三帧分别走低、高 PPS 父模式，各用四次交错实编码检查前缀复杂度。[等价模型](../../lean/TSPred/BinaryParents.lean) · [冻结程序](results/r16_spatial/catalog.json) · [原生对照及证明依赖](results/r16_spatial/binary_verification.json)

C++ 的 `r8PairPredictor` 扫描五个因果幅度并按直接左/上确定 Current；Lean 的 `scan_support` 证明过滤零与原始五位置扫描等价，`fast_equivalent` 对任意非负整数价格比较整个选择函数。若候选是 0 和 v，各观察位置使用两秩的有符号价格差，令总和为 G；保留零作下界和上界的初值，则 0 的最大遗憾为 max(0, G−最小差)，v 的最大遗憾为 max(0, 最大差−G)。两遗憾相同回到原始总代价及 Current 平局规则。汇入 `r8PredictorOnlyTS` 的量化、写码及读码路径使用同一选择；`fast_signed` 把该结果接到真实 cutoff/BDPCM 分支的分拆、合并及符号还原。原始动态范围 15 的价格和 int64 界见 `cache_machine_bounds`。实际编译开关默认 0，启用时为 `-DCMAKE_CXX_FLAGS=-DJVET_BJUT_TS_R8_PAIR_EXACT_OPT=1`。最终计时另用纯 R8-17 在同一完整码流上交错运行 v9/v10；直接父模式用开发码流独立测试。[生产计算](../../source/Lib/CommonLib/TsR8Prediction.h) · [语法及量化调用入口](../../source/Lib/CommonLib/ContextModelling.h) · [扩展边界差分](results/r16_spatial/binary_boundaries.json) · [编译开关检查](results/r16_spatial/pair_switches.json)

R16-12 九帧两序列等权的 Y/U/V 为 +0.074957%、+0.185308%、−0.834835%，加权 −0.024973%。两序列的亮度均退化，V 的改善使加权值为负。对同两条素材的 R8-17 已选系数，按实际遍界计价的严格正余量分支共 63 个位置，改变实际符号数为 0；拒绝非零 raw 分支，在 RaceHorsesC 上少 1.564 个估计比特，Johnny 上多 0.861 个。开发与保留数据都出现异号，当前条件继续留作反例记录。[九帧四点](results/r16_spatial/independent_pps9/rd_points.csv) · [固定系数逐序列](results/r16_spatial/parent_costs_independent/per_sequence.csv)

在公开 R16-14 开发流的真实 PPS 上，独立重算 1,035 个低端、736 个高端解码状态，另核对 384 个低端和 384 个高端原生 TS-RDOQ 有序候选。将原样本、PPS 和量化样本一起交给等价求值规格，再次核对两父的决策。冻结 v9 和 v10 各编码的八个三帧点，实际流字节、逐图比特、十六进制 Y/U/V PSNR 和重建均相同；两个方向各解码 24 个图像。GOP16 另编六个双帧点，名义 QP29 的 PPS 差值为 5，实际使用 R8-17，名义 QP30 的差值为 6，实际使用 R8-11。两端都与各自选中的父码流逐字节相符，另一个父流在两个点上均不同。原生 VLC 的 64 个有符号字段值与八种比特对齐共 512 项均通过。[GOP16 的程序、命令与散列](results/r16_spatial/gop16_pps.json) · [双端真实 PPS 和量化候选](results/r16_spatial/pps_r8_dev_verification.json) · [两父等价求值回放](results/r16_spatial/binary_pps_dev.json) · [八个实编点交叉解码](results/r16_spatial/pair_exact3/equivalence.json)

在 RaceHorsesC、Johnny 九帧的相同输入上直接用 R8-17 为参考，R16-12 的 6:1:1 为 +0.093996% 和 +0.316157%。两条 V 分量分别退化 +1.662202% 和 +1.309354%。同一 R16-12 在两条上都略优于统一 Current；选择长样本时须同时保留当前最好的 R8-17 作为直接比较。正式长度的 C/E 对照将在相同两个已留序列检验这种排序。[九帧的原生直接比较](results/r16_spatial/pps12_vs_parents_short/sequences.csv)

## 复现与恢复

独立源码提交和每次实际使用的程序散列均登记在冻结目录。用于编码的 v1、v2、v3、v4、v5、v6 分别是 `15a8ec2`、`138ce24`、`70e5497`、`f58443c`、`3160c5b`、`f61f21a`。二进制冻结在本工作树 `runs/ts_amp/release_v1` 至 `release_v6`。另一台机器可以从相应提交重新构建，然后按同一码流与逐图 MD5 核对。普通发布版的量化和解码观察开关均关闭。[冻结目录与 SHA256](results/r16_spatial/catalog.json)

在所选提交的源码根目录构建 Release，并从规格目录检查 Lean。

```bash
cmake -S . -B build/ts_amp -DCMAKE_BUILD_TYPE=Release \
  -DNX2_ENABLE_LINK_TIME_OPT=OFF -DNX2_TOPLEVEL_OUTPUT_DIRS=OFF -DNX2_BUILD_TS_TESTS=ON
cmake --build build/ts_amp --target EncoderApp DecoderApp TsR16Replay TsFixedPredictorTest -j4
build/ts_amp/bin/TsFixedPredictorTest
(cd lean && lake build && lake env lean CheckR16.lean && lake env leanchecker TSPred.Supported)
```

短帧、迁移和正式长度分别有独立的原始目录。下列命令从工作树根目录执行。运行脚本默认写新根 `runs/ts_amp/reproduction`，沿用项目完成标记续跑。正式曲线使用 INI 的帧数。去掉 `--dry-run` 才进入实际编解码。计算脚本要求派生目录尚不存在，以便保留各次输出。

```bash
python3 scripts/ts_r16/run_stage.py race-median --dry-run
python3 scripts/ts_r16/run_stage.py race-current --jobs 2
python3 scripts/ts_r16/run_stage.py race-median --jobs 2
python3 scripts/ts_r16/results.py lb150 --runs runs/ts_amp/reproduction \
  --binaries runs/ts_amp --out runs/ts_amp/reproduction/derived_lb150
python3 scripts/ts_r16/workbooks.py --runs runs/ts_amp/reproduction \
  --results runs/ts_amp/reproduction/derived_lb150 --out runs/ts_amp/reproduction/workbooks
```

只拿到 Git 源码时，可以在新的临时目录重建冻结的 R16-1。下例假定站点输入放在 `$HOME/videos` 且目录结构与本项目一致，脚本会读取原 LBeu 配置。

```bash
repro_dir=$(mktemp -d)
git worktree add --detach "$repro_dir/source" 15a8ec203caa6d0758acb1e451c3e61e530003db
cmake -S "$repro_dir/source" -B "$repro_dir/build" -DCMAKE_BUILD_TYPE=Release \
  -DNX2_ENABLE_LINK_TIME_OPT=OFF -DNX2_TOPLEVEL_OUTPUT_DIRS=OFF
cmake --build "$repro_dir/build" --target EncoderApp DecoderApp -j4
mkdir -p "$repro_dir/bin/release_v1"
cp -p "$repro_dir/build/bin/EncoderApp" "$repro_dir/build/bin/DecoderApp" "$repro_dir/bin/release_v1/"
python3 scripts/ts_r16/run_stage.py bubbles-median --binaries "$repro_dir/bin" \
  --input-dir "$HOME/videos" --output "$repro_dir/runs" --jobs 2
```

对开发集依次运行 `dev-current`、`dev-spatial`、`dev-rank2`、`dev-r8`、`dev-roles`、`dev-components`；迁移集运行 `transfer`。原始单项命令、编码配置顺序和输入路径可在各任务的 `.done.json` 以及双端日志头查到。各批缺点和失败点由原批处理入口重新核验完成标记；对正在编码的原目录等待现有进程退出再恢复。原始 v1 开发试验从当时的 build 路径运行，复测使用冻结副本并另取输出目录。

对现有结果独立运行形式化与差分检查。

```bash
python3 scripts/ts_r16/verify.py --extra --out runs/ts_amp/verified_again.json
python3 scripts/ts_r16/results.py prefix3 --out runs/ts_amp/prefix_recomputed
python3 scripts/ts_r16/results.py transfer3 --out runs/ts_amp/transfer_recomputed
python3 scripts/ts_r16/results.py extra3 --out runs/ts_amp/extra_recomputed
python3 scripts/ts_r16/results.py transfer_components3 --out runs/ts_amp/components_recomputed
```

普通帧间、帧内门控的入口为 `dev-cu` 与 `transfer-cu`，对应的结果阶段为 `dev_cu3`、`transfer_cu3`。IBC 对照的入口为 `dev-ibc` 与 `transfer-ibc`，结果阶段为 `dev_ibc3`、`transfer_ibc3`。固定系数重放须从 `0eb9111` 以 `-DCMAKE_CXX_FLAGS=-DTS_R16_FIXEDQ_REPLAY=1` 编译 DecoderApp；对 8/9、10/11 号的原生码流分别采用 `39cad74`、`f61f21a`。对已登记的完整阶段可执行下列命令。

PPS 工作点验证从 `15c643c` 编译，运行阶段为 `dev-pps`、`independent-pps`，结果阶段为 `dev_pps3`、`independent_pps9`。两项编码和完整长度 D 码流跨配置解码的对照程序为 [pps_equivalence.py](../../scripts/ts_r16/pps_equivalence.py)。

```bash
python3 scripts/ts_r16/fixedq.py --results docs/experiments/results/r16_spatial/prefix3 \
  --decoder runs/ts_amp/fixedq_v2/DecoderApp --raw runs/ts_amp/repeat_fixedq_raw \
  --out runs/ts_amp/repeat_fixedq
python3 scripts/ts_r16/fixedq_summary.py runs/ts_amp/repeat_fixedq \
  --out runs/ts_amp/repeat_fixedq_oracle.csv
```

原生重放输入可由下列命令重建。四条旧码流各取 QP22 最先出现的 32 个已核验 TS 块，再加入有确定种子的形状、分量、BDPCM、关闭 TSRC 等用例。普通 CABAC 使用原生 writer 产生的字节和真实 reader 回读，有 50 个普通变换或 TSRC 关闭块只检查路由。额外量化候选归档使用 `-DTS_R16_LEVEL_AUDIT=1`，实际应用实验再加 `-DTS_R16_LEVEL_APPLY=1`；两者均使用独立输出目录。早期量化列表采集使用 `-DTS_R16_REPLAY_QUANT=1`。

```bash
corpus=../HHI_TS_pred/runs/ts_rule_lab_20261026/corpus
python3 scripts/ts_r16/vectors.py "$corpus" --components > runs/ts_amp/vectors_repeat.txt
TS_FIXED_PREDICTOR=r16_median runs/ts_amp/replay_budget/TsR16Replay \
  < runs/ts_amp/vectors_repeat.txt > runs/ts_amp/median_repeat.native
(cd lean && lake env lean --run CheckR16.lean < ../runs/ts_amp/median_repeat.native)
python3 scripts/ts_r16/screen.py "$corpus" runs/ts_amp/rank2_repeat.csv --rank2 \
  --evidence runs/ts_amp/corpus_counts_repeat.csv
```

新三版的实编源码分别为 `15c643c`（R16-12）、`6566c5b`（R16-13）、`59fba81`（R16-14）。三帧新门控及两个父方法的配对阶段为 `dev-pps-r8`；完整 D 的执行阶段为 `race-incumbent`、`race-pps-r8`，两者和已核验 Current 汇入 `pps_r8_race150`。将这三份实编目录与稀疏及 PPS 九帧目录保持分开。二次中断分别对应 `runs/ts_amp/interrupted_before_1657` 和 `runs/ts_amp/interrupted_before_1921`，完整测点以已通过的编码、解码、散列和成功标记为准。以下入口在工作树根目录运行，状态栏的 POC 是已写入日志的行数。

```bash
python3 scripts/ts_r16/checkpoint.py
python3 scripts/ts_r16/run_stage.py dev-pps-r8 --dry-run --output runs/ts_amp
python3 scripts/ts_r16/run_stage.py race-pps-r8 --output runs/ts_amp --jobs 2
python3 scripts/ts_r16/results.py pps_r8_race150 --out runs/ts_amp/recheck_race_gate
```

本机这次恢复使用 `runs/ts_amp/after1921.py` 调度三项有限阶段，`watch_panels.py`、`finalize_r16.py`、`remaining_parent_costs.py` 负责已登记数据的核验。编码进程已停止而有新中断文件时，可用 `checkpoint.py --snapshot runs/ts_amp/interrupted_新时间` 另存部分数据，再按原公开程序从头恢复同一阶段。已完成的相同身份点由原批处理脚本复用。若已有一个对应编解码批次在运行，可用前述只读状态入口查看。[阶段和程序身份](results/r16_spatial/catalog.json) · [完整测点的重建与表格审计](../../scripts/ts_r16/audit_results.py)

R16-14 与等价实现使用独立的 `release_v9`、`release_pair_v10`，主分支源码基线与程序 SHA256 在冻结目录。按所需阶段使用相同输入、不同的输出根。以下示例可复算短样本和固定 QP 分解。正式长度对应 `race-incumbent`、`race-pps-r8`、`race-pair14`。

```bash
python3 scripts/ts_r16/run_stage.py dev-pps-r8 --jobs 2 --dry-run
python3 scripts/ts_r16/run_stage.py dev-pair14 --jobs 2 --dry-run
python3 scripts/ts_r16/checkpoint.py
python3 scripts/ts_r16/verify_pairs.py --raw runs/ts_amp/replica_pair_probe --out runs/ts_amp/replica_pair_check.json
python3 scripts/ts_r16/parent_masks.py --reports runs/ts_amp/re1_received_1824 --out runs/ts_amp/replica_masks
python3 scripts/ts_r16/ce_complexity.py --next10 runs/ts_amp/next10_received_1851 \
  --re1 runs/ts_amp/re1_received_1824 --re2 runs/ts_amp/re2_received_1851/rd-points.csv \
  --out runs/ts_amp/replica_complexity
```

本机这批的 `after_pair.py` 在三组既定占用释放后最多取得两个物理核，并核验两条开发序列、再编码完整 RaceHorses；`final_group_tests.py` 在已核验实流上重放分组机会。完成全部有限编码和观察后，`finalize_r16.py` 才进入单核运行的交错计时及最终复算。上述三个本机调度器保存在 `runs/ts_amp/`。检查路径、参数、有限阶段和各表的普适入口可见 [阶段执行脚本](../../scripts/ts_r16/run_stage.py) · [结果复算与计时审计](../../scripts/ts_r16/audit_results.py)。

R16-12 的这次独立全长复编使用原冻结 v7。两个 C/E 高 QP 子集各有一次同机 Current QP37，须与站点修复归档逐值相符。复算以已验收 RE1 的完整 R8-17 为第二个直接对照，单列完整曲线中本机门控程序编码的点数与复用的已测父点，低点在新方法原始工作簿中留空。复现这部分使用以下阶段。已测输入的编码、解码、构建身份和 SHA256 由制表入口重新查验。本机的有限调度器为 `runs/ts_amp/pps12_after_release.py`，继续既定阶段时可读取 `pps12_full_workflow.log` 查看已释放的资源。[实验目录和工作点](results/r16_spatial/catalog.json)

```bash
python3 scripts/ts_r16/run_stage.py bubbles-pps12 --jobs 2
python3 scripts/ts_r16/run_stage.py racec-pps12-high --jobs 2
python3 scripts/ts_r16/run_stage.py racec-control37 --jobs 1
python3 scripts/ts_r16/run_stage.py johnny-pps12-high --jobs 2
python3 scripts/ts_r16/run_stage.py johnny-control37 --jobs 1
python3 scripts/ts_r16/pps12_full.py ce --out runs/ts_amp/recheck_full_ce_pps12
```

冻结的等价实现可在本机用同一工具链重建。取 `58177089` 的 `CABACReader.cpp` 重新生成目标文件，再与未改变的发布版对象链接，得到的 EncoderApp 和 DecoderApp 均与实际测点使用的程序逐字节相同。后续两项私有观察改动使该翻译单元 29 处错误诊断的源码行号改变。在相同发布宏下，规范化这 29 个行号后，两个版本的整份预处理文本相同。这一复验覆盖从 `f052506` 到 `8f8a70d` 的私有观察更新。复验版本在 BasketballPass QP27、BQSquare QP32 各实编三帧，与冻结版的字节、每帧比特、十六进制 PSNR、MD5 和双向交叉读回均相符。原始记录保存在 `runs/ts_amp/frozen_repro_2141/`。下面命令使用新的输出目录。[复编指纹和六份日志](results/r16_spatial/pair_rebuild.json)

```bash
taskset -c 3 python3 scripts/ts_r16/rebuild_pair.py \
  --raw runs/ts_amp/repeat_pair_build --out runs/ts_amp/repeat_pair_build_identity.json
```

## TS-RDOQ 跨组预算的筛选条件

这一项只考察普通 TS、BDPCM 关闭、已完成一个非末尾系数组后的状态传递。现行 R8-17 经 `xGetICRateTS` 在每个位置扣除试算的常规 bin，同时在保留或清零 CG 后用 `replayRateCG` 另算该试算的双遍语法预算。两种预算在后续 CG 仍容许常规语法时若有差异，直接把回放余量交给下一 CG 可能改变幅度映射在 RDOQ 的估价。对照固定为原 R8-17；如实际引入搜索改动，还需以 Current 的同项修正做独立对照。

先限定已定量化值和相同 CG 入口，按原始 `<4`、`4..7`、`≥8` 分支、最后显著性推断及整组清零，对照双遍的组出口。两值都小于 4 时，后续冻结预算均走旁路。先证明可再次进入常规路径的差异条件，并在已有真实幅度和原生组边界上检查。再在 BasketballPass、BQSquare 的原 R8-17 量化试算中核对实际两份计数，区分所有试算与真正发进码流的 TU。只有两个开发序列都有触发且产生实际不同的量化结果才增加公开编码分支；出现结构性严格上界且真实试算缺乏触发时，保留观察和反例。解码、语法定义和映射候选在这一筛选期间沿用原方法。[量化试算](../../source/Lib/CommonLib/QuantRDOQ.cpp) · [完成 CG 的语法回放](../../source/Lib/CommonLib/TsRateReplay.h)

### 组内提前进入旁路的独立对照

已读回 R8-17 开发码流的 4,745 个 CG，以及九帧两个 C/E 序列的 6,407 个 CG。开发片段 3,638 个非末组边界中只有 BQSquare 的 13 个在预算数值上不同，全部已低于 4。独立两序列的 5,523 个同类边界均相同。对相同入口和最终秩，Lean 已证明，离开 CG 后仍可进入常规语法的预算分歧，当且仅当该组前 n 项均为 0、末项秩至少为 2、入口恰为 n+7。此时逐点估计余 4，原生双遍余量小于 4。该定理覆盖原实现的推断显著性和两个预算阈值。[组边界规格](../../lean/TSPred/QuantBudget.lean) · [开发数据](results/r16_spatial/quant_budget_chosen_dev/per_sequence.csv) · [独立数据](results/r16_spatial/quant_budget_chosen_independent/per_sequence.csv)

同一批真实组内的估计路径存在另一类偏差。BasketballPass、BQSquare 真正仍在第一遍、但现有顺序估价已走完全旁路的非零位置分别有 11、135 个，Johnny 和 RaceHorsesC 分别有 1、15 个。基于该证据，冻结一项仅修改编码端的试验。当原估价余量已小于 4、真实第一遍在本位置前仍至少余 4、该余量又小于“此前位置的第二遍 gt 开销 + 4”时，本位置对任意当前和后续幅度在显著 CG 中都必为 cutoff 2。试验只对这些位置采用原生 CF2 打分。候选幅度列表和原近似计数的后续扣减规则沿用现有实现；同步维护由已选幅度确定的第一遍、gt 和 CG 清零状态。全零 CG 仍保留原始组决策。用 Current、Current 加修正、R8-17、R8-17 加修正四臂检验，所有方法使用同一解码语法与原生估计器。先完成两条开发序列的四 QP 三帧比较。如果联合方案不能在开发集平均超过独立 R8-17，先查分量、量化决策和两因素交互；进入长期评测须有额外独立证据。已查看的四条短码流属于路径诊断数据。新的留出内容固定为 PartyScene、FourPeople 的前九帧，依筛选结果决定是否实编。独立完整 RaceHorses 的原始预算采集使用已预定的完整码流。

### 原生量化器、Lean 规格与开发编码

R8-17 的原生试算重编覆盖两条开发素材的 QP22/37。4,397,484 个非末组出口中有 118,238 个数值不同，可影响下组语法分支的出口为 0。四条重编码流及逐图比特和重建与原程序相同。Lean 重放了 1,421 组真实试算源码状态，并拒绝一条故意改坏的余量。按照先前登记的条件，结束跨组余量替换试验。[各序列计数](results/r16_spatial/quant_budget_dev/per_sequence.csv) · [源程序、定理和重编身份](results/r16_spatial/quant_budget_dev/identity.json)

组内修正从 `77e6d7a` 编译。生产开关为 `JVET_BJUT_TS_R16_RDOQ_CF2=1`，只影响 Current 和 R8-17 的普通 TS-RDOQ。控制条件只读该量化试算中已经选好的前缀。满足条件时，调用项目原有的第一遍估价器，各有序候选保留原失真、sign、上下文、Rice 和同价取舍。选定 q 后更新真实第一遍余量和 gt 数；整组舍弃时回到组入口。实际提交的零系数扣显著性，先不做幅度映射。编解码双方沿用相应父方法的语法，新增码流信令开销为 0。启用程序的编码与解码 SHA256 分别为 `8d1ae8338922afadfb8a30cfec205bca500893e21eb69c84e5d3550a7e7ffed9`、`24be13e3f7876cdb76ca619ab8ad4e792cf9a0599acfefc24f74a0950d117b87`。[生产预算更新](../../source/Lib/CommonLib/TsR16QuantBudget.h) · [阶段与程序身份](results/r16_spatial/catalog.json)

Lean 的 `certified_cut` 对每个使最终 CG 显著的合法后缀证明这里的真实 cutoff 必为 2；`next_group` 和 `rollback` 分别处理保留和舍弃的组。该定理的目标为语法路径判定。局部代价使用现有分数比特估计，整 TU 仍允许在后续决策中被舍弃。用原生 reader 的两个实际遍终点和编码端同一个前缀类，核过两种父方法的 16 条码流。9,238 个 CG、147,808 个位置中共 500 个满足新条件，500 个位置均读为 cutoff 2，其中 282 个非零。翻转记录中的触发位后，Lean 差分检查失败。开发四臂实编另行登记。[已检查的 Lean 定理](../../lean/TSPred/CertifiedCF2.lean) · [真实分支回放](results/r16_spatial/cf2_state_dev/per_sequence.csv) · [16 条码流与原生观察程序指纹](results/r16_spatial/cf2_state_dev/identity.json)

组内修正的构建示例使用仓内既有 Release 配置。外置产物和原始码流各占用独立目录。默认关闭的构建使用完全相同参数并省略该新增宏；四臂分别使用 Current、Current+修正、R8-17、R8-17+修正。

```bash
cmake -S . -B build/ts_amp_cf2_v11 -DCMAKE_BUILD_TYPE=Release \
  -DNX2_TOPLEVEL_OUTPUT_DIRS=OFF -DNX2_ENABLE_LINK_TIME_OPT=OFF \
  -DCMAKE_CXX_FLAGS=-DJVET_BJUT_TS_R16_RDOQ_CF2=1
cmake --build build/ts_amp_cf2_v11 --target EncoderApp DecoderApp -j2
(cd lean && lake build TSPred.CertifiedCF2 && lake env leanchecker TSPred.CertifiedCF2)
python3 scripts/ts_r16/run_stage.py dev-cf2 --dry-run
python3 scripts/ts_r16/checkpoint.py --panels dev_cf2_3 pps_r8_race150 pair_exact_race150 --pps12-ce
```

R16-14 按冻结的 v9 程序已完成 RaceHorses 的独立 150 帧四 QP。相对通过修复归档核验的 Current，Y +0.039680%、U −0.404940%、V +0.804679%、6:1:1 +0.079727%。将各 QP 分别替换入参考曲线，依次为 −0.019438%、+0.190133%、−0.029454%、−0.063876%。本机工作点 CPU 秒总和的编码和解码比值分别为 86.95%、87.68%，两组运行的主机负载不同。22:12 的逐点快照位于 `runs/ts_amp/race_gate_completed_2212/`。22:51 完成独立实编的 R8-17 四点，其对 Current 为 +0.067856%。

开发短片的一个编码器按两核池的可用名额暂停和恢复。22:43 核查时发现 Python 批处理的工作线程仍继承旧 CPU 亲和性，已把该工作线程及其编码子进程移至空闲名额。该轮三帧数据记录实际 CPU 秒，墙钟包含等待，严格计时使用另行登记的固定核交错测量。有限调度器 `cf2_spare.py`、`collect_cf2_prices.py` 和 `collect_suffix_prices.py` 保存在 `runs/ts_amp/`。开发面板、真实读回和同状态检查各有独立成功文件。当前测点可通过上述 `checkpoint.py` 查询。

### 同一量化状态下的打分检查

固定两条开发序列 QP22 的 Current+修正和 R8-17+修正：每次触发时保存实际生产打分，在同一输入和有序候选上调用原完全旁路打分器，冻结其它上下文并丢弃影子结果。按分量统计触发、变零、变非零和两种非零幅度之间的改变。从每条码流的各分量、各类选优分层最多取 40 例，将原始幅度、量化步长、整数截断边界、分数比特、两项 double 系数和原生返回值逐项交给 Lean。每个观察程序产生的码流和三帧重建必须与对应冻结程序完全相同。记录单次估价选择及其后续闭环结果，能够区分量化器是否真正使用了纠正的价格和该变化是否传至最终码流。

`CF2Price` 对两个真实分支实现有限或普通 Rice 长度、Q15 价格、零的提前返回、有序候选和 binary64 乘加次序。显著性开销按原程序保留在返回值中。非负有限 IEEE binary64 的位表示按无符号整数排序，Lean 证明给定的候选及初始项中返回值价最低、同价保留先出现者。机器范围和原生浮点比较在每个实际样本单独检查。其结论仅限单次固定上下文的原生近似目标；TS-RDOQ 之后仍执行整组、整 TU 和模式选择。[打分规格](../../lean/TSPred/CF2Price.lean) · [实际状态验证程序](../../lean/CheckCF2Price.lean) · [原生量化调用及采样入口](../../scripts/ts_r16/cf2_price.py)

四条 QP22 影子编码的流、逐图比特、十六进制 PSNR 和重建 MD5 均与冻结的修正版相符。809,345 次命中中 46,191 次改变该次量化幅度，14,465 次变零，3,130 次由零变为非零，28,596 次在两个非零幅度之间改变。原生计数覆盖所有命中的量化试算。另在 2,526 条分层保留样本中，Lean 重建了两个估价分支的有序候选、入选幅度、分数比特、binary64 代价与常规 bin 数，1,233 条对应不同的选优。破坏一个最低有效位后检查拒绝了该记录。对 BasketballPass 的 R8-17，QP22 的 83,172 次命中中有 4,557 次改变试算幅度，最终三帧码流仍与原 R8-17 相同。它的四点收益全部来自 QP27。BQSquare 则在 QP22/27/37 的单点替换分别为 +0.005095%、+0.057821%、+0.105395%。[全数计数](results/r16_spatial/cf2_trial_prices/per_component.csv) · [逐样本输入](results/r16_spatial/cf2_trial_prices/sample.csv) · [原生身份与内核检查](results/r16_spatial/cf2_trial_prices/identity.json) · [单点闭环曲线](results/r16_spatial/dev_cf2_3/qp_bdrate.csv)

### 两种映射与组内估价的四臂开发实编

同一对开发序列各取三帧、四 QP，16 个新增修正点与 16 个原生父点构成完整四臂。Current 单用纠正后，BasketballPass 和 BQSquare 分别为 +0.011253%、+0.198950%。R8-17 加纠正直接对原 R8-17，分别为 −0.337252%、+0.167148%，两序列等权 −0.085052%。直接对修复 Current，新组合两序列为 −0.109412%、−0.276730%，等权 −0.193071%。以下为逐分量重新积分后等权，同时保留该批原始 CPU 秒的总和比值；原程序的实编时主机负载不同。

| 对照与试验 | Y | U | V | 6:1:1 | 编码 CPU | 解码 CPU |
|---|---:|---:|---:|---:|---:|---:|
| Current 对 Current+修正 | +0.06306% | −0.24258% | +0.70506% | +0.10510% | 108.58% | 112.64% |
| Current 对 R8-17 | −0.14699% | −0.12516% | +0.19753% | −0.10120% | 155.84% | 145.94% |
| Current 对 R8-17+修正 | +0.01292% | −0.99440% | −0.62771% | −0.19307% | 116.68% | 109.14% |
| R8-17 对 R8-17+修正 | +0.16125% | −0.86337% | −0.78456% | −0.08505% | 74.87% | 74.79% |

32 条流用另一版本的相同语法解码，96 帧 MD5 全部相同。新程序的已提交 TU 中，两种映射合计 8,758 个 CG、140,128 个位置，476 次认证全部与真实 CF2 遍界一致。六组编译开关组合符合预期，整数界定理已通过内核复检。[原始点](results/r16_spatial/dev_cf2_3/rd_points.csv) · [逐序列](results/r16_spatial/dev_cf2_3/sequence_bdrate.csv) · [四臂同 QP 交互](results/r16_spatial/dev_cf2_3/factorial_qp.csv) · [真实新流遍界](results/r16_spatial/cf2_changed_dev/per_sequence.csv) · [交叉解码及开关](results/r16_spatial/cf2_cross_dev.json)

开发直接比较满足预定的平均改善条件，同时出现 BQSquare 的 Y 退化，故进入事先登记的 PartyScene 与 FourPeople。每条各九帧、四 QP，两个原父程序配置和两个对应修正均独立实编，共 32 点。复用源码和数据维持相同配置，用原父流和新流双向核验。这个阶段检验跨素材保持情况；进入更长阶段需要留出集呈现可复现的直接收益。恢复入口为 `run_stage.py held-cf2-parents`、`run_stage.py held-cf2-new` 和 `results.py held_cf2_9`。本机用已列名、限时的空闲核调度，宏、内容、QP 和回执独立存放。[有限阶段与指纹](results/r16_spatial/catalog.json) · [本机空闲核调度](../../scripts/ts_r16/spare_stages.py)

### 完整 RaceHorses 对照与误差随帧数的变化

用 R8-17 自己的四个实测点直接积分，R16-14 的 Y +0.013206%、U −0.481935%、V +0.498588%、6:1:1 +0.011986%。编码 CPU 秒 99.78%，解码 103.62%，为各点各次实编原始时间总和之比。两条低 QP 流在 150 帧内分别与父流字节相同。两个高 QP 均到 POC 40 才首次改变重建，单点替换 QP32 为 +0.054019%、QP37 为 −0.042106%（四舍五入）。按前 32、64、96 和完整 150 帧分别积分，结果为 0.000000%、−0.045598%、−0.044245%、+0.011986%。因此保留正式对照 R8-17。四条门控成流均用各自被选父方法交叉读回，1,265 条真实状态通过 Lean 核对。[完整逐分量和计时](results/r16_spatial/pps_r8_race150/sequence_bdrate.csv) · [逐 QP](results/r16_spatial/pps_r8_race150/qp_bdrate.csv) · [图像变化](results/r16_spatial/pps_r8_race150/picture_differences/per_point.csv) · [前缀积分](results/r16_spatial/pps_r8_race150/windows/curves.csv) · [两端语法与散列](results/r16_spatial/pps_r8_full_verification.json)

等价双候选实现于 23:11 完成相同 RaceHorses 四 QP 的独立全长编码。v9、v10 的 600 幅图像逐图比特、十六进制 PSNR、三分量散列和四条码流字节均相同，双向交叉读回共 1,200 幅图像。Y/U/V 及 6:1:1 的直接 BD-Rate 都为 0%。同一批原始测点的编码与解码 CPU 秒比为 98.1749% 与 98.3455%，负载随两次启动时间而变。固定核交错计时独立登记。[等价流和读回](results/r16_spatial/pair_exact_race150/equivalence.json) · [直接曲线及原始时间](results/r16_spatial/pair_exact_race150/sequence_bdrate.csv) · [逐图分量](results/r16_spatial/pair_exact_race150/picture_differences/per_point.csv)

另用同一序列已实编的 Current 低 QP、中值高 QP 四条流组成 R16-12，再逐条用 R16-12 解码。这个既定组合在完整 150 帧相对新实编 R8-17 为 Y −0.026242%、U −0.445012%、V −0.204612%、6:1:1 −0.100884%；相对新实编 R16-14 为 −0.110501%。该组的时间来自所选父编码工作点。BlowingBubbles 的独立门控程序四点正在实编。完整 RaceHorses 的原生 R8-17 流上，18,460 个非末组出口没有出现跨组预算数值分歧。组内全部替换为 R8-11 在原 R8-17 系数和冻结 Q15 表上增加 200.699 个估计比特；此前登记的非零否决条件增加 23.437 个。要求码率和三分量 PSNR 同时支配的事后挑选在该序列四点均未改变选择。[完整父流与不同对照](results/r16_spatial/pps12_vs_parents_full/sequences.csv) · [组出口](results/r16_spatial/quant_budget_chosen_race150/per_sequence.csv) · [真实秩价格](results/r16_spatial/parent_costs_race150/per_sequence.csv) · [严格支配条件](results/r16_spatial/dominance_race150/groups.csv)

独立完整 R8-17 在 21,892 个 CG 上重放了先前两种历史规则。仅用上一组的选择少 0.053 个估计比特，保留最近一次非等价选择少 2.705 个。在本组按上一个分歧系数的秩更新反而多 7.001 个；25 个组出现至少两次分歧，能在第一次分歧后观测的独立位置只有 29 个。已见七序列选出的单独 QP32 切换规则在该独立序列直接对 R8-17 为 +0.054019%。两父等价快算的原生和 Lean 核验另含 4,088 个真实解码状态，其中 1,113 个进入二选一。继续保留这些观察的原始正负值。[跨组规则](results/r16_spatial/group_parents_race150/per_sequence.csv) · [最近有效组](results/r16_spatial/group_memory_race150/per_sequence.csv) · [组内规则](results/r16_spatial/within_group_race150/per_sequence.csv) · [单点迁移](results/r16_spatial/mask_race150/groups.csv) · [等价计算](results/r16_spatial/binary_pps_full.json)

### 利用尚余扫描位置的另一项筛选

上一项只改变原估价已进入完全旁路的位置。另有一个可检验的假设：原估价仍使用两个常规遍（余量至少 8）时，已知还有多少扫描位置就可能确定第二遍到不了当前点。设此前第一遍余量为 f、此前第二遍实际 gt 数之和为 g、包含当前位置在内尚有 k 项。在最终显著组内，第一遍如能走完整个后缀，至少还要付 k 个 bin；前缀全零时最低还多付 1 个。若第一遍中途耗尽，第二遍入口也低于 4。在能进入当前第一遍的前提下，检验这一界是否精确判定“对所有可能的显著后缀都只能走 CF2”。它只使用已恢复的前缀与扫描几何。

先在已有四 QP 两个开发序列的冻结 Current 和 R8-17 reader 记录上比对实际两遍终点，计数旧估价仍 ≥8、新判据触发且映射幅度 ≥2 的位置。只有两个开发序列都出现这种较大非零幅度，才值得用原父量化器的相同候选和相同上下文做影子打分；若两条都有实际改变的最优量化幅度，再开展公开编码测试。新条件与现有完全旁路修正对应的旧估价区间互斥，两种修正须有各自独立的开关或程序，先保留父方法对照。适用性、必要性、原生状态、实际编码收益分别登记。

在 16 条原父码流上，旧估价为 CF10 的位置有 46,794 个，原生仍为 CF2 的位置有 3,776 个。仅依赖前缀和剩余长度可预先确定其中 569 个，其中 242 个非零、113 个映射幅度 ≥2。对 R8-17，BasketballPass 和 BQSquare 的 ≥2 计数分别为 4 和 57，对 Current 分别为 3 和 49。四种情况均通过预定的原生筛选。Lean 证明 `forced_iff` 给出充要条件，其反向用“此前已有非零则剩余全零，否则仅末项为一”构造可达到界的合法后缀。已对照全部 147,808 个位置，删改一次原生第二遍终点即被拒绝。下一步的四个 QP22 影子编码提交原 CF10 选出的 q，逐字节对照冻结父程序，单独记录按 CF2 会选出的幅度和两侧实际 double 代价。[充要性与可达性](../../lean/TSPred/SuffixCut.lean) · [两种父方法的分项统计](results/r16_spatial/suffix_cut_dev/per_sequence.csv)

随后在独立完整 RaceHorses 的两个原父方法、四个 QP 上重放同样两个判据。8 条码流、1,200 帧覆盖 45,757 个 CG、731,536 个位置。原估价已旁路的规则共命中 123 个位置，其中映射幅度 ≥2 的有 27 个。原估价 CF10 的规则共命中 212 个位置，其中映射幅度 ≥2 的仅 10 个。对 R8-17 后者在两开发片段为 61/75,920，在该完整序列为 5/350,068。这一覆盖率差异限制了从开发片段外推整体收益的依据，最终积分仍取决于实际编码。冻结源码头文件已在私有重编中复原。[完整段旁路判据](results/r16_spatial/cf2_state_race150/per_sequence.csv) · [完整段 CF10 判据](results/r16_spatial/suffix_cut_race150/per_sequence.csv)

### 公开的早期 CF10 估价修正

四次 QP22 原父轨迹回放完成，两种开发素材均改变同一真实量化状态下的优胜幅度。1,019,939 次命中中，19,122 次换幅度，其中 4,706 次变零，14,416 次在非零幅度之间变化。BasketballPass 的 Current 和 R8-17 分别改变 2,830、2,170 次，BQSquare 分别为 8,233、5,889 次。影子试算保留原 CF10 结果和预算；四条三帧流与原父程序的字节、逐图比特、十六进制 PSNR 和 MD5 全部一致。Lean 对 2,067 个分层样本逐个重算两个价格路径、候选次序、优胜幅度、代价和 bin 数，798 个样本的优胜幅度不同。[全数计数](results/r16_spatial/suffix_trial_prices/per_component.csv) · [同一原生状态的双侧价格](results/r16_spatial/suffix_trial_prices/identity.json)

因此实现在 `1b23300b633dcb4ddcbfcd26dc3fe64ae0481be4`，独立默认关闭宏 `JVET_BJUT_TS_R16_RDOQ_SUFFIX_CF2`。原估价 ≥8 时，经严界认证才临时用 CF2 价格。在原顺序估计器中，按新优胜幅度的映射秩 m 记账，把 min(4,⌊m/2⌋) 加回该候选的第一遍 bin 数，保留其原本的显著性推断。另一路真正的前缀余额随实际选择更新，整组被清零时回滚。这项改动只作用于编码器内的普通 TS-RDOQ；语法和解码端模式来自各自的 Current 或 R8-17 父方法。公开四臂单独关闭晚期 CF2 宏。[生产整数实现](../../source/Lib/CommonLib/TsR16QuantBudget.h) · [包含真实优胜者的扣费定理](../../lean/TSPred/SuffixPrice.lean)

用发布头文件重放 16 条开发父流的每一组，逐位置核对认证掩码、reader 两遍终点和顺序预算出口，并用先前两侧打分的 4,134 个真实获选幅度核对扣费。其中 2,067 个原 CF10 优胜者直接比对原生返回的完整 bin 数。独立 RaceHorses 两个父程序各四条全长码流采用相同逐位置核验。程序分别破坏一个掩码位和一个优胜者扣费，检查均拒绝。[开发与原生算术](results/r16_spatial/suffix_native_dev/identity.json) · [完整段原生掩码](results/r16_spatial/suffix_native_race150/identity.json)

开发矩阵为 BasketballPass、BQSquare 各三帧、四个 QP，两个冻结父方法与各自一组早期修正。新增 16 点另保存到 `dev/suffix_cf2`。独立检查两个改进侧的码流与父解码器双向兼容，并用新流重新测实际认证位置。由于完整 RaceHorses 的原 R8-17 只出现 5 个获认证的大秩位置，且先前开发码率主要来自首张 I，本次把扩展条件定为相对原 R8-17 在两个开发片段均无 6:1:1 退化、至少一个严格改善。达到条件后再检验独立内容；两点都无变化则仅保留该机制的局部结论。此门槛在早期修正公开实编出数前冻结。

12 月 9 日 10:31，这组开发实编、父程序交叉解码和原生终点核验完成。32 个实测点无补点，双向交叉解码 96 幅。早期修正两种配置的真实输出合计 8,766 组、140,256 个位置，生产前缀条件命中 587 次，全部与真实 CF2 终点一致。单独列出的旧旁路判据同流记录用于恢复 CG，按早期判据计数时以新生产头文件的掩码为准。九种开关组合的编译接受或拒绝符合定义。[整组实测](results/r16_spatial/dev_suffix_cf2_3/rd_points.csv) · [早期掩码](results/r16_spatial/suffix_native_changed/identity.json) · [原生成流及交叉读回](results/r16_spatial/suffix_cross_dev.json)

| 父程序 | 三帧开发序列 | Y | U | V | 6:1:1 | 编码 CPU | 解码 CPU |
|---|---|---:|---:|---:|---:|---:|---:|
| Current | BasketballPass | 0 | 0 | 0 | 0 | 108.86% | 109.43% |
| Current | BQSquare | +0.085750% | −0.574517% | +1.096644% | +0.129578% | 108.78% | 108.65% |
| R8-17 | BasketballPass | −0.062919% | −0.181610% | −0.776143% | −0.166908% | 78.08% | 73.54% |
| R8-17 | BQSquare | +0.136769% | +0.754774% | +1.623427% | +0.399852% | 93.12% | 89.74% |

早期修正相对 Current 和 R8-17 各自的平均 6:1:1 为 +0.064789% 和 +0.116472%。R8-17 的 BasketballPass 变化全部在 QP27，BQSquare 单点替换 QP22 为 −0.024075%，QP32 为 +0.421411%。在 R8-17 修正流中，BasketballPass 和 BQSquare 分别有 19、308 个早期认证位置。BQSquare 的 QP32 单点 V 退化达 +1.431772%。修正两组的 CPU 秒来自不同批次和恢复前后的现场负载，只作原始开销记录。早期修正没有通过两素材扩展门槛，结束公开扩测。依赖相同定价机制扩大范围的条件秩扩展也暂缓。[逐序列](results/r16_spatial/dev_suffix_cf2_3/sequence_bdrate.csv) · [单点替换](results/r16_spatial/dev_suffix_cf2_3/qp_bdrate.csv) · [四臂交互](results/r16_spatial/dev_suffix_cf2_3/factorial_qp.csv) · [首个差异](results/r16_spatial/suffix_onset_dev/first_difference.csv)

### 映射秩对价格界的影响

真实打分的两条常规路径对映射秩 0 和 1 返回完全相同的分数比特和 bin 数。由此提出一个可单独检验的条件。若只要求“所有可能改变价格的秩必走 CF2”，可把后缀最低开销按当前候选秩至少为 2 来计算。当前显著性、符号、greater1 和奇偶的开销加上随后位置的最低显著性开销构成界，最后一个位置的推断标志单独处理。这样即使低秩的真实遍界仍可能是 CF10，使用 CF2 对整份有序候选的定价也可能逐项成立。

先证明给定前缀后该条件对所有秩至少为 2 的合法补全是充要的，并接到实际量化器的整数率与选优目标。在冻结的两条开发序列和全长 RaceHorses 的两种父流上，只统计旧估价 ≥8、前一项不命中时新覆盖的实发秩，同时保留低秩真实走 CF10 的次数。若 R8-17 在开发和全长素材中都有新增的实发大秩，再根据早期 CF10 修正的闭环效果与可用编码预算判断是否值得扩展公开试验。这里只复用已经编码的码流。

对余下 n 个位置，当前秩至少为 2 的最低第一遍开销为 n+4，仅在 n=0 且当前显著性可推断时为 3。取当前秩 2、其后全零可达到下界。Lean 证明了前缀判定对所有此类补全的充要性，也证明对每个候选可有不同后缀时，使用 CF2 会得到与逐候选按真实遍界定价相同的整数费率、bin 数和既有 binary64 选优。CG 清零仍单独比较。R8-17 上，按前述顺序，BasketballPass、BQSquare 和全长 RaceHorses 新覆盖的实发秩至少为 2 的位置分别为 6、74 和 22 个。全长新增 693 个位置中，460 个的真实遍界为 CF10，均为低秩。这里能证明价格相等，无法将这些低秩位置计作真实 CF2。该扩展已留作早期 CF10 修正的独立后续依据。[价格与选优定理](../../lean/TSPred/RankCut.lean) · [开发覆盖](results/r16_spatial/rank_cut_dev/per_sequence.csv) · [完整段覆盖](results/r16_spatial/rank_cut_race150/per_sequence.csv)

### 第三遍 Rice 余值的因果映射筛选

另检验一个直接作用于幅度逆映射的假设。同一 CG、同一实际 cutoff 内如相邻两个已发送余值有相同的较大 Rice 商，则下一项沿用该商可能节省旁路位。保留低 rice 位，只交换该预测商与第一个可用商。CF2/CF10 使用商 0，纯旁路用商 1 以保留零和符号出现条件。两端只按还原的原余值更新，CG 入口和 cutoff 改变处重新开始。若交换的另一端超过本位置共同合法的幅度上限则保持原值。预先固定“两次相同”与“只用上次”的消融。两种都使用 R8-17 父流，不拟合阈值。

先在真正的第三遍记录送进 Rice 解码器的 cutoff、参数、初始幅度、余值及实耗 EP bin 数。用相同位深和原始符号顺序比较两种重排各自增加与减少的位数，按序列、QP、分量、cutoff 分开。开发为 BasketballPass 和 BQSquare 三帧，复核为 RaceHorsesC、Johnny 九帧及 RaceHorses 全长 150 帧。在两条开发素材都严格降低余值位数且全长及保留片段有独立支持时才考虑重编。此处固定 q 和第一、二遍的语法，需另行检查量化反馈后才能得出闭环判断。

两次相同商的置换在 BasketballPass 与 BQSquare 分别改变 2、19 个余值，净增 0、4 个 EP bin。只用上次商分别多 8、106 个。九帧 RaceHorsesC 和 Johnny 的两次相同方案分别少 3、多 1 个，全长 RaceHorses 少 1 个。开发的两条均未严格减少，结束这项置换。Lean 证明有界置换、自逆、纯旁路零保留、解码后的历史状态和原始幅度还原。20 条冻结 R8-17 流由私有读码器逐图读回，实际 EP bin 逐事件与项目原有编码端估价器、Lean Rice 长度相等。首次读码尝试使用的 `getNumBitsRead()` 在关闭 tracing 的构建中不计 FIFO 字节补充，已隔离其输出，正式记录改为逐次捕获原生 decodeBinEP/decodeBinsEP 事件。[开发原始计数](results/r16_spatial/rice_tail_dev/per_sequence.csv) · [留出片段](results/r16_spatial/rice_tail_independent/per_sequence.csv) · [完整段](results/r16_spatial/rice_tail_race150/per_sequence.csv) · [双端状态与证明](../../lean/TSPred/RiceTail.lean)

### TS 幅度余值的码长模型

上述重排只碰到少数较大的商，未能缩短常见小幅度的码字。项目常规 TS 的第三遍用 k=1 起始，即使余值为零仍耗 2 个 EP bin。新的筛选比较直接改变余值到码字的映射，在原生截断 Rice 码中使用原参数 k 或相邻的 max(0,k−1)。参照为现有 R8-17。候选一固定使用较小参数。候选二在同一 CG、同一 cutoff 内比较所有先前已还原余值在两种参数下的累计实际码长，只有较小参数严格获胜时才选它，同价用父参数。开头用父参数，各次更新均只用还原的同一原余值，第一、二遍和符号保持其既有语义。

在上面五条序列的相同完整事件上重新按两种映射逐个计算，并用原生编码器和解码器往返检查包含 k=0 的码字。若开发 BasketballPass、BQSquare 均严格节省、另外两条九帧和完整 D 的总体现象支持，才登记公开闭环分支。两者都达到时，以开发两条各自节省的原始 EP 比例等权择优，同值取固定参数。正式进入公开码流后先将语法改动和 TS-RDOQ 价格改动单独消融，比较修复 Current 与 R8-17 两种幅度映射。[父流原始 EP](results/r16_spatial/rice_tail_dev/identity.json)

五条序列的原生成对打包初检中，固定降低参数在两个开发片段分别多 6 和 321 个 EP bin，自适应降低分别多 1 和 0 个。两者均未达到开发门槛。原生代码还有一个与数据拟合无关的差别。进入过第一遍时，一个余值单位是两个映射幅度单位；纯旁路时一个余值单位就是一个原始幅度单位。因此原软件在这两种情况下虽使用相同 k，对应的幅度步距相差二倍。据此单独登记两种等步距构造。在普通 TS、父 k=1 的目标配置上，一种只把纯旁路的 k 提高一，保留常规路径。另一种只把常规路径的 k 降一，保留纯旁路。它们各自使两种路径在其所处理的幅度域有相同的名义步距，普通 R8 秩映射本身仍可能是不连续的。先完成五条已查看素材的真实码字回放。要求两个开发序列均严格省位，且其它三条合计省位；若两种均达到则按开发两条节省比例的等权平均择优。已有五条均作为筛选证据。对保留方法，新的独立固定 q 检验使用 PartyScene、FourPeople 的原 R8-17 九帧工作点。公开闭环先用开发两条作两种父映射、语法和量化的独立对照。

20 条真实父流的 1,914 个第三遍余值分别以五种策略打包，再用原生 CABAC 从包中读取每个值。Lean 逐一复算 9,570 个真实码字的参数、长度、前缀和后缀位样。另对 2,190 个原语边界样本的 10,950 个码字做同样核验。边界样本覆盖完整 Rice 输入范围，包含未在视频中出现的值。Lean 已证明前缀截断时的余值可逆、合法后缀可放入指定位数，以及历史累加选用的是此前余值上码长较短的参数。单独改变的码字位被拒绝。

| 余值策略较父方法的 EP bin 增量 | BasketballPass 三帧 | BQSquare 三帧 | RaceHorsesC 九帧 | Johnny 九帧 | RaceHorses 150 帧 |
|---|---:|---:|---:|---:|---:|
| 全部降低 k | +6 | +321 | −8 | +3 | −69 |
| 按此前码长选择是否降低 | +1 | 0 | −16 | +1 | −15 |
| 仅纯旁路提高 k | +19 | +289 | +37 | +1 | +72 |
| 仅常规余值降低 k | −11 | +1 | −3 | +3 | −56 |

单改常规路径在完整 RaceHorses 节省 56 位，BQSquare 多 1 位；单改纯旁路五条都多用位。两种等步距方案均未达到预定开发门槛。全长 RaceHorses 的 R8-17 四个 QP 合计只有 255 个实际余值，其中 QP32 和 QP37 均无此类语法。在该冻结 q 下，全部原余值也只占 613 个 EP bin。保留这些码字和完整面积数据，结束对同一余值总体的参数搜索。[开发逐点逐分支](results/r16_spatial/rice_codes_dev/per_point.csv) · [独立九帧](results/r16_spatial/rice_codes_independent/per_sequence.csv) · [完整段](results/r16_spatial/rice_codes_race150/per_sequence.csv) · [原生打包、码字位样和证明](results/r16_spatial/rice_codes_race150/identity.json)

### 在同一帧间分量上比较两份实际量化结果

晚期 CF2 修正可以改变数千次局部幅度选择，但在 BasketballPass QP22 未改变最终三帧。需要检查损失来自量化器本身，还是来自纠正后的幅度与原分量级模式决策的交互。冻结 BasketballPass QP27 和 BQSquare QP37 各三帧。这两个已查看的开发点分别来自四臂实编中 R8-17 直接改善和退化的工作点。诊断只覆盖普通帧间预测的独立分量 TS 调用（InterSearch，owner 4），包括亮度和色度。联合色度、BDPCM、无残差和 TSRC 禁用分支沿用父程序。

以未纠正 R8-17 为始终提交的父程序。对该分量的原始量化路径，若有晚期判据命中，则从同一 TU、系数/符号、像素和 CABAC 入口重新运行修正路径。两条路径分别使用原来的逆变换、滤波条件、实测失真、CABAC 估价和零残差竞争。记录相同/不同 q、两臂的 CBF、分数比特、SSE、原生代价及进入 TS 前的最优代价。重新执行父路径并核对 q、CBF、代价和输出。要求两条观察码流、逐图比特和重建均与冻结原父程序相同。在每条素材上均出现不同 q、两臂均有效且新代价同时小于原 TS 及进入 TS 前的最优代价，才考虑将双候选选择单独放入公开编码对照。观察覆盖编码搜索中的全部合格试算；超过当前分量的其它选择仍能淘汰这些 TU。

BasketballPass QP27 的 44,496 次合格帧间分量试算中，143 次在父路径命中认证，8 次产生不同 q，均为亮度。8 次的分量代价都下降，但在这 8 次调用中原先已测的其它变换均更好。BQSquare QP37 的 5,326 次合格试算没有一次命中认证。两条实编更新过的临时状态都完整回放，最终 6 幅图像和两条码流与父程序相同。全部 143 次核对父 q、CBF、绝对值和、分数比特、失真、代价及认证次数；另对前 33 次分量分层试算核对五个像素区与公开 CABAC 状态指纹。Lean 重算 25 个分层样本的两侧 binary64 代价和严格比较。两臂在这些实际样本中均有效。规格另保留非首变换全零时的 MAX_DOUBLE 哨兵。内核证明在这两个已提供的原生代价中择优以及对既有最优值的改善条件。按登记门槛结束这个帧间双候选。[原生全数计数](results/r16_spatial/cf2_owner_dev/per_component.csv) · [双端身份和证明检查](results/r16_spatial/cf2_owner_dev/identity.json) · [可执行目标](../../lean/TSPred/InterOwner.lean)

把四臂开发原始 POC 逐对对齐后，R8-17 的八个工作点中有四条流改变，这四条的码率/PSNR 或重建散列首次分歧都在首张 I 图像。Current 的四条改变流中，三条首次分歧在首张 I，BasketballPass QP22 在 POC 1。开发 R8-17 各点第一张 I 的比特占比，BasketballPass 为 83.5%～92.1%，BQSquare 为 87.5%～97.8%。同一组已完成的 RaceHorses R8-17 码流，取前三张时 I 占 71.49%～85.12%，取前九张时占 37.22%～53.86%，取全长 150 张时占 3.34%～7.49%。这些占比使用项目逐图编码比特，并逐点重算整段码率。后续图片还可能使用不同的重建参考；仅凭后续码率变化无法归因到帧间量化。留出四臂沿用同一逐图核验。[开发首个差异与比特](results/r16_spatial/cf2_onset_dev/first_difference.csv) · [相同完整码流的首帧占比](results/r16_spatial/cf2_onset_dev/race150_I_share.csv)

### 正式榜首差距与原始报表精度

R8-17 和 R8-11 的正式 CE 均值相差约 0.000592 个百分点，实际复杂度不同。检查原始报表能分辨多小的差距。先验证这两种方法 56 个工作点的三个测试 PSNR 均落在四位小数上，再固定同一份修复 Current 和所有码率，只给两个测试方法的 Y/U/V 分别施加方向相反的 0.000049 dB 常量。两种方向均完整重算，逐值验证仍能四舍五入为报告原值。它是同一记录精度下的构造性敏感度试验，不用于更改正式榜次。另用已完成的 D 类码流，将每幅图像原生十六进制 PSNR 还原为 binary64、逐图比特累加，在真实的四点曲线上比较四位表和未取四位的积分。[正式 60 组](results/r16_spatial/re1_received_ce/complete_ce_60.csv)

原始 Test 单元格和统一明细均可对应。两条曲线保持打印值的两种构造中，“R8-17 减 R8-11”的均值差分别为 −0.003950 和 +0.002767 个百分点，显示次序可以交换。这些扰动仅满足表格精度和曲线条件，未对应新码流。正式记录仍为 R8-17 的 −0.132448% 和 R8-11 的 −0.131856%。在有真实逐图记录的 D 类，R16-1 对 Current 的 BlowingBubbles 由四位表 +0.054320% 变为实际逐图累加的 +0.053568%，相差 −0.000751 个百分点；R16-14 对 R8-17 的 RaceHorses 由 +0.011986% 变为 +0.012212%。这两项真实方向一致。现有站点精度适合报告该组最低均值，也应同时报告两个方法的实际时间和逐序列分布。[构造表与工作簿核查](results/r16_spatial/precision/identity.json) · [敏感度](results/r16_spatial/precision/formal_perturbed_means.csv) · [实流逐点](results/r16_spatial/precision/native_points.csv) · [未取四位的积分](results/r16_spatial/precision/native_curves.csv)

### 12 月 9 日中断与可恢复运行

00:24 前后本机中断。10:19 检查时原服务均已退出。9 个工作点的 20 个文件及原始 SHA256 存入 `runs/ts_amp/interrupted_before_1019`，另保留原位置移出的文件。包括一条完成了编码、解码日志和完成标记均为零字节的三帧流。所有中断点从第 0 帧重编。BlowingBubbles QP22 在此前两次短时让出编码槽，第三次在记录了 138 幅图像时让给开发试算，随后中断；这些时间不并入重编后的完整点。10 个已完成点先通过程序、输入、配置、回执、双端原始日志和每幅图像散列复核，分别为早期 Current 修正 8 点、R16-12 的 BlowingBubbles QP27 和 RaceHorsesC QP37。

10:21 恢复时，按同一六物理核上限把六路固定到 0/2/4/6/8/10 各一个逻辑核。为已登记任务保留最多 340 分钟的本次活动编码时间；停机时段没有原生作业。采集和固定核复测使用独立收尾服务。恢复入口见目录的 `recovery_20261209_1019`，可用下列只读命令检查各点。执行 `run_stage.py` 时只恢复已经停止且缺少有效完成标记的对应组。压测、观测和正式程序按各自指纹分开。[阶段、时限、原始位置与核对身份](results/r16_spatial/catalog.json)

```bash
python3 scripts/ts_r16/checkpoint.py --panels dev_suffix_cf2_3 held_cf2_9 pps12_bubbles250 --pps12-ce
python3 scripts/ts_r16/run_stage.py dev-suffix-cf2 --dry-run --output runs/ts_amp
python3 scripts/ts_r16/results.py dev_suffix_cf2_3 --out runs/ts_amp/recheck_suffix_dev
python3 scripts/ts_r16/cf2_release.py --suffix --panel runs/ts_amp/recheck_suffix_dev --raw runs/ts_amp/recheck_suffix_cross --out runs/ts_amp/recheck_suffix_cross.json
python3 scripts/ts_r16/recovery_check.py --interrupted runs/ts_amp/interrupted_before_1019 --out runs/ts_amp/recheck_1019.csv
```

### 初始 I 图像的原生亮度变换候选

R8-17 的晚期修正改变四条开发码流，早期修正改变三条，七次的重建首次分歧全部发生在 I 图像。帧间独立分量的试算无法解释这一类首图差异。下一次固定父程序为原 R8-17，固定为与帧间观察相同的 BasketballPass QP27 和 BQSquare QP37 各三帧，只考虑 I 条带内普通帧内亮度 TS（IntraSearch 的 owner 0）。两点均已用于筛选。比较原量化和晚期 CF2 各自得到的整份 TU，保留原有 CU 上下文重置、预计算预测信号、逆变换、样本裁剪、LMCS/BIF 条件、亮度失真及整棵相关语法的原生估价。用真实的在先变换最优值判断竞争关系。若无认证位置则沿用原试算；发生认证时，从同一入口重新求完整修正结果，并强制复原原程序。

统计每条素材上的试算数、两臂有效且 q 改变的次数、严格胜过在先变换和原 TS 的次数，以及本来能战胜在先变换的原 TS 被修正损害的次数。先验证所有双侧回放、成流和逐图重建。在两条素材上均出现能胜过两项的修正候选，同时至少出现一次需要保护原 TS 的有效反例，才有理由为此单独增加可提交双候选的公开对照。后续留出材料与本次开发试算分开。

本轮 19 个 Lean 模块均已以独立进程通过内核复检。把六个模块交给同一 `leanchecker` 进程的两次试验均在本机 Lean 共享库中退出 139。逐模块复检的源文件指纹和返回值另存，后续按独立进程命令复现。[复检回执](results/r16_spatial/lean_20261209.json)

## 给脚本窗口的交接单

1. 轮次 `ts_r16_spatial`，隔离分支 `codex/ts-amplitude-rd`。正式参照方法 R8-17 源码为 `b29a351f86569426299fc79048560d5cbddbeaa1`。R16-1、R16-12、R16-14、双候选等价计算、晚期与早期 CF2 分别使用 `15a8ec2`、`15c643c`、`59fba81`、`5817708`、`77e6d7a`、`1b23300`。每个版本的完整提交、程序 SHA256、构建和阶段名见[冻结目录](results/r16_spatial/catalog.json)。
2. `JVET_BJUT_TS_FIXED_PREDICTOR=1`。R8-17 用 `JVET_BJUT_TS_R8_MODE=17` 和 `r8_minimax`。R16 模式 1、12、14 分别为 `r16_median`、`r16_median_pps32`、`r16_pps_minimax_reject`，两端核对实际运行名与公开模式编号。双候选对照单独开 `JVET_BJUT_TS_R8_PAIR_EXACT_OPT=1`，两端检查 `TS R8 pair-exact=1`。量化对照在 Current 和 R8-17 各自单独开、关 `JVET_BJUT_TS_R16_RDOQ_CF2`，编码端开时须有 `TS R16 RDOQ-CF2=1; profiles=current,r8_minimax; mode-bits=0`。早期独立用 `JVET_BJUT_TS_R16_RDOQ_SUFFIX_CF2=1` 且晚期宏为 0，编码端核对 `TS R16 RDOQ-SUFFIX-CF2=1`。私有观察程序只用于指定复核。
3. 修复 Current 为 `57cff82d05657681e6ea644447fcb8a72bef791d`。正式参考表 `anchor_bugfix_20261201.csv` 的 SHA256 为 `416731989ceb81ff8c84307ea0f38d2e1967c5f7d6d16f2292b40a19e39bb408`。候选走 LBeu2，需要重测同配置 Current 时走 LBeu1。另以真实 R8-17 曲线直接积分。每条独立计算 Y、U、V，再按 6:1:1 加权。
4. 正式 LB C/E 为 BasketballDrill、PartyScene 250 帧，BQMall、FourPeople、Johnny、KristenAndSara 300 帧，RaceHorsesC 150 帧。QP 22/27/32/37，每方法 28 点。本机另列 RaceHorses 150 帧、BlowingBubbles 250 帧。R16-12 在 BlowingBubbles 新测全部四点，RaceHorsesC 和 Johnny 各新测两个高 QP 与一个 Current QP37 对照。两条低 QP 各自复用归档父流测值。量化四臂分别用 BasketballPass/BQSquare 三帧开发和 PartyScene/FourPeople 九帧留出，每组 32 点。独立早期修正另测开发 16 个新点，核验相同的 16 个父点。两点影子检查使用此前登记的开发 QP。[完整矩阵预检](results/r16_spatial/ce_preflight.csv) · [独立启动入口](../../scripts/ts_r16/run_stage.py)
5. 程序使用每版本独立的 EncoderApp、DecoderApp。发布版关闭诊断，记录两端启动行、完整命令、QP、帧数、总码率、Y/U/V PSNR、CPU/墙钟秒、峰值内存及逐 POC MD5。本机六个持续编码槽按物理核分配，复杂度另做固定核交错比较。站点程序放 `zhy_HHI/HHI/bin/ts_r16_spatial/<子实验>/`，运行数据放 `zhy/ts_r16_spatial/<子实验>/`。
6. 每组完成后写独立工作簿副本，回传 reports、逐点 CSV、manifest、程序/码流指纹、日志索引和回执。混合曲线逐点标明来源，工作簿中只在本轮实测的格写新值。解码交叉验证、原生差分、完整重新编码及单 QP 替换各有独立明细。[结果索引](results/r16_spatial/README.md) · [工作簿生成入口](../../scripts/ts_r16/workbooks.py)
7. 正式保留方法使用已收的 28 点原生回执。上述新增本地点按冻结矩阵实编和解码，已完成的测量以经过指纹核验的记录续跑。CE 整批新方法的 28 项仅完成站点预检。本机无原生 PSS/Slurm 入口，站点投递状态与本机实际结果分别登记。验收依次核对双端模式、每个 POC、逐序列完整四点、分量及复杂度。运行和恢复命令见本报告“复现与恢复”。
