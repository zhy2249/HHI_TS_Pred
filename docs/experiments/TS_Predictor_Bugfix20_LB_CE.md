# 修复版 Current 的 20 组 LB CE 复测（非专家版）

> 后续联合复核：当前对话采用完整 B ≤ −0.04%、完整 BCE ≤ −0.10% 双目标。本文原先按 BCE −0.05% 推导的扩 B 门槛属于首批收件分析口径；本次优先级与所需 B 强度见[联合分析](TS_Predictor_Two_Anchor_Robustness_20261202.md)。

2026-12-01 按编码时间优先级调整为 `nonexpert-v2`。LB 半帧 Class CE，20 个测试方法各 28 个 RD 点，共 560 点。正式对照为独立修复版 Current。Fixed-NoPred 占一个测试名额。

2026-12-03 已收齐全部 560 点、20 组完整 CE。12 月 2 日首批为 215 点、5 组完整 CE，第二批为 454 点、12 组完整 CE。[终版分析](TS_Predictor_Bugfix20_Next10_Results_20261203.md) · [终版逐点及逐 QP 数值](results/bugfix_20261203/README.md) · [第二批分析](TS_Predictor_Bugfix20_Second_20261202.md) · [首批分析](TS_Predictor_Bugfix20_Partial_20261202.md)

## 从上一版移出的任务

