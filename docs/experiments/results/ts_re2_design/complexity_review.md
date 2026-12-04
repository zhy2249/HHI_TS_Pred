# RE2：有收益方法与下一轮候选的源码计算复杂度

源码固定于 `c7ac9afb53053f97cea80a884ef19609c63b78b7`。逐一核验的 26 个源码/规格 blob 与上一轮相同。本报告只分析源码工作量，不采用实验日志耗时、编码时间比或合成夹具时间，也不把局部操作数转换成整机时间百分比。

## 1. 当前结论

**R6-4 是最新较强收益方法中，源码结构最值得优先保留的低负担路线。** 它已实际使用 R36 exact 内核，密集邻域至多 9 次 CI 查询，Writer 已复用同次 CG 的 remap，没有冻结 CF、私有 Ctx 或最终 q 的概率语法回放。R8-11 与 R8-16 的收益也值得继续验证，但它们的额外工作不能仅用 11 次 CF 查询概括。

最新完整 CE 中，R8-11 为 −0.131856%（3/7 序列改善）、R8-16 为 −0.120534%（7/7）、R6-4 为 −0.119325%（6/7）。这些收益仅用来确定源码审查重点。R8-17、R15-8/11 等 RE1 后半组仍在既有队列，不重复安排新编号。完整收益来源：[RE1 overview.csv](https://github.com/zhy2249/HHI_TS_Pred/blob/c7ac9afb53053f97cea80a884ef19609c63b78b7/docs/experiments/results/ts_re1_20261204/overview.csv)。

拟定的 10 个现成候选包含 **9 个单当前邻域 CF 方法 + 1 个整数多目标方法**。它们没有 ABC 历史专家重评，但比 RE1 的方法构成更偏 CF，尤其 3 个 R9 仍有未共享的重复 cost 计算。因此这轮应叫“机制验证”，不能宣称计算量比 RE1 更低。

## 2. 单次局部调用的量级

CI 指整数 `syntaxCost`，CF 指冻结概率 `RateTable.cost`。`n<=5` 为非零物理位置数，`u<=5` 为不同幅值数。表中是一次 dense 局部选择的源码上界。它不包含后续 Writer/replay 再次调用，不代表相同数量的 CPU 指令。稀疏早退、重复值以及编译器消除会减少实际工作。

| 方法 | CI / CF 查询上界 | 查询之后的主要工作 | 完整路径的区别 |
|---|---|---|---|
| **R6-4** | **9 CI** | 至多 6 候选×5 不同幅值，即 30 次缓存项评分；sum 加单位置最大正节省 | Writer CG 内缓存；没有 CF 私有回放 |
| R6-1/2/5/6/7 | 9 CI | 前缀 raw 评分和至多 5 项 guard | 同上；稀疏分支没有 CI 搜索 |
| R13-2 | 9 CI | 至多 30 个加权 KeepHit 损失项 | 无反馈与 CF；尚无通用 Writer remap 缓存 |
| R14 G2 / G4 | prepare 9 CI；必要 commit 另≤2 CI | near/far 损失共享；3/5 个权重输出最多18/30次候选比较 | Writer 单次预遍历和缓存；有 TU 状态与 CG 清零恢复 |
| **R8-11** | **11 CF** | P0≤6，至多30损失项，另≤5贡献求 guard | CF快照、RDOQ私有Ctx与最终q回放；Writer尚无同类缓存 |
| **R8-15 / R8-16** | **11 CF** | P1≤11，至多55损失项 | 两者 dense 工作量相同，仅稀疏 fallback 不同 |
| R8-10 / R8-12 | 11 CF | 30项初始loss + 至多30项identity-trim扫描 | trim复用loss，不重新查询CF |
| R8-17 / R8-18 | 11 CF | 初始loss≤30/55；6个full/删一情景，两遍扫描≤72/132个缓存分数项 | 不进行历史目标策略重评，不因删一增加CF查询 |
| **R4-4** | **105 CI** | 旧R3父评分≤45，加当前五点方向重排≤60 | 当前没有R36动作内核或CG remap缓存；没有CF回放 |
| R15-4 | 不给未经推导的固定CI查询次数 | P≤6，G K4最多18个增益候选访问；64槽精确CI cache；map/unmap处理≤4目标 | Writer CG缓存；无CF与历史状态 |

### R6-4 的 9 CI 确认

`TsR36Exact.h` 第 23–32 行只对不同幅值读取 `C(a)` 和可能被较大候选使用的 `C(a+1)`。Current 为 max(L,U)，必在支持内或等价 identity，因此最大支持幅值不会需要 `a+1`，至多 `u+(u-1)<=9` 次查询。`C(1)=1` 直接使用整数常量。

第 94–113 行的 R6-4 对所有候选计算 `sum+maxSaving`，全部使用已经保存的 cost。它没有先调用旧 R3，再额外重排。重复幅值的 multiplicity 只乘总和，不乘单位置最大节省，保持删除一个物理位置贡献的规则。因此 R6-4 比 R3/R6 的普通前缀/guard路径多一些有界累加比较，但没有多出 CF 或嵌套父模型。

来源：[TsR36Exact.h](https://github.com/zhy2249/HHI_TS_Pred/blob/c7ac9afb53053f97cea80a884ef19609c63b78b7/source/Lib/CommonLib/TsR36Exact.h)，第 9–113 行；[ContextModelling.h](https://github.com/zhy2249/HHI_TS_Pred/blob/c7ac9afb53053f97cea80a884ef19609c63b78b7/source/Lib/CommonLib/ContextModelling.h)，第 591–608、793–803 行。

### R8 不是按候选数重复查询 CF

R8 先预计算 `C(1)`、各位置 `C(a)`、`C(a+1)`，所以 P0→P1 的查询上界保持 11，变化主要是30→55个缓存loss项。R8-10/12 的稳健目标、R8-17/18 的minimax都用同一个loss矩阵。尤其删一情景保持候选集固定，不能删除了某个唯一幅值样本，就顺带把它对应的候选也删掉。

R8-11 在 dense 中仅当 raw winner 与 Current 不同且未过guard时回identity。R8-15/16 dense算法相同，15在`n<3`保留Current，16用Smax。R8-3/6只把对应Smax的双直接非零稀疏分支换成min；在稀疏分支不运行CF候选搜索。它们可作为旧不利结果的低增量规则复测，但其整条CF基础路径仍存在。

来源：[TsR8Prediction.h](https://github.com/zhy2249/HHI_TS_Pred/blob/c7ac9afb53053f97cea80a884ef19609c63b78b7/source/Lib/CommonLib/TsR8Prediction.h)，第 30–145 行。

### R14 不是3/5套完整重新搜索

R14 对每个候选只算一次nearLoss和farLoss，再线性组合到3或5个权重输出。G4比G2增加的是这些组合/比较，并非把CI或KeepHit重新计算五次。PAIR增加微状态而不增加候选loss计算。commit只有在动态模式、当前实际幅值非零、dense且near/far都存在、不同权重确实选出不同赢家时，才进入最多2次CI的反馈评分。

R14 Writer预遍历和Reader目前仍会对零位置调用prepare。pure-bypass虽然不映射，非零值仍提供反馈。这两类位置不能混为一谈。

来源：[TsR14Prediction.h](https://github.com/zhy2249/HHI_TS_Pred/blob/c7ac9afb53053f97cea80a884ef19609c63b78b7/source/Lib/CommonLib/TsR14Prediction.h)，第 23–123 行。

## 3. 三个 R9 候选的真实差异与现实现负担

### 规则核对

**R9-1 与 R9-2** 的dense路径完全相同：P1候选、k=0、`S+B`目标，`B=max(0,max_i[C(a_i)-C(M(a_i,p))])`，相同Current-first tie。唯一算法差别为`n<3`时：R9-1保留Current，R9-2用Smax。因此它们正好补齐P1下raw/identity-trim与S0/Smax的对照。

**R9-7** 使用同样P1、Smax、S+B，改用protect-one映射：保护幅值1，命中p映射到2，p≤2规范为identity。完整编码器也有与之配套的既有量化候选规则：`action.protect`非零时，allowUp是`up==predictor && predictor>protect+1`，所以命中映射到2仍可以增加up。它没有R9-11/12那样的owner层额外量化RD搜索，但不能描述成“只是评分参数变化，原map(up)==1规则完全未变”。

来源：[TsR9Prediction.h](https://github.com/zhy2249/HHI_TS_Pred/blob/c7ac9afb53053f97cea80a884ef19609c63b78b7/source/Lib/CommonLib/TsR9Prediction.h)，第 15–89 行；[QuantRDOQ.cpp](https://github.com/zhy2249/HHI_TS_Pred/blob/c7ac9afb53053f97cea80a884ef19609c63b78b7/source/Lib/CommonLib/QuantRDOQ.cpp)，第 1384–1403 行。

### 151 CF 的含义与编译器边界

当前R9没有R8那样共享候选cost表。每个`r9Objective`对每个非零位置调用一次映射后cost及一次identity基准cost，至多10个CF表达式。P1最多11个值，bestForK先算incumbent，再扫描全部候选，因此核心循环最多12次objective，即 **120 CF表达式**。函数还生成R8-12 parent（≤11 CF），最后计算`d.score`和`d.baseScore`（另≤20 CF），合计源码保守上界 **151 CF / query**。

这151不是强制机器码调用数。只用`.action`的路径，编译器可能消除末尾诊断、parent或公共子表达式。源码没有显式动作专用分离，不能保证这种消除，也不能给出精确的已编译内核成本。即使末尾与parent都消失，候选目标的源级循环仍反复写出最多120次CF计算，没有明确的共享矩阵保证。R8-16已经有≤11次CF查询及55个缓存项；三种R9的当前实现明显存在更多重复工作的结构风险。

三种R9仍是单当前邻域，不是ABC历史专家。这允许将其作为机制验证纳入现成10组；同时应明确它们是该10组中局部cost常数较高的部分。

## 4. 不应遗漏的完整调用路径

RDOQ在当前level循环之前固定一次predictor/action，各个量化候选共用，不能把“移出level循环”当作尚未做的优化。每个TU可以有多个量化试验，因此最终一条码流上的TS系数数目不能直接当作选择器调用总数。

CF方法另外需要：相关TU私有`Ctx rateTrial`，每CG冻结3个直接非零类别的cost快照，CG最终q确定后按实际语法顺序回放来推动后续CG概率。这个final-q replay是后续预测语义的一部分，不能省去。R9还建立逆scan vector并读取历史位置索引，R8不需要这一专家几何基础设施。

Writer的R6/R15已有同次CG内remap缓存，R14有系数顺序的预遍历与缓存。R8/R9目前走通用入口，多pass可能重新调用选择器；private replay也有同样的重复机会。Decoder的R8/R9/R6通常只在regular非零幅值恢复时调用一次选择器，R14则另外逐位置维护状态。没有全链路人口和调用计数，无法把表中9/11/151换成整编码比例。

来源：[QuantRDOQ.cpp](https://github.com/zhy2249/HHI_TS_Pred/blob/c7ac9afb53053f97cea80a884ef19609c63b78b7/source/Lib/CommonLib/QuantRDOQ.cpp)，第 1291–1325、1365–1446、1655–1660 行；[ContextModelling.cpp](https://github.com/zhy2249/HHI_TS_Pred/blob/c7ac9afb53053f97cea80a884ef19609c63b78b7/source/Lib/CommonLib/ContextModelling.cpp)，第 162–168、209–231 行；[CABACWriter.cpp](https://github.com/zhy2249/HHI_TS_Pred/blob/c7ac9afb53053f97cea80a884ef19609c63b78b7/source/Lib/EncoderLib/CABACWriter.cpp)，第 4115–4202 行；[CABACReader.cpp](https://github.com/zhy2249/HHI_TS_Pred/blob/c7ac9afb53053f97cea80a884ef19609c63b78b7/source/Lib/DecoderLib/CABACReader.cpp)，第 4657–4696 行。

## 5. 当前可运行10组的复杂度复核

| 方法 | 相对已有方法增加什么 | 计算负担判断 |
|---|---|---|
| R9-2 | P1+identity-trim+Smax | 单邻域CF，当前重复cost较多 |
| R9-1 | R9-2的S0对照 | dense同R9-2，不追加另一模型 |
| R8-8 | R8-11的S0对照 | P0≤11CF；与强方法隔离稀疏规则 |
| R8-4 | Smax下guard拒绝回Current | P0≤11CF；对照R8-11的拒绝回identity |
| R8-7 | dense所有未接受出口回identity | P0≤11CF；比R8-8多覆盖raw=Current出口 |
| R9-7 | P1、Smax、protect-one | 同R9级别cost，另有配套up候选语义 |
| R8-18 | P1下minimax | ≤11CF，表上计算多于raw，不重评历史策略 |
| R8-3 | raw的Smin | 稀疏规则便宜，仍有CF基础开销 |
| R8-6 | guard的Smin | 同上，并有guard；与旧负收益R8-3成对检验（R8-6旧CE为负BD收益） |
| R15-4 | 单根greedy K4 | ≤18个增益候选访问，无CF，Writer缓存 |

这10个均已实现，核对未出现在前30个修复测试或RE1现有20个CE队列中。宏、selector和逐项上界见[complexity_selected.csv](complexity_selected.csv)。R14剩余6/14/15和R15-10仍可作为后备；R14-14是较便宜的G2 PAIR零初态对照，但没有必要仅因算力允许便穷举全部参数排列。

## 6. 不改变现有算法的优化优先级

### 第一优先：R8最终q路径的跳过与CG内复用

当前Writer通用lambda在第4201行先算action再处理`disabled`。pass2/3即使最终q=0也可能调用；pure-bypass在pass3也可能先计算R8 action再丢弃。`TsRateReplay::level`对regular零值也会执行predict，pass2/3重复出现。

因此可以研究：最终q=0或该次映射disabled时先返回幅值；同一次CG调用对非零regular位置缓存最终remap，供各pass复用。快照、真实语法bin序和final-q概率推进保持原样，缓存不跨CG、TU或量化trial。此处机会比把11次CF压到10次更有结构意义。

**只用于最终q已定的Writer/private replay等路径。不能因为RDOQ临时q=0就跳过预测器，否则可能改变allowUp、候选列表与最终q。** R14非零bypass仍需反馈，不能套用静态方法的跳过规则。

来源：[CABACWriter.cpp](https://github.com/zhy2249/HHI_TS_Pred/blob/c7ac9afb53053f97cea80a884ef19609c63b78b7/source/Lib/EncoderLib/CABACWriter.cpp)，第 4201–4202、4280–4316 行；[TsRateReplay.h](https://github.com/zhy2249/HHI_TS_Pred/blob/c7ac9afb53053f97cea80a884ef19609c63b78b7/source/Lib/CommonLib/TsRateReplay.h)，第 23–61 行。

### 第二优先：R9动作与诊断分离、候选共享CF

为R9-1/2/7保留原诊断参考，增加动作专用路径，明确不构建无关parent/score。预计算映射允许的hit、same、raised cost，令每候选扫描读取缓存表，避免逐目标重复查询同一C(a)。必须保留非单调CF、int64精度、canonical action、Current-first tie、k=1保护映射和原allowUp。完成等价验证前，不能从当前151源级上界中提前减去这部分工作。

### 其余机会

- R8可按不同幅值共享cost，但保留每个原物理位置的loss供trim/删一使用。P0没有高于最大支持的候选，可省最大值的不可达`C(a+1)`；P1包含最大值+1时不能这样省。
- R14可在最终q已知为0的Writer/Reader路径跳过prepare，非零bypass反馈必须保留。
- R4-4动作路径可去除只供诊断的旧父评分，再共享CI给方向重排；边界fallback仍保持原父动作。当前105CI不能提前按优化后计算。
- R6-4已经避免主要重复成本，剩下至多30个缓存项；没有必要先引入复杂的新数据结构替换这个小循环。

以上均为未实施的工程机会。应以动作、最终q、完整字节、CABAC状态和必要统计等价验证；不以删候选、改fallback、缩短历史或换评分模型换取所谓等价加速。

## 7. 单列的新简单控制

以下需要新实现，不能加入“现在可运行”的10组catalog，也没有已知修复版收益。

**Raw+22111。** 固定R13-2的物理五点、P0、稀疏Current和tie，只把KeepHit损失换成直接CI的加权总和。它与单独抽取R12内部weighted raw在规则和工具范围统一后是一个方法，合并一个编号。共享不同幅值CI可保持≤9查询，评分可用加权前缀。

**R6-4对称identity-trim+22111。** 以最新整数强方法为基础，对每个候选p计算

\[
J_w(p)=\sum_j w_j C(M(a_j,p))+\max\{0,\max_j w_j[C(a_j)-C(M(a_j,p))]\},\quad w=(2,2,1,1,1).
\]

所有候选按此目标直接排序，保留Current-first tie和稀疏Current。仍可复用≤9次CI，增加的是有界加权累计和每候选单位置max。重复幅值的总权重用于sum，但max不能把不同物理位置的权重相加。

此规则与“先选weighted raw赢家，再做full/soft guard”的R12 C不同。后者可能拒绝最优raw而回Current，不会在所有候选中重新选择对称trim赢家。若将来也测试full/soft接受门，应另列，并保持每一种比较只改变一个明确规则。

完整源级明细：[source_complexity.csv](source_complexity.csv)；10组执行映射与复杂度：[complexity_selected.csv](complexity_selected.csv)；快照与blob核验：[complexity_sources.json](complexity_sources.json)。
