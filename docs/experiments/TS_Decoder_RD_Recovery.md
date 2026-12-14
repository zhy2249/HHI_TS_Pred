# 解码端率失真研究 · 当前状态及复现

当前使用 [编译期版本 b1da4df](TS_Predictor_R142_Compiled.md)。两个交付包在 runs/ts_r142_unified/delivery，R142 预设开启。RA、LB 不再按图像重排序切换版本。历史测量保留原程序指纹。用户自行核验新版 LB，不自动续跑下方任何旧作业。

## 当前验收目标

最新范围以用户 2026-12-13 的调整为准。**D 类只作参考，不计入最终均值和验收判定。RA 正式范围 A/B/C，短窗以 C 为主、B 为辅，跳过 A。LB 正式范围 B/C/E，短窗优先 C/E。** 历史 D 类价格、曲线和计时只用于查阅。原先用 D 类两条曲线推算另外六个序列所需的 −0.12956% 已撤回。该数字对新范围无效。全帧由用户安排。

2026-12-13 起，两条收益目标满足任意一条即可。**自主验证只做短帧测试，LB 每窗 32 帧，RA 每窗 33 或 65 帧。** 不启动新全帧测试，不恢复旧全帧任务。短帧证据充分后交付可复现的候选版本和验证记录，全帧结果无需作为交付前提。

编码参考为重训练 Current（`0b22a34`）。冻结 [R82 快版](TS_Predictor_R82_Decoder_Speed.md)（`ebe9fa1`，mode 7）作为改进起点。短帧评估中，`L₀` 和 `L` 分别为 R82 和新方案在同一组 LB B/C/E 32 帧窗口上相对 Current 的加权 BD-Rate，`R` 为新方案在对应长度的 RA 窗口上相对 RA Current 的加权 BD-Rate。三者均保留符号，负值表示节省码率。

| 路径 | 判定方式 |
| --- | --- |
| 1. LB 收益增加至少 50% | 当 `L₀ < 0` 时，要求 `L ≤ 1.5 × L₀`。例如起点为 −0.08% 时，目标为 −0.12% 或更优。 |
| 2. 保持 LB，扩展至 RA | 同一方案须满足 `L ≤ L₀`，并使 RA 相对 RA Current 获得与当前 LB 相近或更好的收益。以 `R = L₀` 为对齐目标，同时报告 `R − L₀`（百分点）和 `R / L₀`。达到或超过当前 LB 的节省幅度即可满足 RA 要求。略低时如实列出差距，暂不预设容差。 |

### 短帧验证范围

| 配置 | 窗口 | 汇总范围 |
| --- | --- | --- |
| [LBeu](../../scripts/HHI测试cfg/LBeu/ConfigLB.ini) | 每次独立编码 32 帧，优先 C/E | 正式 B/C/E 共 12 条序列，按序列等权，即 `(5B + 4C + 3E) / 12` |
| [RAeu](../../scripts/HHI测试cfg/RAeu/ConfigRA.ini) | 33 或 65 帧分别报告，首帧加 1 或 2 个完整的 [32 帧 GOP](../../scripts/HHI测试cfg/RAeu/cfg/encoder_randomaccess_nx2High.cfg)，优先 C、辅测 B、不跑 A | 正式 A/B/C 共 15 条序列，沿用序列等权，即 `(6A + 5B + 4C) / 15` |

本地只汇总实际完成的同类样本，完整组缺任何序列时正式均值留空。[当前逐序列覆盖表](results/r114_budget/panel_c7/coverage.csv) · [类别和范围检查](../../scripts/ts_target_scope.py) · [重算脚本](../../scripts/ts_panel_gap.py)。固定开发数据拟合的旧参数原样保留，不把诊断点的历史均值作为目标依据。新增推导优先验证 C 类实际 J 和独立 B 类复核，报告未覆盖范围。

继续以 Lean 推导和实际编码的配对 J 为主要迭代依据，优先解码端方法，尽量避免额外 RDOQ。用短帧编解码检查同步、码率、失真和复杂度。可选取同一序列的多个起点，开发与复核窗口分开。各版本配对时固定序列、起点、帧数、QP 和配置，核对实际图像数及 RA 参考结构。

短帧 BD-Rate 作为辅助证据。每窗取 QP 22、27、32、37，先按 Y、U、V 独立计算 BD-Rate，再算 `(6Y + U + V) / 8`。同一长度内先按序列汇总各窗口，再对序列等权，比较未舍入的结果。覆盖不全时标明子集，另列 LB 和 RA 共有的 C 类结果。若 `L₀ ≥ 0`，报告实际差值，不能用倍数判定收益。

交付时报告各分量、逐序列退化、覆盖率、上下文和编码决策变化，以及两端耗时。编码、解码时间通常分别低于相同条件下 Current 的 101%，显著且稳定的额外收益可单列复杂度权衡。短帧观测和全帧预测分开标注。[R82 四条 32 帧曲线](results/r82_target/four_curves/curves.csv) 的 −0.15175% 只代表该子集，不能替代全组 `L₀` 或全帧实测。