上一版的 20 项中有 **7 个专家选择方法**。R9-9 在当前点计算 A/B/C 动作，必要时用同 CG 已编码邻居重算各专家并累计验证损失。R10-3 加入 fractional 平局裁决，R11-2 按查询上下文裁决。R12-1、R12-3、R12-4、R12-11 延续同类多专家验证，R12-3 还可加入 Current 作为第四个动作。七项全部移出本轮编译、打包和提交清单。[R9 的专家分支](../../source/Lib/CommonLib/ContextModelling.cpp#L225) · [R10](../../source/Lib/CommonLib/TsR10Prediction.h) · [R11](../../source/Lib/CommonLib/TsR11Prediction.h) · [R12 的优化实现](../../source/Lib/CommonLib/TsR12Exact.h)

额外暂缓 **R15-16**。它用同一评分穷举深度三的有序幅值。现有同一 4,096 行合成邻域微基准中，闭环使用的 PREFIX 引擎测得 R15-16 为 **3,479.7 ns/位置**，R15-3 单起点贪心为 **221.0 ns/位置**，相差 **15.7 倍**。R15-14 双起点贪心为 326.1 ns/位置，旧 CE 为 −0.1269%，保留在最后一批，作为搜索成本与收益的对照。这些数字只衡量选择器，整编码时间需由同机 RD 点测得。[闭环引擎调用](../../source/Lib/CommonLib/ContextModelling.h#L633) · [搜索实现](../../source/Lib/CommonLib/TsMultiMapping.h#L233) · [选择器计时](results/ts_r15_validation_20261026/complexity_summary.csv)

本版沿用 12 项，补入 Fixed-Directional、R3-2、R6-3、R6-5、R7-2、R8-12、R9-3、R14-9。R8-12、R2-2、R3-1 都可以独立运行，单独启用时各自按本规则选择幅值。R9-3 在 `r9PredictionTS` 的专家分派之前直接返回本地选择，R9-9/10 才进入专家复评。R14-10 在同一个近远加权损失上更新权重状态，R15 的入选方法在同一静态损失上构造多目标映射。[R9 本地选择和分派](../../source/Lib/CommonLib/ContextModelling.cpp#L225) · [R14 权重更新](../../source/Lib/CommonLib/TsR14Prediction.h#L90) · [上一版冻结清单](https://github.com/zhy2249/HHI_TS_Pred/blob/56c3c103817fcf17a989f10c7c24e5b7ec33a763/docs/experiments/TS_Predictor_Bugfix20_LB_CE.md)

## 入选方法与提交顺序

表中数字是**修复前**每序列的 6:1:1 分量 BD-rate，再按序列等权平均。CE 含 C 的四条和 E 的三条，BCE 另含 B 的五条，单位为 %。仅作筛选依据。R 系列使用 `JVET_BJUT_TS_R轮次_MODE=子编号`，两种固定预测分别使用 `JVET_BJUT_TS_FIXED_NOPRED=1` 和 `JVET_BJUT_TS_FIXED_DIRECTIONAL=1`。[运行名与宏映射](../../scripts/bugfix20/panel.py)

| 批次 | 顺序 | 方法 | 旧 LB CE (%) | 旧 LB BCE (%) | 复测理由 |
|---:|---:|---|---:|---:|---|
| 1 | 01 | R3-1 | −0.0933 | −0.0755 | 整数评分和单证据保护，旧完整 B 为 −0.0506% |
| 1 | 02 | R6-2 | −0.0922 | −0.0761 | 只改有原始优势但保护拒绝时的出口，旧完整 B 为 −0.0535% |
| 1 | 03 | R3-2 | −0.0787 | −0.0636（3 个补点） | 仅 Y 启用 R3 保护，可与 R3-1 比较色度分支的增益和计时 |
| 1 | 04 | Fixed-NoPred | −0.0567 | −0.0417 | 固定恒等映射，提供低复杂度对照 |
| 1 | 05 | R13-1 | −0.0730 | −0.0513 | 五点等权 KeepHit，作为空间加权的直接对照 |
| 2 | 06 | Fixed-Directional | −0.0366 | −0.0357 | 按方向一致性选择局部幅值，作为固定规则对照 |
| 2 | 07 | R2-2 | −0.0337 | — | 按整数成本选幅值，提供 R3-1、R7-1、R13-1 的评分对照 |
| 2 | 08 | R6-3 | −0.0261 | — | 各候选对称删除一个最低代价样本，复用 R3/R6 整数快路径 |
| 2 | 09 | R6-5 | −0.0485 | — | 稀疏时仅两非零样本恰在 L/U 才选 max，其余用 NoPred，密集仍用 R3 |
| 2 | 10 | R13-2 | −0.0436 | — | 相同 KeepHit 损失，直接左上权重加倍，保留 Johnny 和 KristenAndSara 的异常检验 |
| 3 | 11 | R7-1 | −0.0705 | — | 用 CG 入口冻结的 fractional 代价给原 R2-2 候选排序 |
| 3 | 12 | R7-2 | −0.0175 | — | 相同 fractional 评分加 R3 保护，与 R7-1 及 R3-1 配对 |
| 3 | 13 | R8-12 | −0.0781 | — | 稀疏 Smax，密集按相对恒等映射删除最大正证据后的代价评分，独立运行该规则 |
| 3 | 14 | R9-3 | −0.0746 | — | 局部代价允许时恢复同轴重复幅值。旧 C/E 分别为 −0.0749% 和 −0.0741% |
| 3 | 15 | R14-9 | −0.0654 | — | 固定远邻权重为近邻的 3/4，提供固定权重对照 |
| 4 | 16 | R14-10 | −0.0938 | — | PAIR2、K2、等权初始化，观察权重更新的收益与开销 |
| 4 | 17 | R15-2 | −0.0960 | — | G_EQ_K2，等权单起点贪心，深度二 |
| 4 | 18 | R15-3 | −0.0785 | — | G_EQ_K3，与 R15-2 比深度，与 R15-17 比空间权重 |
| 4 | 19 | R15-17 | −0.0573 | — | G_SP_K3，与 R15-3 同搜索、同深度，近邻权重加倍 |
| 4 | 20 | R15-14 | −0.1269 | — | D_EQ_K3，最多两个起点各做一次贪心，旧 E 为 −0.1990% |

BCE 栏的“—”表示缺完整 12 序列。R3-2 使用旧台账已登记的 MarketPlace、BasketballDrive、BQTerrace 的 QP22 Current 补点。R13-1 已核对 48/48 实测点。R13-2 有 44/48 点，七条 CE 加 RitualDance 的 8/12 子集为 −0.0475%。[历史分组数据](results/group_summary.csv) · [R13 来源与明细](results/r13.md)

R3-1 和 R6-2 旧完整 BCE 为 −0.0755% 和 −0.0761%，优先查跨类收益能否复现。R8-12 的旧 C/E 分别为 −0.2270%/+0.1206%，R9-3 的两类表现更接近，保留这两个独立方法可检验稀疏恢复。R13-2 在旧 Johnny 的逐 QP 替换计算中，QP27/32/37 分别为 +0.1484%、+0.2302%、+0.0747%，保留这三个位置及 KristenAndSara QP32 作预先指定的检查点。[历史类别结果](results/group_summary.csv) · [逐序列结果](results/sequence_bdrate.csv) · [逐 QP 数据](results/qp_bdrate.csv)

入选四个 R15 数值取本地 `experiments/ts_predictor_r15/{2,3,14,17}.csv` 的各 28 个 LB CE pass 点。输入 SHA256 前 12 位依次为 `4cc58b600d87`、`7b32e29b81e4`、`ad38643e0c04`、`9a27846949a7`。旧 Current 取 `rd_points.csv` 的 Fixed-NoPred 行中保存的参考列，按项目 PCHIP 公共区间积分。CSV 与特定服务器二进制的绑定待独立核验。R15-2/6 已有全路径等价验证，只占一个名额。[R15 机制与等价范围](TS_Predictor_R15_Codec_Implementation.md) · [旧参考 RD 点](results/rd_points.csv)

## 基线与冻结范围

- 实验参考源码为修复分支 `897eb689aedeec6248547b7dc710f56aad30d049`，其中 codec 修复提交为 `2605209`。现行服务器脚本直接读取已复制的本地工程，按实际构建输入的 SHA256 记录来源。与原冻结输入完全匹配时仍识别为 `897eb689`。每个方法在私有 `TypeDef.h` 中打开总开关并设置唯一实验模式，最后核验 EncoderApp 和 DecoderApp 的启动横幅。[修复版来源与前缀验收](TS_Predictor_Fixed_Anchor_20261201.md) · [本地源码构建](../../scripts/bugfix20/build.py)
- 正式参考为独立仓库的 `anchor_bugfix_20261201.csv`，SHA256 为 `416731989ceb81ff8c84307ea0f38d2e1967c5f7d6d16f2292b40a19e39bb408`。本地核对 28/28 个目标 RD 点均为 pass。该参考的原始二进制、帧数、服务器配置和输入身份仍以独立仓库的 manifest 为准，其中未核验项在正式配对时保留。运行脚本只启用 LBeu2 测试通道。
- QP 为 22、27、32、37。BasketballDrill、BQMall、PartyScene、RaceHorsesC 分别编码 250、300、250、150 帧。FourPeople、Johnny、KristenAndSara 各 300 帧。服务器 INI 的半帧值直接使用。入口脚本会核对最终 `jobs.txt` 中的每条命令。
- 输入为七份 8-bit 4:2:0 YUV，沿用站点 LBeu2 模板的 `encoder_lowdelay_nx2High.cfg` 和各序列 cfg。正式结果配对时以运行计划中的配置摘要核对参考条件。保留站点 Slurm 资源模板和原本的编码 1 次、解码 10 次配置，启用 decoded-picture-hash，重建输出指向 `/dev/null`。每个 RD 点使用单独的测试作业。
- 正式比较先求每序列的 Y、U、V 四点 BD-rate，再算 `(6Y+U+V)/8`。CE 按七条序列等权，BCE 按十二条等权。每个实际测得的 QP 另做单点替换的逐 QP 分析，缺失留空。跨机器的历史编码时间需单独核验可比性。

## 提交、续跑与结果回收

在服务器程序根目录 `zhy_HHI/HHI/` 运行 `./scripts/run_bugfix20_LB_CE.sh`。一次调用按顺序补编各方法，核对身份后提交该方法的 28 个点，再处理下一方法。程序位于 `HHI/bin/test_bugfix20_LB_CE/`，站点模板位于 `HHI/scripts/test_europe_5x/`。四个批次确定提交顺序，Slurm 槽位释放即可调度其它组的已提交作业。[服务器目录与零参数入口](../../scripts/bugfix20/README.md)

若在编译机搬运已有程序，`pack_server.sh` 直接导出 `scripts/bugfix20/dist/test_bugfix20_LB_CE/`。交付目录按服务器层级包含 `zhy_HHI/HHI/`、预留的 `zhy/test_bugfix20_LB_CE/` 和相对路径的 `SHA256SUMS`。构建机已有站点模板时，一并复制本轮必需的 PSS 文件。完整预编译集合在服务器可经同一入口复验并提交。

原模板只读。各实验私有目录保存 `LBeu2/ConfigLB.ini`、`Update2.txt`、`xbench.cfg` 和独立的空白 AJ2017_2 表。原生清理脚本只在新目录执行。Simulator 的生成阶段使用本地占位队列输出站点原生作业文件，核验 28 条后再从实验目录调用真实 sbatch。程序路径同时写入 INI 与 override，完整作业名包含实验编号。回执按点持久化，已接收的作业可在服务器续跑提交时跳过。输入、程序、配置指纹随计划保存。[原生任务准备](../../scripts/bugfix20/pss.py) · [Slurm 提交与回执处理](../../scripts/bugfix20/submit.py)

从源码编译只对实际构建输入计算摘要。准备运行时从站点 `scripts/test_europe_5x/LBeu2/cfg/` 取得配置，旧预编译包可用已记录摘要的文件补充缺项。原生 Simulator 生成任务需要七份有效的序列元数据，公共 LB 配置则在节点执行 EncoderApp 时读取。准备时公共配置已存在的任务保存配置副本及摘要，延后提供的任务记录 `deferred_base_cfg` 并指向模板同名文件。后者的实际执行版本需从站点另外核实。[运行说明](../../scripts/bugfix20/README.md)

每完成一个点，站点流程将结果写入 `zhy/test_bugfix20_LB_CE/<子实验>/AJ2017_2.csv`。回收时从同一目录关联 `plan.json`、`receipts.json` 和该 CSV。汇总前分别核对实测 RD 点、解码状态、编译模式与修复版参考。Slurm 接收回执只计提交进度。

2026-12-02 增加无参数的结果汇总入口。从服务器 `scripts/` 读取 `JVET-hhi.xlsm`，为每个方法产生工作簿副本。20 份工作簿和含全部逐点数据的 `汇总.xlsx` 集中在本轮 `reports/`。总表提供四点 BD-rate、逐 QP 分析、CE 时间比，并注明模板参考与修复版参考的匹配情况。[运行命令与输出说明](../../scripts/bugfix20/README.md#汇总当前结果)

## 验证及下一阶段

| 本地验证 | 非专家版覆盖 |
|---|---|
| 方法和宏 | 20 个 TypeDef 默认逐个编译 C++ probe，核对实际模式及默认来源。四个批次和单项提交入口与同一清单一致 |
| 完整程序 | 20/20 套 Release EncoderApp、DecoderApp、parcat 共 60 个可执行文件。程序摘要、配置、共同构建 ID `f46d754c1a82…` 及编解码器的 TypeDef 模式横幅均通过核验 |
| 直接复制交付 | 上一版交付目录的 146 个文件在独立复制后通过 SHA256 核验。当前导出将运行 cfg 集中在站点模板下。每套程序均从复制后的程序目录定位 |
| 提交和续跑 | 真实 Simulator 为 20 组各生成 28 条原生作业。独立复制件在模拟 Slurm 首次获得 560 个不同作业的回执，重复同一条命令新增 0 个。本地另存的预检目录含 20 张空结果表和 560 个作业脚本，提交回执数为 0 |
| 上一版离线源码实编 | 两个独立工程目录都没有 `.git`，工具路径中也没有 `git` 或 `tar`。R3-1 用新版 CMake 和六个运行脚本从零编出三程序，输入摘要 `8a07248fc10f…`。R6-2 用旧版 CMake 和完整测试源补编，954 个输入匹配原冻结摘要 `5cb93c81fcf9…`。这两个旧摘要均含当时打包的八份配置。各自模拟提交 28 个作业，重跑各新增 0 个 |
| 配置读取阶段 | 同一原生 Simulator 在七份 CE 序列配置齐全、公共 LB 配置缺席时生成 28 个作业。去掉序列配置后生成 0 个作业，原生程序仍返回 0。入口核验 28 个实际作业并指出缺失的序列文件 |
| 仅用站点配置的实编 | 在没有工程 `cfg/`、预编译程序或旧配置包的独立目录，从源码生成真实 R3-1 的 EncoderApp、DecoderApp 和 parcat，代码摘要 `5a50bf2ee738…`。模板起初仅有七份 CE 序列配置，首次模拟提交 28 个点。随后将公共配置放到模板同名路径，方法目录内的链接可读，重跑新增 0 个 |
| 已有提交回执 | 使用上一版脚本和真实 R3-1 程序生成计划并取得 28 份模拟回执。仅更新四个辅助脚本，移走旧包的 `ctc/` 后重跑，计划及回执字节一致，新增提交 0 个 |
| 异常及结果保护 | 继续覆盖配额恢复、丢失回执、失败、冲突、摘要或命令发生变化及已有结果保护 |
| 正式数据 | 本次真实 Slurm 提交 0，视频编解码 0。修复后的 BD-rate 和整机编码时间待服务器回传 |

Linux x86_64、GCC 11.4、CMake 3.22.1。本轮 19 项测试全部通过。在仓库根目录运行 `python3 -B scripts/test_bugfix20.py` 可复验源码快照、不带工程 cfg 的编译、站点模板优先、公共配置延后就位、序列缺失、已有宏切换、混用检查、目录交付和中断恢复。站点相关用例默认读取 `scripts/test_europe_5x/`，也可用 `PSS_TEST_TEMPLATE` 指定。缺少站点 Simulator 时对应测试显示跳过。

分析先看第一批的历史收益能否复现。复杂度按同机、同配置、同序列和 QP 配对的 `EncT[s]` 比较，编码计时与排队、重复解码时间分别记录。已登记独立 Current 的 28 个有效 RD 点可用于核对曲线，历史运行身份不足时整机时间比保留为未知。R3-1 此前的 100.8% 编码时间目标需靠匹配计时验证。优先扩展到 B 的方法应兼顾 CE 收益、序列及 QP 稳定性与时间开销。完整 BCE 的收益目标仍为 −0.05%，−0.08% 和 −0.10% 是更高收益档。[既有复杂度验证范围](TS_Predictor_R3_R6_Exact_Optimization.md)
