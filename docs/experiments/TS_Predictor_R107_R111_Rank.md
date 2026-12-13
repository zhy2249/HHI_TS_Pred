# R107 至 R111 · 预测跨 GOP 的收益，并从 TS 秩推回真实幅度界

## 当前结论

**统计范围修订**　D 类、含 D 的旧计时合计和既有开发窗均为诊断记录，不纳入最终均值。当前 RA 正式 A/B/C，短测主 C 辅 B，不测 A。LB 正式 B/C/E，优先 C/E。[新范围的逐点数据](results/r109_contrast/c6/points.csv) · [覆盖和缺点](results/r109_contrast/panel_c6/coverage.csv)。

研究分支 `codex/ts-r85-ra-support`，普通双端候选 R109 的源码在 `d78c128`。保留重训练 Current `0b22a34` 作参照，R82 快版 `ebe9fa1` 为冻结起点。选择保持 LB 并提高 RA 的路径。R109 继承 [R100 的非零后校正](TS_Predictor_R99_R102_Prefix.md)。新增逻辑仅在有重排、掩码 7、版本号 109 的正常熵编码和解码中触发，调整 TS 第一遍的 greater-than-one 位。没有额外量化或模式搜索。LB 仍发送版本 82。

历史两条完整 RA 33 帧四点曲线都属 D 类，按新范围可计入的 RA 完整曲线为零。C 类的 4 条序列已有 6 个 33 帧点。LB 参考覆盖 B 类的单点和 4 条 C/E 曲线，仍不足以替代全部 12 条序列。未进行全帧验证。当前只能将 R109 列为短窗候选。

## R107 的 33 帧到 65 帧预测

对 IP64 的 RA 配置，33 帧的图像角色分成首张帧内图 I、第 32 张显示位置的帧间图 B 和内部 31 张图 U。直接重复一个 GOP 预测为 I+2B+2U，第 64 张图为 CRA 时用 2I+B+2U。对参考位数、加权前各段的 Q15 费用和 SPS 位数做同样分解，不在预测时读取目标 65 帧的代价。后续验证按原生顺序检查相同前 33 图的 MD5、十六进制 PSNR 和位数。

若同一类的基准和目标事件数分别为 m 和 n，单位费用差为 q 和 p，则变化 np−mq 等于 (n−m)(p+q)/2 与 (n+m)(p−q)/2 之和。零事件要求费用也为零。将此分解用于固定决定的 ΔJ/λ，并独立记录归一化、对齐、转义、头部和参考码率变化。[Lean 证明](../../lean/TSPred/PhaseForecast.lean) 和 [检查器](../../lean/CheckPhaseForecast.lean) 逐项核对有理数恒等式。每次包含 12 项预测、160 个费用分解与 8 个实发比较。

| R100 相对同窗 Current 的单点变化 | 简单重复预测 | 按角色预测 | 实际 65 帧 | 实际减角色预测 |
| --- | ---: | ---: | ---: | ---: |
| BasketballPass 起点 96 QP32，回顾验证 | −0.16745% | −0.14329% | −0.11530% | +0.02800 个百分点 |
| BlowingBubbles 起点 256 QP37，前瞻验证 | −0.12059% | −0.07534% | −0.09455% | −0.01922 个百分点 |

BasketballPass 的 65 帧已先观察，回顾验证中第二组的分数价比预测多了 33.58 位，skip 的单位费用差变化贡献 +37.25 位，符号部分抵消了其中一部分。对齐另增加 66 位。[回顾分解](results/r107_phase/pass32_observed/error.csv) · [各语法族](results/r107_phase/pass32_observed/families.csv)

