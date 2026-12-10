# R18 · 邻居幅度映射对 TS 量化的反馈

2026-12-09，独立分支 `codex/ts-amplitude-rd`。本轮固定修复版 Current 的预测和码字。只在复原 Current 的观察器内比较亮度试算，不把候选返回原编码递归。

## 一次幅度改变的实际作用域

对正幅度 a，Current 预测 h 是左、上两个幅度的最大值。秩 m(a,h) 在 a=h 时为 1，在 a<h 时为 a+1，其余为 a。任一幅度由 t 增到 t+1，t≥1。它在自己右侧或下侧系数 b 的另一个预测邻居记作 u，固定该系数的幅度价格 F。则该后继的**新价格减原价格**恰为

```text
[u ≤ t] · ([b = t] − [b = t+1]) · (F(t+1) − F(1)).
```

当 u>t，预测值没有变化。否则只有两个相邻幅度交换秩 1 与 t+1。减一是逆过程。右、下以外的系数没有用到这个父幅度。纯旁路时价格与 h 无关，增量为零。这条公式也处理 F(1)>F(t+1) 的情况。它给出不同于单点就近舍入的选择理由。例如两个正后继恰为 t+1，且其它邻居较小，两个新命中可以抵消父系数自身增加的失真。

## 冻结路径上的局部问题

取同一入口 Current 的 TS-RDOQ 结果 q⁰。固定零位置、各非零符号、整个 TU 的初始幅度概率价格及从 q⁰ 按实际扫描算出的 CF0、CF2、CF10 路径。每个正幅度按原幅度、减一、加一的顺序比较，限于 1 至 32767，越界项归回原值，同价保留在先项。每个位置只访问一次。亮度位深 10、变换动态范围 15，启用普通 TSRC。帧内亮度与帧间单独亮度在原始估价器上分别使用对应的真实 distScale。目标函数取整数

```text
E(q) = Σᵢ [round(256 × distScale) × (源残差ᵢ − DQ(qᵢ))²
          + 256 × Fᵢ(m(|qᵢ|, hᵢ))].
```

DQ 用项目原生反量化，包括 q<64 的插值、符号与截断。F 是 Q15 幅度价，CF0 直接使用绝对值的旁路长度，CF2 和 CF10 使用各自的阈值和余值。冻结路径上，零位置、符号和显著组保持原值，这些常量项在比较中相消。实际估价时让 CABAC、组预算和重建全部重新运行，纳入真实失真和双边滤波。E 仅用于提出备选 q，最终比较量取包含此前最佳变换的原生 J。

位置 (x,y) 按 (x+2y) mod 3 分色。每个幅度项只读自己、左、上，三者颜色不同。因此同色变量的目标差可独立相加。每一色取各自最小值即得到给定另外两色时的乘积候选集最小值。按 0、1、2 顺序各走一遍，得到单调下降或相等的 E。该结论限于上述冻结目标与每一色的可行域。实际 J 可能上升，须保留净损失与反例。

## 对照与判读

- R18-1 用相同价格表与反量化，只用幅度自身作秩。它检验重新搜索非零幅度本身的贡献。
- R18-2 根据进入当前颜色时的左、上幅度计算自己真实的映射秩，只对自己计价。
- R18-3 同时计入右、下的精确增量。对照 R18-2 衡量邻居反馈的贡献。三者的实际 CABAC 估价一律使用 Current 的真实映射。

每个工作点只有一条真实编码路径。先从同入口运行原方法，再独立试算三种方法，最后重跑原方法并提交。匹配原始 32 帧的码流字节、PSNR 位样、逐幅比特及双端 MD5。只存分层统计和有界位样。原始样本和计算复杂度均按观察模式标识。R17 首批同入口结果显示直接 J 与竞争后的 J 可以显著不同，本轮以 `min(p,J新) − min(p,J原)` 为主要局部比较，p 是 TS 试算前已经得到的最佳变换代价。

先用 BasketballPass、BQSquare 两个 96–127 窗口、QP32 检查实际活动、复原和反例。两个窗口中 R18-3 的竞争后 J 均下降且至少一个优于 R18-2 时，才把相同对照拓展到 352–383 及 QP27。若两序列各自合并两个起点都优于原路径及 R18-2，再单独考虑其它 QP。未查看的新素材仅用于后续独立验证。所有 J 对照均只登记收集结果。

## 实现与复现

