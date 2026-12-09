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

## 给脚本窗口的交接单

1. 轮次 `ts_r18_lattice`，工程 `HHI_TS_amp_rd`、分支 `codex/ts-amplitude-rd`，从 `d751281` 导出私有源码，复用 `f8e8216` 的同入口检查。方法见本页。
2. 总开关 `JVET_BJUT_TS_FIXED_PREDICTOR=1`，运行名 `current`。试算顺序为 Current、R18-1 原幅度、R18-2 自身秩、R18-3 含后继、Current。启动核对 `TS_FIXED_PREDICTOR=current` 及 `TS R18 lattice-J=v1`。
3. 修复 Current 归档 `57cff82d05657681e6ea644447fcb8a72bef791d`。参考沿用 R17 LBeu1 同起点、同 QP 的原生 32 帧回执。私有运行仅用于观测。
4. LBeu 的 BasketballPass、BQSquare，先 96–127、QP32 两点，满足条件后补 352–383 和 QP27 至 8 点，每点 32 帧。进一步的 QP22/37 按证据与预算另行登记。
5. 私有 EncoderApp 加原版 DecoderApp。记录 J、估算率、实际失真、进入与退出竞争次数、修改幅度数、后继引起的选择改变、有限样本和双端校验。共享既定六个编码核。压缩日志并复用原始码流。
6. 分点、条带类型与亮度调用位置汇总，同目录带回指纹、回执和 Lean 重放结果。观察时间单列。
7. 本地分阶段验收，原始位置 `runs/ts_amp_r18`，与 R17 实编分开。脚本窗口请回复最小复制清单、无参数运行与汇总命令、输出位置和实际验证结果。