BlowingBubbles 的预测在目标编码前以 `f160724` 固定。第二组分数价比按角色预测少 0.024 位，真实文件却额外少了约 44 位，其中 38 位来自尾部。事件数变化和单次价格的影响几乎完全抵消。该例不能证明其它内容的分数代价同样准确。[冻结预测](results/r107_phase/bubbles37/forecast.csv) · [实际误差](results/r107_phase/bubbles37_observed/error.csv) · [核验回执](results/r107_phase/bubbles37_observed/identity.json)。两种长度独立运行，两例的前 33 图均逐项相同。未以这两个窗口拟合全帧 BD-Rate。

## R108 与 R109 的整数状态

输入为已进入 TS 第一遍的非 BDPCM 非零位置。原生编码取 P=max(|左|,|上|)，真实非零幅度为 x。x=P 时秩 r=1，x<P 时 r=x+1，其余 r=x。零保持为零。r=1 且 P>0 时逆映射取 P，否则正秩在 r≤P 时减一。首遍大于一位判断 r>1，随后在 r>1 时读取 r 的奇偶位。两端都尚不能把同组的临时秩当作真实幅度。

组首建立 16 个零状态。状态 0 表示幅度至多 1，1 表示尚未确定，2 表示幅度至少 2。对组外先前已完成的邻居，通过真实幅度直接分类，边界用零。组内取已写入状态，零系数保持初值。预测状态 s 是左上两状态的最大值。编码端和解码端的非零性一致。读完当前位后按下表更新。

| 当前位置 | 新状态 |
| --- | ---: |
| 零 | 0 |
| 非零且 r=1 | s |
| r>1 且奇数，或 r>1 且 s=0 | 2 |
| 其余 | 1 |

第一遍未进常规循环或转入纯旁路的位置无需更新。后续系数不会从本组更早的纯旁路位置读取本状态。P=2 时，真实幅度 1 和 4 映射到秩 2 和 4，两者当时的显著位、大于一位和奇偶位相同，故末行不能一概判为高幅度。

[RankBounds](../../lean/TSPred/RankBounds.lean) 证明双向映射、范围、状态合并和更新。每个非零位置上，r=1 等价于 x=max(1,P)。若不同 P 所对应的条件幅度分布相同且随幅度递减，P≥2 时 r>1 的命中质量较大。实际块选择、原生上下文和局部纹理可能违反这些条件。初始 13 窗的 224,009 个位置中，47,385 个发送大于一位，10,238 个实际 P≥2，其中 9,388 个能由首遍判定。未发生错误的确定判定。[逐点](results/r108_bounds/first/points.csv) · [分状态](results/r108_bounds/first/states.csv)

R108 只调整 s=2，R109 额外在 s=0 且至少一个非零邻居时调整另一侧，P=0 有单独原生上下文故保持原行。原生行 j 的中点分子为 p=2j+1。沿用 [R85 不一致质量](TS_Predictor_R85_Bracket_Odds.md) 的局部目标，分别计算 A=512+Σ(1024−p)·b 与 B=512+Σp·(1−b)，投影行为 ⌊512Ap/(Ap+B(1024−p))⌋。高组只允许上调，低组只允许下调。在既定两个 33 帧 QP32 窗，BQSquare 起点 96 和 RaceHorses 起点 160，得到高组 (156624,88198)、低组 (100347,129245)。两个开发窗对低组方向并不一致。[训练与留一](results/r109_contrast/first/identity.json)

[RankContrast](../../lean/TSPred/RankContrast.lean) 给出两触发集合的排他性、低组语义和分数费用可加性。14 窗中高组 9,454 个、低组 15,534 个事件分别节省 760 和 304 实发位，联合节省 1,088 位。虽然分数费用精确相加，共用的区间和对齐使实发另有 24 位差异。BQMall QP37 增加 2.157 分数位而实发持平。单独低组有两个退化窗口。[消融明细](results/r109_contrast/first/points.csv)