程序从固定 Git 源导出。三个诊断槽只在 `xRateDistOptQuantTS` 完成整组清零判决后接入。本轮不再切换语法角色，三个槽都读取 Current 的真实映射。以 `srcCoeff` 为 TS 原始残差，构造三个整块的有符号候选平面，调用原生 `dequant` 后恢复原平面。普通 TS 下 DepQuant 分派至 `Quant::dequant`，TS 逆变换逐点复制反量化结果。试算后恢复入口，再次执行原方法，逐次检查原生代价、系数、CBF 和估价器计数。[导出和埋点](../../scripts/ts_r18/build.py) · [三色选择和采集](../../scripts/ts_r18/lattice.h) · [程序指纹](results/r18_lattice/protocol.json)

Lean 从原方法的完整量化系数开始，沿分组扫描独立推导两遍截止，重算每一个候选平面的反量化结果。规格中的符号与源相同。非零幅度限制使有符号 15 位输入裁剪保持恒等，QP 的 per 取 0–12，rem 取 0–5。倍数为 `floor(256 × distScale + 0.5)`，最大 2²¹。每个失真项至多 2⁵¹，每个定点幅度价至多 2⁴³。TU 面积上界 1024。按原表与这些约束，所有项和单次扫描累计差均可用 int64 表示。纯旁路与零位置都不使用父幅度变化来更新价格。

证明将整个有限目标按当前颜色的唯一变量重排，覆盖上、左边界的固定零变量。C++ 对两个后继只计算本次交换的价差；Lean 的样本复核直接重算三个完整项。每个编码进程按方法、面积和是否发生编辑或后继影响最多抽取 27 个完整 TU。每份原生输出仍需通过相同 Current 的字节及逐图校验。[Lean 目标及证明](../../lean/TSPred/Lattice.lean) · [全 TU 差分](../../lean/CheckLattice.lean) · [结果审核](../../scripts/ts_r18/report.py)

以下采集与复算命令使用已经冻结的程序。复编用独立 `--probe` 目录，并对采集、汇总两步同步改用复编 SHA、独立 `--folder` 和新的 `--out`。工作点编号沿用 R17 的 `j_capture.CASES`。

```bash
python3 scripts/ts_r18/build.py --prepare --probe runs/ts_amp_r18/rebuild
python3 scripts/ts_r17/j_capture.py --probe runs/ts_amp_r18/lattice --folder runs/ts_amp_r18/j_current --digest 8f4afc8caf8a2fbffc4aa0494bece59ff43c3ea40080bd45b88a5a8deecb943a --case 0
python3 scripts/ts_r17/j_capture.py --probe runs/ts_amp_r18/lattice --folder runs/ts_amp_r18/j_current --digest 8f4afc8caf8a2fbffc4aa0494bece59ff43c3ea40080bd45b88a5a8deecb943a --case 1
python3 scripts/ts_r18/report.py --probe runs/ts_amp_r18/lattice --folder runs/ts_amp_r18/j_current --digest 8f4afc8caf8a2fbffc4aa0494bece59ff43c3ea40080bd45b88a5a8deecb943a --cases 0 1 --out runs/ts_amp_r18/pilot_recheck
```

## 两个 QP32 试点

两个 96–127 窗口合计 1,211,462 次试算入口，64 幅图像和两个码流均与 Current 一致。额外核对了 309 个状态指纹、144 对原生 J，以及 42 个完整 TU 的 3,296 个位置和 9,888 个反量化值。三个 cutoff 都得到实测。篡改原生代价和最终幅度的输入均被拒绝。两点共四份压缩日志 34,129 字节。

| 素材 | 原幅度计价 ΔJ | 只计自身秩 ΔJ | 计入后继 ΔJ | 后继改变单点决策 | 严格改善 / 退化 |
|---|---:|---:|---:|---:|---:|
| BasketballPass | −0.00516% | −0.02076% | −0.04645% | 30,818 | 8,177 / 1,355 |
| BQSquare | +0.00281% | −0.03710% | −0.08772% | 88,841 | 42,171 / 9,676 |

表中均为计入在先变换的 J。右两列针对 R18-3。其中“后继改变单点决策”在 R18-3 自身当前颜色入口上比较有无后继价格，前面颜色已经发生的变化会改变后面的幅度邻域。两条均达到延伸条件。逐点反例表明，即使 E 单调，真实 J 仍会退化。[分层结果](results/r18_lattice/pilot/windows.csv) · [原始匹配回执](results/r18_lattice/pilot/receipts.csv) · [证明及差分](results/r18_lattice/pilot/identity.json)

### 验证锚点实际选中的亮度块