## 当前研究分支

**本阶段已完成。** 以 [R142 短窗交付](TS_Predictor_R141_R142_Mix.md#双核复测与阶段交付) 为准。下方运行队列均为历史记录，勿据此重启。当前基准 0b22a34，冻结 R82 ebe9fa1，候选源码 a692cee，分支 codex/ts-r85-ra-support。已完成 C 16 点、补充 B 1 点、独立 65 帧两点及 LB 33 点，所有本轮本地任务均已结束。重现材料见 [短窗签收清单](results/r142_mix/short_release/identity.json)。仅全帧或新证据到达时再扩展，正式均值尚未估计。

LB 正常写端和解码补充时间均已签收。ts-r142-a26c-crossed 负责两个物理核对调，ts-r142-a26c-closecross 调用 ts_r142_crossed.py --reconcile 只读验收原始 wave0.json 和 wave1.json。不得覆盖任一轮回执。

RaceHorsesC 37 的 R136 和 R142 普通写端均已核验。与 BQMall 37 合计两个正常搜索点。

单宏构建、回读和正常写端均已完成。核验目录为 runs/ts_r142/macro，状态见 [签收](results/r142_mix/macro/identity.json)。不要在同一目录覆盖编译。

R142 仅源文件补丁在 runs/ts_r142/delivery。重建入口 ts_r142_macro.py prepare 和 ts_r142_delivery.py，基础及校验见 [已启用树](results/r142_mix/enabled_patches.json)。ts-r142-a26c-macrocheck 和 ts-r142-a26c-lbnormal 分别核对默认构建、两个 LB 原生短窗。验收后用 ts_r142_lb_normal.py 与 ts_r142_summary.py 签收。

R136 计时已补齐。脚本 ts_r142_macro.py 以 R82 归档加 R142 纯源码补丁生成隔离编译目录，用于核对只改一个宏的默认 CMake 路径。单独验证不影响主工作树默认值。

[R142 四条 C 类曲线已齐](results/r142_mix/fixed_c16/curves.csv)，R136 对照也已齐。PartyScene 补点任务均完成。独立验证 19 个窗口，待完成 RaceHorsesC QP37 普通写端、普通编码交叉计时和解码补充时间。

PartyScene 起点 320 的 65 帧已完成 [R136 预测核对](results/r136_symmetric/party65_validation/identity.json) 和 [R142 状态核对](results/r142_mix/direct_party65/identity.json)，不需再跑。CPU 4 用于非开发 RaceHorsesC QP37 的 R136 正常搜索。

R142 解码 17 点及 R136 普通编码首对已签收。R142 正在进行未插桩编码交叉计时。PartyScene 两路队列各自完成时，由临时任务 ts-r136-a26c-race37writer 和 ts-r142-a26c-race37writer 分别补一个 RA 33 帧非开发普通搜索点，入口 a26c_race37_writer136.sh 和 a26c_race37_writer142.sh，最多四个重负载进程同时运行。

[R142 正常搜索与 LB 接收](TS_Predictor_R141_R142_Mix.md#正常编码和低延迟验证) 均已签收。ts-r142-a26c-paired 继续未插桩计时。

脚本 ts_r142_codec.py 已完成初始 17 窗的 R136 到 R142 逐事件检查。补齐 PartyScene 22 后按 runs/ts_r142/finish-c16.sh 聚合，另一个 65 帧窗口按 finish-party65.sh 单列，不重复计入重叠短窗。

当前曲线最佳版本为 R142 a692cee，已签收 17 个独立解码窗口，[三条 RA 曲线](results/r142_mix/fixed_c15/curves.csv)。不重复编译和执行 verify-d14.sh。ts-r142-a26c-paired 自动按顺序处理普通写端、LB 验证、解码和编码计时。

汇总可用 ts_panel_gap.py --ra-extra 追加独立 B 类目录并以 --lb-receiver 指定同版本的接收回执目录。[R136 示例](results/r136_symmetric/cohort_c15_b1/identity.json)。

[R142](TS_Predictor_R141_R142_Mix.md) 源码 a692cee，脚本 b001f81。CPU 10 依次运行 runs/ts_r142/build-d14.sh、verify-d14.sh。临时单元 ts-r142-a26c-paired 在签收后执行 writer-d14.sh、time-d14.sh、enc-a26c.sh，入口 runs/ts_short_lanes/a26c_j142.sh。此前 ts-r136-a26c-party22 和 ts-r136-a26c-party65 分别负责两个补充 C 窗，先检查其状态。

R136 [三条 RA 33 帧 C 类曲线](results/r136_symmetric/fixed_c15/curves.csv) 已核对，RaceHorsesC 22 及此前材料不必重跑。解码计时已签收，普通配对目录 enc_a26c_ab、enc_a26c_ba。

已冻结 R136 [PartyScene 320 QP37 65 帧预测](results/r136_symmetric/party65_prior/identity.json)。空出的 CPU 4 对应 runs/ts_short_lanes/a26c_party65_v2.sh。只在参考签收后执行 ts_r136_phase.py --validate，勿覆盖预测。

R136 已签收正常搜索、LB 兼容及 PartyScene 27。两路 QP22 以临时单元 ts-r136-a26c-race22 和 ts-r136-a26c-party22 恢复。先用 systemctl --user show 对应单元及 ts_short_status.py 核查。a26c_j136.sh 目前处于解码计时阶段，成功后由 enc-a26c.sh 进行普通编码交叉计时。

[R137 至 R140](TS_Predictor_R137_R140_Transition.md) 使用 R136 的 303235 个真实位置，保留 R139 作受限修正的输入。R136 仍是双端验证版。

R136 5eb497b 已完成 [独立接收](TS_Predictor_R136_Symmetric.md#独立接收验证)。当前最强已签收的两条 C 曲线来自 R136。不要重跑 build-d14.sh 和 verify-d14.sh。a26c_j136.sh 顺序执行普通写端和接收计时。R136 的新锚点只在 R131 已签收后用 ts_r136_report.py 加入新目录。

R136 源码 5eb497b，脚本 cf3a492，启动入口 runs/ts_r136/build-d14.sh 和 verify-d14.sh。先核查构建身份及已签收阶段，已签收的程序与结果不重建。新增 [R131 RaceHorsesC 128 QP27](results/r131_scale/race27/identity.json) 已签收，空出的 CPU 0 分配给 PartyScene 96 QP22，a26c_party22.sh。

R135 [wire14](results/r135_joint/wire14/identity.json) 完成。无需重复产生 70 个签收。

[R136 对称赔率](TS_Predictor_R136_Symmetric.md) 使用 35f404f 的价格与等价表，复用 R134 观察器。R131 旧回执的可变输入按 3ca7d67 源对象校验。

a26c 的 R131 [解码配对和 LB 接收](TS_Predictor_R131_Endpoint.md#解码复杂度) 已签收。不要再次启动 time-d14.sh。普通编码计时仍缺。后续支撑诊断按 a26c_wire135.sh、a26c_wire136.sh 顺序执行。

[R133 至 R135](TS_Predictor_R133_R135_Borders.md) 以 dc66ec1 的系数和价格为准。a26c_wire135.sh 在 R131 计时及 LB 验证完成后调用 ts_r135_wire.py，raw 必须逐字节一致。未分配新版本。

R131 [BQMall 正常搜索](results/r131_scale/writer_c37/identity.json) 已签收，无需重跑。a26c_timer.sh 在该回执完成后单线程构建 R134 支撑观察器并执行 R131 解码计时、LB 接收检查。

[R132 单步宽度核验](TS_Predictor_R132_Range.md) 完成，仅保留诊断。正式区间保持原实现。

[R131 静默端点面积模型](TS_Predictor_R131_Endpoint.md) 是当前双端候选，源码 65e17ae，默认开关不变。[构建、程序和补丁](results/r131_scale/build.json)。已签收 14 个固定决策窗。RA 33 帧已齐两条，LB R82 32 帧已齐七条，[分组与缺口](results/r131_scale/panel_c12/identity.json)。B 类 Cactus 33 帧和 C 类 BQMall 65 帧的 QP37 分开登记。

先运行 python3 -B scripts/ts_short_status.py，检查活动锁、进程及签收目录。[b1d5 到 a26c](results/r131_scale/restart_a26c.json) 只调整定期检查点间隔到 840 秒。三条参考恢复入口为 runs/ts_short_lanes/a26c_race27.sh、a26c_race22.sh、a26c_party27.sh，顺序执行各自的交叉计价和解码。a26c 下两个父会话和采样器收到退出码 143，系统启动标识未变。复核进程消失后由原检查点恢复，未调整负载。写端和计时入口分别为 runs/ts_r131/writer-d14.sh、time-d14.sh，同核运行时避免叠加。

BQMall 65 帧已经签收，勿重新启动。R122 与 R123 完成原预测核验，R126 仅有事后实测。[R129 和 R130](TS_Predictor_R129_R130_Silence.md) 已完成真实状态 Q15 回放。正在追加独立 C 类内容，运行目录见 runs/ts_short_lanes/d14_party37.sh、d14_race27.sh 和 d14_race22.sh。

R126 在 BQMall QP37 的正常搜索及 LB 33 点兼容性已签收。R127、R128 诊断不启用。已核对 BQMall 65 帧偏差，追加 C 类不同时段的结果前先校验真实起点，65 与 33 不合并。

当前候选 [R126](TS_Predictor_R125_R126_Edge.md) 为 de2720b。R82 快版补丁 runs/ts_r126/R126-source.patch，R123 补丁 runs/ts_r126/R126-from-R123.patch。只开 JVET_BJUT_TS_R126=1。执行入口见 runs/ts_short_lanes/d14_r126_resume.md、runs/ts_r126/verify-d14.sh、writer-d14.sh 和 time-d14.sh。R126 正式语法已完成 C 类 11 点和 B 类 1 点，下一步先复核计时、正常 J 和 65 帧。始终先检查已有签收和进程。

[R125、R126](TS_Predictor_R125_R126_Edge.md) 分别有 10 窗原始算术和逐事件定价记录，R126 算术入口在 runs/ts_short_lanes/b1d5_d14_126.sh。另有 R126 正式版本与镜像逐项配对，见上。

2026-12-14 在同一启动期 b1d5ef02 恢复，入口 runs/ts_short_lanes/b1d5_d14_resume.md。暂停前的 R122 编码计时无效。R123 独立解码计时和 LB 兼容性已签收。R125 诊断在 runs/ts_short_lanes/b1d5_d14_r125.sh，只处理 R123 轨迹，先检查镜像和结果是否存在。

现有 [R123 双端版本](TS_Predictor_R123_Survival.md) 的源码为 7f2c179，默认 R82，设置 JVET_BJUT_TS_R123=1 后 RA 使用 123。新版本的程序、补丁和命令见 [build.json](results/r123_survival/build.json)。b1d5ef02 启动期实际进程优先于计划，核对 runs/ts_short_lanes/b1d5_verify123.sh 中两组已签收输出，不重复启动。R122 为正式对照。

R123 [诊断结果](TS_Predictor_R123_Survival.md) 已确认，继续验证强幅度单项。新窗口先运行 ts_r122_extend.py 并与冻结版本核对。BQMall 起点 256 QP37 的 65 帧事前预测已签收，不可覆盖。

R122 的 BQMall QP37 正常 J 与 LB 33 点已签收，详见 [R122 报告](TS_Predictor_R120_R122_Support.md)。后续按 runs/ts_short_lanes/b1d5_plan.md 安排。R123 仅在 I 切片双树色度上比较已编码亮度的非零与强幅度覆盖，不修改当前默认版本。

上轮候选 [R122](TS_Predictor_R120_R122_Support.md) 为 9c0cc40，配套核验 ecbe104。R82 快版只需应用 runs/ts_r122/R122-source.patch 并设 JVET_BJUT_TS_R122=1。R114 保留作对照。R122 的 9 个 C 类窗口已签收固定决策码流、Lean 状态和普通解码计时。恢复命令在 runs/ts_short_lanes/b1d5ef02.md。先核验进程、锁和签收文件，禁止拼接普通计时。git fsck 已通过。

[R118 和 R119 研究记录](TS_Predictor_R118_R119_Mode.md) · [8 个 C 类配对点与 LB 6 条曲线](results/r114_budget/panel_c8/coverage.csv)。R119 的选择校正先保留为固定决策对照，未改默认语法。启动期 b31b4985 下的状态和命令在 runs/ts_short_lanes/b31b4985*.md，先用 python3 -B scripts/ts_short_status.py 核验签收、锁和进程。两条退出码 143 的 C 类任务已从有效镜像恢复并签收，普通计时两组均完成，勿重复启动。

前一级双端候选 [R114](TS_Predictor_R112_R117_C.md) 在 `e987716`。工作树的 `runs/ts_r114/R114-source.patch` 从冻结 R82 快版应用后与编译源码树相同。默认版本仍为 R82。BQMall 四点组和 LB RaceHorsesC QP22 已签收。可计入 RA 1/15、LB 5/12。R114 正常写端在 BQMall QP37 相对 R109 少 8 位，搜索记录相同。R115 至 R117 仅为诊断。

复核指令为 `python3 -B scripts/ts_r114_j.py RA_BQMall_s256_n33_q37 --out docs/experiments/results/r114_budget/writer_c37`。先核对 `python3 -B scripts/ts_short_status.py` 的真实进程，按启动期读 `--boot current`。本机上次断开前只有一个正在写入的镜像，没有 OOM 记录，原因未确认。[负载记录](results/r114_budget/restart_b31b.json)。新的 B 类 Cactus 常规检查点间隔为 1200 秒，C 类仍为 1000 秒。非插桩计时不跨启动期拼接。

2026-12-13，[R109 的双端源码和起用方式](TS_Predictor_R107_R111_Rank.md) 见 `d78c128`，补丁 `runs/ts_r109/R109-source.patch` 以 `ebe9fa1` 为起点。宏默认仍为 R82。R109 相对 Current 有两条 D 类四点曲线，BQMall C 类 QP27、22 与 LB RaceHorsesC QP22 按独立短窗补充，先检查签收状态和运行中的真实 PID。未完成 LB Cactus 正常 R82 的另一路复核，保留其独立进程快照。新旧时耗分开记录。不要恢复旧全帧。

2026-12-13，新增 [R100 和 R102](TS_Predictor_R99_R102_Prefix.md) 双端候选，源码 `8014c30`。R92 保留作中间对照。补丁 `runs/ts_r102/R102-source.patch` 从冻结快版生成，应用后的 source 树与实际构建提交一致。两条完整 RA 33 帧曲线都属于 D 类。未将部分窗口评估为全组，未执行全帧。

R92 等价加速实现为 R95（`6676960`）。[R95–R98 检查及短窗恢复](TS_Predictor_R95_R98_Fixed.md) 给出固定轨迹与正常写端的区分和当前证据。先用 `python3 -B scripts/ts_short_status.py` 核对真实 PID、持锁情况和已签收的回执，再看 `--boot current`。后续仅补缺失的短窗。

2026-12-13，当前保留的重排候选为 R92（`c01db61`）。BQSquare 的四 QP 短帧 BD-Rate 为 −0.19099%。[R91–R94 记录](TS_Predictor_R91_R94_CBF.md) · [R86–R90 记录](TS_Predictor_R86_R90_RA.md)。后续优先补齐独立素材和 LB B 类证据，按相同构建复核复杂度。主程序和诊断计时分开。此前 R69 全帧任务不恢复。

在 `codex/ts-r85-ra-support` 上，R85 首次实现为 `57fe550`。4 个 RA 33 帧点已独立接收，2 个点由插桩版正常写端验证回放字节，1 个 LB 32 帧点与冻结版完全相同。主要风险是未见内容的迁移和算术区间的离散偏差。[R85 与复现流程](TS_Predictor_R85_Bracket_Odds.md)。R86 进一步检查当前图已编码邻边上的残差。不要用这些单 QP 结果替代 BD-Rate。

## 前期进展与运行记录

2026-12-13，独立分支 `codex/r82-decoder-fast` 在 R82 宏开启版基础上优化 x86 ALF 和 R82 概率、支撑及符号路径。7f8fa60 的 34 窗同码流解码 CPU 合计下降 5.35%，相对同样优化 ALF 的宏关闭版仍多 1.34%。普通 BQSquare 32 帧编码逐字节匹配。全帧保持暂停。[复现步骤及速度对照](TS_Predictor_R82_Decoder_Speed.md)

R83 单参考投影和 R84 两层边际归因已完成。26 窗的面积投影比真正 R82 多 0.020145% 分数位，基础分层内 0.017661% 来自能否判断支撑有变化。正常跨平台编码计时使用独立 Windows 原生构建，323 个官方源码文件与已注册 ZIP 的逐文件 SHA 相符。限制一个逻辑处理器、两个 32 帧配对，结果按平台和源码单列。[投影和归因](TS_Predictor_R83_R84_Projection.md)

R82 正常双端已核验，34 个研究窗口通过正常解码，BQSquare QP27 的正规写端复现完整文件。四个 32 帧曲线均值 −0.15175%，四个普通解码计时在 99.64%–101.63%。各窗口证据与完整点登记独立。[分量结果](results/r82_target/four_curves/curves.csv) · [普通解码时间](results/r82_target/decode_timing/ratios.csv)

全帧恢复中，内核拒绝从静态恢复程序到原 PIE 程序堆的约 90 TiB 一次性虚拟地址预留。部分恢复点再次扩展 glibc 堆时在 sysmalloc 退出。固定版本的局部恢复程序将预留分成至多 256 MiB 的步骤，每步立即释放临时映射，维持同一内核堆位置。验证夹具检查原数据、内核与 libc 堆位置、恢复后 32 MiB 分配及结果校验和。它在普通进程扩展了堆，恢复进程完成同一分配时未扩展堆。已留存异常回执；新恢复器若遇到同一存档的段错误，退回尚存的上一代已签镜像。编码器、解码器及其正式计划的文件身份独立核验。有限宿主入口 ts_r69_local_phase.py 每次只处理五个已列 BQMall 任务，最多四小时的一次运行使用 --host 和 --hours 4。具体镜像签名及进程计时留在 runs/ts_recovery_20261212_boot，各点独立恢复。[固定版本的堆恢复逻辑](https://github.com/dmtcp/dmtcp/blob/4.1.1/src/mtcp/mtcp_restart.c)

07:38 主机第三次更换 WSL 内核。已实际恢复四个正式参考点的进程映像，QP37 从第 50 个已记录图像继续、QP32 从第 40 个继续。运行中的加载器、原始 EncoderApp 可执行映射、码流描述符和新编码日志均已核验。QP37 正常候选的旧进程保留了完整的首 64 图双端证明，本次候选也改为可恢复编码。每八分钟更新单点检查点，最多保留两代。正式计时单列。R82 的四个新增区间均已核验，分数价相对 R69 进一步下降。[64 图双端](results/r69_joint/normal_prefixes/bq37_p64/pair.json) · [R82 理论、真实靶值和对照](TS_Predictor_R82_Support_Target.md)

2026-12-12 07:18 本地复核的上级提交为 0b22a34，远端跟踪与本地源码树相同。前一内核留下 BQMall QP37/32/27 的未完成原版编码，按各自正式计划从中取到 160/96/32 个已闭合图。R69 正常候选与正常 Current 的同起点 QP37 前 32 帧已完成实际配对。正式点仍须覆盖各自全长。[正常双端前缀](results/r69_joint/normal_prefixes/bq37_p32/pair.json) · [各 QP 连续区间](TS_Predictor_R76_Continuous_Prefix.md)

长编码现由本机 Windows 的单次前台 WSL 客户端持有。经用户态 DMTCP 4.1.1（e015fca84038a87a21da4b03750ac1e7ade5a1fe）实际检查，官方 BQSquare 编码在第 2 个图像日志后存完整进程，走到第 4 图后停止，恢复到原检查点完成 32 图。完整字节、逐图位数、十六进制 PSNR 和正常 DecoderApp 的全部重建都与独立存档吻合。恢复任务的时间单列，不能用来验收 1% 门槛。已建立 QP37/32/27 各自第一份可恢复的正式参考进程镜像，每点保留最近两代。恢复时先运行 ts_full_live.py，核对进程、程序映射、文件锁、计划及已签回执。[真实中断恢复](results/r69_joint/recovery/encoder_checkpoint.json) · [DMTCP 官方运行约定](https://github.com/dmtcp/dmtcp/blob/4.1.1/QUICK-START.md) · [WSL 进程生命周期](https://learn.microsoft.com/en-us/windows/wsl/systemd/)

```bash
python3 scripts/ts_full_live.py
python3 scripts/ts_wsl_job.py --job runs/ts_recovery_20261212_boot/resume_bq37_reference_02 --cpu 4 -- /usr/bin/python3 scripts/ts_r69_full.py point --name BQMall --qp 37 --role reference --checkpoint-bin runs/ts_recovery_20261212_boot/dmtcp-local/bin --checkpoint-seconds 1200
```

R80 观测 28 条 32 帧 TS 码流。前图同位置 TS 的秩与真实水平很少给出不同阈值，冻结两种预测在 C/E 的增量很小。下一轮考察前两幅实际参考图的零与非零转换。[R80 推导与覆盖](TS_Predictor_R80_Temporal_Rank.md)

R81 已完成 4 个开发窗和 26 个复核窗。在同一批 R69 实际 skip bin 上，两图转移公式为 −0.00711%，只保留面积增减作对照为 −0.01148%。两者都是相对原生总图像位数的分数费用增量。下一轮检查原假设所预测的下一图实际量化支撑。PartyScene 新独立 QP32 窗的 R69 活动文件少 1,496 位。现已分阶段启动 BQMall 的四个全帧 QP 参考和 QP37 正常候选。[R81 原生费用与证明](TS_Predictor_R81_Support_Transition.md) · [PartyScene 新点的八臂费用](results/r69_joint/prospective_party32/contrast.csv)

上级 `codex/ts-predictor-retrained-cabac@0b22a341c7b58a517e5e0b04b990b9e24abf59ad` 的编解码源码为 `e25ebd6`。历史研究工作树为 `/home/zhy/HHI/HHI_TS_decoder_r20`，本地研究分支为 `codex/ts-decoder-r20`。R19 及其旧基线独立归档。

## R69 原全帧计划与恢复记录（已暂停）

正式验证采用 R69 mode 7，编码器与解码器及 Current 都已封存。运行于 600 帧 BQMall QP37 的本地正式配对属于完整七序列清单。运行主机重启时第一次参考编码只记录到 POC 15，完整阶段回执尚未写出。已保留不完整码流和日志；新进程从第 0 帧恢复正确参考链。完整的既有点逐一重验了真实码流及日志签名。以后首先核对活跃编码进程、文件锁和单阶段回执；完成的编码可直接继续解码。含跨主机启动期的编码计时标记并在同一启动期另行配对。[受影响点和已核验输入](results/r69_joint/recovery/references_after_restart.json) · [不可覆盖写入检查](results/r69_joint/recovery/durable_write.json)

Linux x86-64 可携交接包位于 runs/ts_r69/portable_release/r69-full-ce-linux-x86_64.tar.gz。包含两个正常程序对、配置、源码和全帧入口。已解包核对其 SHA256，从新目录生成 56 个操作点、离线配置源码并独立接收 32 图。该预检单独记账。[归档身份与核验](results/r69_joint/portable_handoff/identity.json) · [完整配置及运行说明](TS_Predictor_R69_Protected_Area.md)

## 研究记录

| 范围 | 实验、结果和恢复依据 |
|---|---|
| R20–R23 | [整数幅度秩](TS_Predictor_R20_Interval_Rank.md)、[奇偶机会界](TS_Predictor_R21_Parity_Bound.md)、[J 的映射/遍界/适应分解](TS_Predictor_R22_J_Attribution.md)、[非空条件](TS_Predictor_R23_Nonempty.md) |
| R24–R26 | [赔率、主动码流和独立算术重编码](TS_Predictor_R24_Odds_Center.md)、[DQ 原生末两位](TS_Predictor_R25_DQ_Support.md)、[末幅度的在线概率](TS_Predictor_R26_Last_Magnitude.md)。R24 的两条生成流逐字节等于主动编解码，另有五组独立作用面对照。 |
| R27–R30 | [TU 尺度估价](TS_Predictor_R27_TU_Scale.md)、[空间支持计数与裁剪尾部](TS_Predictor_R28_Hurdle_Template.md)、[原生 512 行有限最坏问题](TS_Predictor_R29_Grid_Calibration.md)、[坐标组号相关](TS_Predictor_R30_Endpoint.md)。R29 的全量有限证书可由 `lean/.lake/build/bin/tsGridAudit runs/ts_r29/train/cert.txt` 复算。 |
| R31–R33 | [后滤波的源均值](TS_Predictor_R31_Amplitude_Centroid.md)、[几何边界的同时整数修正](TS_Predictor_R32_Boundary_DC.md)、[支付地址和符号的 DC 最短路径](TS_Predictor_R33_Sparse_DC.md)。`runs/ts_r31/windows/<case>/{encode,decode}/ok.json` 固定原始源、原程序签名及实际 λ。 |
| R34–R37 | [分解滤波修正](TS_Predictor_R34_Innovation.md)、[对向预测与幅度树](TS_Predictor_R35_Directional_Amplitude.md)、[多尺度区域 DC](TS_Predictor_R36_Region_DC.md)、[有限格双向判断](TS_Predictor_R37_Source_Lattice.md)。各设计末尾列出实际覆盖、手段和留存的反例。 |
| R38 | [利用已传输的最后非零跨度](TS_Predictor_R38_Support_Extent.md)。四开发、四次留一及 11 项留出均已核验。BQMall 在 QP22/27 与 QP32/37 上有相反方向，不作为正式候选。 |
| R39–R41 | [原生首级逆量化](TS_Predictor_R39_Inverse_Level.md)、[DQ 状态的 gt1 条件率](TS_Predictor_R40_DQ_Hazard.md)、[奇偶格及真实滤波传递](TS_Predictor_R41_Coset_Centroid.md)。后者逐图恢复 Current 参考，七窗偶格内移全部退化。 |
| R42–R43 | [双窗条件赔率](TS_Predictor_R42_Conditional_Odds.md)与[有限 Rice 余数双射及熵界](TS_Predictor_R43_Rice_Amplitude.md)。四开发加 11 留出，未达到全帧验证门槛。 |
| R44 | [实际幅度坐标轴支持及已付信令的 11 个窗口](TS_Predictor_R44_Axis_Support.md)。原生分数位下降在实发中接近零。 |
| R45 | [已排序的量化幅度与符号错误概率](TS_Predictor_R45_Sign_Amplitude.md)。逐 TU 核对排序，四次留一的额外可靠性信息接近零。 |
| R46 | [实际幅度符号、边界拟合与上下文反馈](TS_Predictor_R46_Boundary_Slope.md)。15 个窗口拟合均比原版差，全部原生组合和最终符号逐项匹配。 |
| R47–R48 | [符号分支评分差](TS_Predictor_R47_Sign_Margin.md)、[成对损失及真正的 CTU 算术流](TS_Predictor_R48_Paired_Margin.md)。60 条固定 q 试验流各解码 32 图，含 SPS 实发计价。正常 EncoderApp 的关闭/开启核对见独立 runs/ts_r48/native/。 |
| R49 | [有符号零/预测值双射](TS_Predictor_R49_Signed_Support.md)。真实 CG 前缀与三遍预算回放，16 种组合的训练最优保留原生。 |
| R50 | [普通组已有非零后的全零尾](TS_Predictor_R50_Empty_Suffix.md)。原生 DQ 零路径已逐项匹配；四窗和留一冻结为零修正。 |
| R51–R52 | [跨分量幅度](TS_Predictor_R51_Component_Support.md)、[终态隐藏 DC 符号](TS_Predictor_R52_DQ_Terminal_Sign.md)。R52 的天然匹配率约一半，真实符号、已选 trellis、替换后的整数重建及闭环反馈分别有独立回执。 |
| R53–R54 | [可编码的符号例外](TS_Predictor_R53_Soft_Syndrome.md)、[用实际源、整数语法和滤波的重选](TS_Predictor_R54_Paired_Terminal_RD.md)。R54 冻结规则后已验证两个独立 C/E 窗；正常 R48+亮度重选的编解码正在核对。 |
| R55 | [终态不变的局部交换](TS_Predictor_R55_State_Neutral_Swap.md)。已证明两个 DQ 表的周期性质；优先完成 R54 正常闭环，不计入当前收益。 |
| R56–R57 | [等价估价加速](TS_Predictor_R56_Exact_Cost.md)和[参考反馈](TS_Predictor_R57_Reference_Feedback.md)。R54 已获得 6 个真实窗口，C/E 方向混合。R56 的空干预 32 帧与官方字节一致。R57 的两组 I/非 I 因子实验均已完成；非 I 规则在独立 Johnny 第一窗和 PartyScene 第二窗的 J 分别为 +0.6858%、−0.3359%。 |
| R58 | [显示源与 temporal-filter 参考目标](TS_Predictor_R58_Reference_Target.md)。R57 独立改变 I/B 两阶段，FourPeople 与 BQMall 的整窗交互分别 +1.2153%、+0.8442%。冻结非 I 对照。R58 的全图参考保护在 BQMall32、FourPeople27 分别为 +0.1890%、+1.4662%；两窗原始图与实际滤波输入均已逐帧核验。 |
| R59–R60 | [一位原生代价门限](TS_Predictor_R59_Terminal_Budget.md)可免去六窗约 87%–91% 的额外候选复核；[真实同坐标参考传递](TS_Predictor_R60_Observed_Copy.md)区分可核验的复制面积、源变化和整图反馈。 |
| R61 | [前一已解参考图的量化幅度](TS_Predictor_R61_Temporal_Amplitude.md)，固定原生 q，比较已有常规上下文上的时间幅度条件赔率。 |
| R62–R65 | [参考零幅度](TS_Predictor_R62_Temporal_Zero.md)、[有界权重](TS_Predictor_R63_Adaptive_Gate.md)、[历史 skip 与零残差的分离](TS_Predictor_R64_Ternary_Reference.md)。R61/R62/R63 各有 15×4 条码流经独立解码。[R65 累计原生费用](TS_Predictor_R65_Price_Evidence.md)在 BQMall QP22 将理想混合偏差从约 152 位降至 0.1 位。 |
| R66–R69 | [三项联合及接收](TS_Predictor_R66_Joint_Syntax.md)、[残差零质量与面积](TS_Predictor_R67_Area_Evidence.md)、[原生费用在线学习](TS_Predictor_R68_Online_Skip.md)和[单个面积专家组](TS_Predictor_R69_Protected_Area.md)。R66 正常 C 点、两条四 QP 曲线及 64 帧诊断均有可重复数据；R69 正常 v1、三项八臂、两个异时段和一个连续 64 帧窗口已留存，正常计时与更广的曲线验证继续。 |
| R70–R73 | [学习延续](TS_Predictor_R70_Learning_Transfer.md)、[四 QP 条件包络](TS_Predictor_R71_Curve_Envelope.md)、[低复杂度符号](TS_Predictor_R72_Reduced_Sign.md)及[符号存储](TS_Predictor_R73_Sign_Storage.md)。正常 R69 工具代码固定为 ce7ae78，完整评估清单与 32/64 帧实验独立；BQMall QP37 的正式 600 帧原版/候选以一个核分阶段执行。 |
| R74 | [参考网格的精确字操作及门控状态恢复](TS_Predictor_R74_Reference_Words.md)。四窗真实面积与位图计数已全部对照。 |
| R75–R77 | [真实跨图 CABAC](TS_Predictor_R75_Context_History.md)、[正规长编码的已闭合前缀](TS_Predictor_R76_Continuous_Prefix.md)及[隔离历史编译组件](TS_Predictor_R77_Build_Profile.md)。前缀始终单列；R69 正式计划已启动 BQMall QP37、QP32 双臂，另开始 QP27 的官方参考。 |
| R78–R79 | [精确区间和文件价](TS_Predictor_R78_Arithmetic_Account.md)与[按图收费的符号选择](TS_Predictor_R79_Paid_Sign_Choice.md)。前 96 帧与单窗费用逐图闭合。 |

编解码器给出的 Y/U/V PSNR 在本配置以内部 10 位原始 SSE、峰值 1020 计算；序列 PSNR 是逐图 PSNR 平均。固定重建时，质量结点相同，PCHIP 的对数率差必须包含导数项。R24 在 BQMall 某一窗口实编码率变化的[四点积分与只按 GOP 重加权的投影](results/r24_odds/quality_bridge/integral.csv)专作公式核验。32 帧自身和外推两组均不代表正式全帧曲线。在后续预测中必须另外核对时间变化、参考启动和分量质量位移。

基线程序、输入和窗口配置由 `scripts/ts_rd_panel.py`、`scripts/ts_r20_window.py` 和各回执固定。所有新实验前刷新并记录上级分支及源码树。原始视频只读；诊断数据、二进制及码流均在独立 `runs/` 或 `build/` 中。额外原版窗口如果未取到经同一流核验的 λ，只报告 D 或固定重建下的 ΔR，不用名义 QP 替代。新增已完成、与官方逐字节相同的实际 λ 补点包括 Johnny 两区间 QP32/22、KristenAndSara QP37、PartyScene 两区间 QP27/37 及 RaceHorsesC QP27。BQMall 的 4 点原版及 FourPeople 一对 QP 用于曲线斜率校验。

从工作树根目录执行主要的本地验证。

```bash
(cd lean && lake build && for f in TSPred/*.lean; do m=${f%.lean}; lake env leanchecker "${m/\//.}" || exit 1; done)
(cd lean && lake build tsGridAudit && .lake/build/bin/tsGridAudit ../runs/ts_r29/train/cert.txt)
python3 scripts/ts_grid_transfer.py --frozen docs/experiments/results/r29_calibration/train/frozen.json --data docs/experiments/results/r28_template/heldout --folder runs/ts_r28/heldout --out runs/ts_r29/recheck_heldout
```

本机 Lean 4.36 的整命名空间并发 leanchecker 曾以状态 139 退出。上面按模块依次调用同一内核检查器，已实际通过各模块，包括 R39–R43。