双端实现位于 [TsRankBounds.h](../../source/Lib/CommonLib/TsRankBounds.h)、[TsTemporal.h](../../source/Lib/CommonLib/TsTemporal.h)、[CABACWriter.cpp](../../source/Lib/EncoderLib/CABACWriter.cpp) 和 [CABACReader.cpp](../../source/Lib/DecoderLib/CABACReader.cpp)。运行时查两张 512 项 uint16 表。版本号复用原 8 位字段，低延迟与明确选择的 R82 均保持旧语义。版本 109 不启用 R102 中点。每组状态是临时局部变量。执行界内无后续重建和未知余数输入。

## 真实写端与码流核验

生产状态在 UBSan 下与独立记录核对 225,143 个第一遍位置、47,607 个大于一位和 1,024 个概率表项，测试时刻意令编码器完整数组与解码器临时数组的内部非零值不同。[差分检查器](../../scripts/ts_r109_exact.cpp) · [程序、编译及核验](results/r109_contrast/build.json)

BlowingBubbles 起点 256、33 帧 QP37 的插桩写端生成 17,351 字节，与独立直接回放逐字节一致。264 个 CTU 的原搜索失真、速率和 J 与 R102 正常记录相同，R109 的首非零后分支使用 R100。相对 R100，高组 56 次和低组 199 次触发，26 个受影响的 CTU 中 24 个改善，2 个退化。归一化 ΔJ/λ 为 −15.387 位，文件少 8 位。相对 Current 的文件少 120 位。度量针对固定决策的最终算术写入，未把试探搜索费用替换为新分割。[CTU 归并](results/r109_contrast/writer_j/pictures.csv) · [匹配回执](results/r109_contrast/writer_j/identity.json)

17 个 RA 窗口的 625 个图像位置，逐版本验收重写后的实际码流、SPS、转义、对齐、各图 MD5 和 Current 质量。R109 相对 R100 有 14 窗更小、3 窗相同，SPS 增量为零。相对 Current 的注册点均少用位数。不同长度分开计费。表中列的是按相同最终决定实发且普通接收端通过的曲线。正常重编码另列。R109 的分数费用加头部预测与短窗实发的单点平均绝对差为 0.00885 个百分点。

| RA 33 帧，QP 22、27、32、37 | R82 加权 | R100 加权 | R109 Y | R109 U | R109 V | R109 加权 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| BQSquare 起点 96 | −0.02614% | −0.20428% | −0.22389% | −0.22469% | −0.22308% | −0.22389% |
| BlowingBubbles 起点 256 | −0.03256% | −0.18620% | −0.21259% | −0.21224% | −0.21437% | −0.21277% |

每个分量对共同质量区间独立计算 PCHIP 积分，随后算 (6Y+U+V)/8。以上两条均为 D 类。C 类单点中 PartyScene QP32 为 −0.15400%，BasketballDrill QP37 为 −0.13494%，BQMall QP37/32 为 −0.10322% / −0.08770%，RaceHorsesC QP37 仅 −0.00510%。D 类另外两序列的 33 帧 QP32 分别为 RaceHorses −0.13014% 和 BasketballPass −0.13014%。65 帧的 BasketballPass QP32、BlowingBubbles QP37 分别为 −0.11530%、−0.09455%。这些单点不作 BD-Rate。最弱点的原因另见 R112。完整验证还缺多条跨 QP 曲线。[曲线](results/r109_contrast/checked17/curves.csv) · [位数](results/r109_contrast/checked17/points.csv) · [质量和码率](results/r109_contrast/checked17/knots.csv) · [各族费用](results/r109_contrast/checked17/families.csv)

29 条旧 LB 32 帧码流的 928 帧重建在 R109 接收端一致，所有重排工具均关闭。新 Cactus 短窗在 R109 构建中生成的 R82 与 R102 构建相同。LB 全组参考幅度仍未确定。[旧窗签收](results/r109_contrast/lb_reception/read.csv)

同一无插桩解码器对相同重建的 Current 与 R109 先预热、再每个窗口八次配对。13 个 33 帧点合计 CPU 100.482%，65 帧单点 100.310%。BQSquare QP32 102.943% 最慢。旧启动期只留下三个区组，已排除后整组重做。[新配对](results/r109_contrast/timed14_4804/points.csv) · [资源样本及中断](results/r109_contrast/restart_4804.json)