原生 Current 解码给出的两个 QP32 试点只分别有 39 和 537 个亮度 TS TU，远少于全部 382,948 和 828,514 次搜索入口。新增一个仅供观察的版本，随亮度 TU 复制原生 J、先前最优、估价位数、系数变化标志和身份指纹，重新量化时清空。在真正执行最终语法写入时聚合。先核对 TU 的位置、尺寸、POC 和所有有符号系数，再按幅度写出顺序把每一图像的形状与系数摘要同先前独立解码的全体亮度 TS TU 核对。丢失、陈旧或无法核对的记录单独计数。

新观察要检查两项。其一，同一试点的原轨迹统计应可重现。其二，筛选到最终使用的亮度块后，R18-3 的实际局部增量能否在两个序列上都优于 R18-2。该子集按原方法选入，能量化替换现有 TS 块的可能性。备选方法才可能新增的块只能在原搜索入口的统计中看到。两套输出都要保留。复测试点只计为同一工作点。扩展的 8 个点中每个点只采集一次带此标志的版本。

14:31，带亮度追踪的程序复现了第一版两个试点的全部入口汇总、分层样本和反量化样本。576 个最终亮度 TS 块与原解码轨迹一致，零缺失、零失配。R18-3 在 BasketballPass 实际选中的 39 块中改动 3 块，三次都降低 J，净降 1.571 等效比特。BQSquare 的 537 块中改动 45 块，35 降 10 升，估价位数减少 96.25，折算失真增加 69.63，净降 26.61。相同两个工作点的 R18-2 分别净降 0.93 和 13.09 等效比特。试点重复记录见 `runs/ts_amp_r18/selected_two`。[程序身份](results/r18_lattice/selected_protocol.json) · [选择状态传播](../../scripts/ts_r18/selection.py) · [实写观察](../../scripts/ts_r18/selected.h) · [逐图签名复算](../../scripts/ts_r18/selected_results.py)

### 独立验证门槛

将 R17 预留、尚未用于选择的两段源素材用于本轮同入口复核。RaceHorses 160–191 和 BlowingBubbles 256–287 位于此前完整 Current 诊断使用的前 150 和 250 帧之后。QP27、32，四个新参考点分别实编并读回。若开发集两条素材各自的全部合格试算和最终写入子集都满足 R18-3 竞争后 J 合计低于 Current 与 R18-2，才启动这部分观察。对新素材重复同一判断。四项参考均已通过 dry-run，复测只使用 Current 的实际码流与后续参考图。[独立样本定义](results/r18_lattice/holdout.json) · [执行及触发条件](../../scripts/ts_r18/holdout.py)

### 从单点局部极小值出发的反例搜索

考虑同一行里两个相邻且已命中的正幅度，同时移动可保持命中，单独移动可能损失命中。为检验冻结能量中是否存在这种阻碍，取 R18-3 已落盘的完整 TU 样本。先重复三色选择到在原三个可行幅度内任一单点均无严格改善，再分别在这个状态上尝试一整行或一整列的最佳替换，比较是否仍有严格下降。幅度候选始终以最初 q⁰ 为中心，平手优先保留当前值。任一步只接受严格下降。样本来自先出现的几何/操作类别，只用于寻找反例。

以行方向为例，行内第 i 项的价格为本位置的失真和映射价加上下一行同一列的映射价。前者只涉及上一列的新幅度与当前新幅度，后者只涉及当前新幅度和固定的下一行左邻。所以上一列的候选编号就足够作为动态规划状态。定义 Vᵢ(b) 为当前幅度 b 条件下的最小行前缀代价，令 Vᵢ(b)=minₐ[Vᵢ₋₁(a)+Cᵢ(a,b)]。列方向转置。仅在两个素材上均出现单点稳定而行或列仍可降低 E 的真实反例时，再考虑这种耦合机制的原生 J 检验。

在两个试点的 18 个反馈方法抽样 TU 中，三色第一遍后已没有单点改善。BasketballPass 有两个块仍存在整列改善，BQSquare 暂无。第 17 条样本的 16×16 块中，第 57、73 号位置都从幅度 2 改为 1。分开改分别增加 4,130,847 和 7,671,573 个整数单位，一起改反而减少 4,766,412 个单位，即 0.5682 个等效比特。每个整数单位为 1/(256×32768) 比特。这里只记录冻结目标的反例。继续用同一规则检查扩展样本。

