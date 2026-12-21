# SIR-B　共享状态、区间选择与稳定收益条件

[此前的 SIR-A 分析](../atg_sir_shared/README.md) · [TQ6 数学基础](../atg_tq6/README.md)

**当前停留在理论阶段。** 编码效率和显著降低编解码时间都可以成为独立推进理由。当前尚未证明任何一项对目标视频和实现有稳定净收益。没有修改编解码源码、重放轨迹、重新统计、拟合、仿真、构建编码器或开展视频测试。没有新结果台账条目。

## 研究判断

- 将相邻两道幅值门限组织为三个结果，可以同时恢复停止位置、常规预算、第一遍幅值与后续 DQ 奇偶。显式路径最多从八次二元判断组织为四次逻辑提交。此计数不代表时间加速比。精确保留原联合概率时没有固有节码收益。
- 需要在每个结果恢复参考区间宽度、且只允许整数移位时，若真实概率与参考区间质量之比的最大值不超过最小值的两倍，任何这样的重新分配都不能降低期望移位数。这个限制不适用于全部熵编码架构。
- 在本轮选取的对称混合与下取整方案中，每个系数单独复位时，四对以内无法产生一个正移位收益。建议排除此构造。继续研究跨事件保留概率余量和有界状态更新。
- 改变规范要先说明等价旧实现不能取得相同价值的原因。三结果表示、缓存和多符号算术编码本身都不足以确立新颖性。参考文献在[标准化判断](18_scope.md)。

## 章节索引

1. [方向和对照](01_priority.md) · [工程路径](02_source.md) · [最小可区分状态](03_minimal.md)
2. [三结果语义](04_representation.md) · [等价区间](05_equal.md) · [吞吐必要开销](06_throughput.md)
3. [条件偏差](07_sourcegain.md) · [整数限制](08_barrier.md) · [共同边界](09_design.md)
4. [因果概率构造](10_evidence.md) · [有限精度](11_precision.md) · [稳定性条件](12_stability.md)
5. [分离校准和增量](13_attribution.md) · [状态交错](14_parallel.md) · [加法更新](15_additive.md)
6. [接入 DQ 和决策](16_decision.md) · [反例和区间判据](17_decide.md) · [标准化判断](18_scope.md) · [结论](19_conclusion.md)

## 静态源码依据

使用 SIR-A 所沿用的 TQ6 配套工程三项实验宏全关的 Current 回退源码。CABAC_RETRAINED_INIT 为 1。TQ6 交付源码包的 SHA-256 是 c04853521d6228b75d20220235c3da62725984c0ff9e9366a52c2001dfab6f9a。该摘要对应当时的交付包，回退时需将默认的 TQ6 设为 0。本轮没有生成替代源码。

| 所核对的机制 | 文件及函数 |
|---|---|
| GT 数、预算 | CommonLib/CommonDef.h 的 GTN、GTN_LEVEL、MAX_REG_BINS |
| 模板和条件地址 | CommonLib/ContextModelling.h 的 sigCtxIdAbs、ctxOffsetAbs、greaterXCtxIdAbs |
| 虚拟与实际更新 | CommonLib/Contexts.h 的 update、state_est、getLPS，DecoderLib/BinDecoder.cpp 和 EncoderLib/BinEncoder.cpp |
| 语法与旁路顺序 | DecoderLib/CABACReader.cpp、EncoderLib/CABACWriter.cpp 的 residual_coding_subblock |
| DQ 计算 | CommonLib/Rom.cpp 的 g_stateTransTab、CommonLib/DepQuant.cpp 的 dequantBlock 和 m_gtxFracBits 表生成 |

## 给脚本窗口的交接说明

1. 轮次与源码　SIR-B，沿用文档分支 codex/atg-tq6。仅有理论稿，无新算法工程。
2. 方法与顺序　等价展开是理论对照，跨事件余量与加法状态是待推导方向，均未冻结为新程序。
3. 对照与通道　参考为重训练 Current。未建立实验通道。
4. 测试矩阵　当前为空。未达到启动条件，不安排拟合、轨迹回放、编码、解码或计时。
5. 程序与产物　仅理论报告和源码静态定位，无需编译或准备运行程序。
6. 写表与回传　无新增实测结果，不写码率、BD-rate、计时或正式结果工作簿。
7. 当前验收　理论材料归档。无待执行脚本、预检、服务器或批量任务。