同一 R109 可执行文件在 BQSquare 33 帧 QP37 上做两次编码开关交叉，先候选再关闭，之后反序。正常编码耗时比分别为 99.761% 和 100.308%，合计 CPU 100.033%、墙钟 99.991%。每次候选 14,679 字节，工具关闭 14,711 字节，分别与固定轨迹和正式 Current 相同。无并行编译采样，部分样本与其它解码和串行快照重合。这是一个点的复杂度核验。[正序](results/r109_contrast/enc_4804_ab/points.csv) · [反序](results/r109_contrast/enc_4804_ba/points.csv) · [资源与合计](results/r109_contrast/enc_4804_ba/combined.json)

## R110 与 R111

[R110](../../lean/TSPred/PassTwoRank.lean) 证明第二遍已处理位置的部分秩是 r<10 时取 r，否则取 10+r%2。从当前秩和已截到 9 的左上幅度做逆映射，再截到 9，得到的值与真实幅度截到 9 一致。P=10 时，真实幅度 9 和 12 的部分秩均为 10，无法把保证提高到 10。只在非 BDPCM 常规遍实际访问的位置应用。独立 C++ 和 Lean 对上 215,494 个位置及 13,115 个阈值事件。按幅度拟合的单调修正在 14 窗固定头少用 120 位，BlowingBubbles QP22 多用 8 位。其 P=1 的 1,543 次事件实际命中 146 次，校正从预计 164.1 次压到 105.5 次。移除低秩的条件分布依赖 P，不能保证校正单调性跨内容成立。[费用](results/r110_pass/first/points.csv) · [分组](results/r110_pass/first/states.csv)

[R111](../../lean/TSPred/FirstPassInterval.lean) 传播截到 3 的上下界。首遍仍能投影回 R109 的每个状态。高组中确定至少为 3、尚在 2 与更大值之间、确定为 2 三类的分数费用变化分别为 −82.72、+20.35、+6.08 位。细分结果不支持在所有类上同时扩大修正。未合入普通双端。[分类费用](results/r111_interval/first/states.csv) · [核对](results/r111_interval/kernel.json)

## 给脚本窗口的交接单

1. 轮次目录 `ts_r109`，分支 `codex/ts-r85-ra-support`，双端源码 `d78c128`。从 R82 快版 `ebe9fa1` 生成的纯源码补丁在本工作树 `runs/ts_r109/R109-source.patch`，应用后 source 树与该提交相同。
2. R109 只将 TypeDef.h 中 `JVET_BJUT_TS_R109` 改为 1，保留默认 R82 和继承关系。清除旧 TS 模式变量。RA 双端应见 R109 enabled=1、R100 enabled=1、R102 enabled=0。LB 仅 R82 mask=7。
3. 正式 Current 为 `0b22a34`，R82 和 R100 保留为控制。同构建工具关闭计时用 `TS_R82_MODE=0`，必须复现 Current 字节。
4. 当前短窗按 c6 的 4 条 C 序列，优先补齐同起点 QP 22、27、32、37，辅测 B 类。正式范围 RA A/B/C、LB B/C/E。自主测试 RA 跳过 A，LB 优先 C/E。D 类既有诊断点全部排除在平均和验收之外。
5. 程序与构建命令见 build.json。普通双端、插桩和固定算术回放分目录。求分量和逐图 J 时用 `ts_r109_j.py`，插桩时间排除。
6. 逐点回传程序和码流哈希、质量、文件长度、各分量 BD、CPU 和峰值内存。完整原始文件保留在 runs 分目录中。R110 和 R111 仅作诊断。
7. 各分量分别积分后再加权。缺点不补拟合，标记单点和重编码覆盖。仅短窗，不启动或恢复全帧。