Lean 在反方向按后缀求解相同链问题，证明返回路径可行、代价达到且不大于给定候选域的任一行路径。另证明共同后继的交互项等于该处两次幅度变更的混合差。核查器在各位置检查单点局部最小，逐条重算候选集合、下一行代价与最佳整行增量。候选组合不超过 128 项的 275 行或列另以穷举核对。第一版可执行函数因返回闭包重复计算整个后缀，已停止那次重放。改为显式三状态表后，证明与样本检查通过，篡改整行增量的输入被拒绝。[动态规划与证明](../../lean/TSPred/LineSearch.lean) · [复核入口](../../scripts/ts_r18/line_screen.py) · [实际反例](results/r18_lattice/line_proof/samples.csv) · [核验回执](results/r18_lattice/line_proof/identity.json)

## 8 点开发结果与第二次迭代

全部 7,305,230 个入口和 256 帧验收完毕。额外检查 1,839 次状态指纹，Lean 差分 576 对原生 J、168 个完整 TU、12,384 个位置和 37,152 个反量化值。全套观测与解码日志压缩后 140,355 字节。两个重复试点的统计和样本均逐行相同。

| 计量范围 | R18-1 原幅度 | R18-2 只计自身秩 | R18-3 计入后继 |
|---|---:|---:|---:|
| 全部试算，四区间等权 | −0.00070% | −0.02673% | −0.06375% |
| BasketballPass 最终 307 块 | +0.07114% | −0.02475% | −0.04712% |
| BQSquare 最终 3,210 块 | +0.07789% | −0.01645% | −0.04188% |
| 最终 3,517 块合并 | +0.07749% | −0.01695% | −0.04219% |

上表均为竞争后 J，最终块按原 J 总额合并。两条序列在全搜索和最终块上，R18-3 的净降幅均超过 R18-2。最终块的 8 个测点均改善。相对 R18-2，BasketballPass 352–383 在 QP27 净少省 0.150 个等效比特，QP32 持平。R18-3 改动 206 个最终块，155 个变好、51 个变差，估算率降 560.159 位，折算失真升 402.705 位，净降 157.454 等效比特。这两个量仍然属于同一原搜索入口，不能将它们直接计为码流长度。已达到独立复核条件。[全试算](results/r18_lattice/selected8/equal_intervals.csv) · [逐点最终块](results/r18_lattice/selected8/final_writer/points.csv) · [按序列和条带](results/r18_lattice/selected8/final_writer/summary.csv) · [覆盖](results/r18_lattice/selected8/final_writer/coverage.csv)

72 个后继试算的分层见证中，重复三色选择均不能再降低目标。整行或整列联合改动却有 3 个反例。BQSquare 在 QP27 第 117 条见证中，同列的 5、5、3 同时改为 4、4、4，减少 17,600,004 个整数单位，而三项单改分别增加 49,930,957、19,882,555 和 5,180,404。两素材均达到预定的机制筛选条件。对 1,228 条链重算完整 DP，其中 1,100 条另经穷举核对。[原生 TU 见证](results/r18_lattice/line8/samples.csv) · [独立计算](results/r18_lattice/line8/identity.json)

下一项同入口比较取有上述反例的 BasketballPass QP32 和 BQSquare QP27，均为 96–127。依次测试 R18-3、R18-4（同一三选一集合上，三色重复到单点稳定）、R18-5（从 R18-4 出发，只采用降幅最大的一整行或一整列）。R18-4 每轮平手保持当前值，最多检查 64 遍，超限判为未通过。R18-5 先行后列，各自从零开始，同价时保持原链或此前首个改善，链内同价的路径取字典序最小幅度。仍然只输出 Current。除入口和成流验收外，要求 R18-3 与上轮的同点比较完全一致。只有 R18-5 相对 R18-4 在两条素材的全部入口及最终块都严格降低 J，才继续扩大行列试算。

### 12 月 10 日恢复与复算入口

12 月 9 日中断时，行列观察器只完成了部分编译，两个新素材参考点未结束。12 月 10 日将未完成的原始输出和 SHA256 保存到独立恢复目录，重新从对应区间起点编码。三套 R17 发布程序的编解码器和测试可执行文件逐项比对通过。R18 的 8 点 J、写入块和 DP 结果重新从观察日志计算，全部文件一致。[恢复记录](results/r18_lattice/recovery_1210.json)

行列试算单独构建。R18-3 作为原生对照，R18-4、R18-5 以同一遍选择为起点。恢复时对照的估价与样本、原始输出的 TU 数和逐幅系数摘要均须相等。位于一条链外、但紧邻动态变量的下一行或下一列幅度价也计入目标。C++ 在各行列上从后往前求解，Python 按相反次序检查整条链、最终有符号系数和目标差，Lean 重算可达最小值。纯零与没有相邻正值的链在单点稳定后可跳过。[搜索实现](../../scripts/ts_r18/line.h) · [源码和权重身份](results/r18_lattice/line_protocol.json)

下列命令使用本轮冻结程序。若重新构建，可用 `python3 scripts/ts_r18/build.py --prepare --selected --line --probe runs/ts_amp_r18/line_rebuild`，后续同时更换观察器目录和 SHA，使用独立的输出目录。

```bash
python3 scripts/ts_r17/j_capture.py --probe runs/ts_amp_r18/line_1210 --folder runs/ts_amp_r18/j_lines --digest 560b4328fc9e9bf36ec59efe771b789bb6bc9513d94a1ac3f9b1030b7f4d6989 --case 0
python3 scripts/ts_r17/j_capture.py --probe runs/ts_amp_r18/line_1210 --folder runs/ts_amp_r18/j_lines --digest 560b4328fc9e9bf36ec59efe771b789bb6bc9513d94a1ac3f9b1030b7f4d6989 --case 5
python3 scripts/ts_r18/report.py --probe runs/ts_amp_r18/line_1210 --folder runs/ts_amp_r18/j_lines --digest 560b4328fc9e9bf36ec59efe771b789bb6bc9513d94a1ac3f9b1030b7f4d6989 --cases 0 5 --out runs/ts_amp_r18/line_rerun
python3 scripts/ts_r18/selected_results.py --folder runs/ts_amp_r18/j_lines --panel runs/ts_amp_r18/line_rerun --out runs/ts_amp_r18/line_rerun/final_writer
python3 scripts/ts_r18/line_screen.py --folder runs/ts_amp_r18/j_lines --panel runs/ts_amp_r18/line_rerun --out runs/ts_amp_r18/line_rerun/chain
```

原三种方法的完整开发网格使用 `--probe runs/ts_amp_r18/selected`、`--folder runs/ts_amp_r18/j_selected` 和 `--digest 5a668aa5be5091d5afafa73096728bf58b4bb6b921701b049d5bce618d571624`。编号 0–15 对应两个起点、两个素材和四个 QP。独立观察的命令是 `python3 scripts/ts_r18/holdout.py --case 16`，按 16–19 分点。再用同一版 `report.py` 及 `selected_results.py`，观察目录改成 `runs/ts_amp_r18/j_holdout`，汇总编号为 `--cases 16 17 18 19`。

## 给脚本窗口的交接单

1. 轮次 `ts_r18_lattice`，工程 `HHI_TS_amp_rd`、分支 `codex/ts-amplitude-rd`，从 `d751281` 导出私有源码，复用 `f8e8216` 的同入口检查。方法见本页。
2. 总开关 `JVET_BJUT_TS_FIXED_PREDICTOR=1`，运行名 `current`。试算顺序为 Current、R18-1 原幅度、R18-2 自身秩、R18-3 含后继、Current。启动核对 `TS_FIXED_PREDICTOR=current` 及 `TS R18 lattice-J=v1`。行列组改为 Current、R18-3、R18-4 单点稳定、R18-5 最佳单行或列、Current，另查 `TS R18 line-J=v1`。
3. 修复 Current 归档 `57cff82d05657681e6ea644447fcb8a72bef791d`。参考沿用 R17 LBeu1 同起点、同 QP 的原生 32 帧回执。私有运行仅用于观测。
4. LBeu 的 BasketballPass、BQSquare 各 96–127、352–383，QP22/27/32/37 共 16 点，每点 32 帧。独立样本为 RaceHorses 160–191 及 BlowingBubbles 256–287，QP27/32，另计四个配对观察点。行列组仅 BasketballPass QP32 与 BQSquare QP27 的 96–127 两点。
5. 私有 EncoderApp 加原版 DecoderApp。记录 J、估算率、实际失真、进入与退出竞争次数、修改幅度数、后继引起的选择改变、有限样本和双端校验。最终亮度追踪版另查 `TS R18 selected-Y=v1`，每程序至多 32 个逐图摘要和 12 个分类行。共享既定六个编码核。压缩日志并复用原始码流。
6. 分点、条带类型与亮度调用位置汇总，同目录带回指纹、回执和 Lean 重放结果。观察时间单列。
7. 本地分阶段验收，原始位置 `runs/ts_amp_r18`，与 R17 实编分开。脚本窗口请回复最小复制清单、无参数运行与汇总命令、输出位置和实际验证结果。
