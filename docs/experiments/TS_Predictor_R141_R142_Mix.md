# R141、R142　变化证据与条件风险

> 本文记录旧版 a692cee。当前程序采用 [b1da4df 的编译期固定版本](TS_Predictor_R142_Compiled.md)。下文的环境变量切换、LB 回退到 R82、跨版本接收和对应结果仅适用于旧版。

2026-12-14，分支 codex/ts-r85-ra-support。重训练 Current 0b22a34，冻结 LB R82 ebe9fa1，直接比较 R136 5eb497b。此前的 [R139 受迫变化](TS_Predictor_R137_R140_Transition.md) 在 C 类 33 帧 13 个点累计降低 242.70 个分数位，但 PartyScene QP32 费用增加 10.05 位。这一窗口中 k=1 的命中超出了两个候选的预测均值，需要检验固定模型的风险。

## R141　离散区间上的最坏额外代价

在一个实际 R136 价格行 a 和 R139 行 b 之间，以两行中点张成的区间作为真实 skip 概率的假设范围。给定分母 1024 的概率分子 x，候选行 j 的费用为

    F(j,x) = (1024−x) Price[j][0] + x Price[j][1]
    G(j,x) = F(j,x) − min(F(a,x),F(b,x))

Price 使用原生 Q15 表。G 是两项仿射函数的最大值。对区间内任意有理凸组合，G 受两端最大值所界，且端点可达到。枚举 512 个合法输出行以最小化该最大值。最优相同时优先原行，然后取编号最小者。适用范围是当前一位的条件期望、两候选比较和指定区间。

[Lean 上界与穷举最优性](../../lean/TSPred/BorderRegret.lean) · [重算器](../../lean/CheckBorderRegret.lean) · [1024 组最优行](results/r141_regret/first/table.csv)。两行相同也并非通用的恒等映射。实际 Q15 表在 48 个退化区间使邻行期望更小，原先假设全部相同的回归测试失败。以行 236 为例，行 237 的加权价格分子更低 379。已改用全表的期望代价进行独立检验。真实模型产生的 1024 组均在两端之间。

[逐窗](results/r141_regret/first/points.csv) · [分组](results/r141_regret/first/groups.csv)。13 个 C 类 33 帧点的局部风险和从始终使用 R136 的 274.85 位或始终使用 R139 的 275.56 位降到 69.82 位。代价实测相对 R136 下降 191.29 个分数位，直接取两行的上舍入中点下降 190.69 位。PartyScene QP32 实际改为少 3.02 位，BasketballDrill 22、27 的降幅也缩小。不能把假设范围当作经验置信区间。45 个分组中有 30 个实际命中总数超出预测期望区间。BasketballDrill 27 的 k=2、m=1 分组实际 283 次，两端为 322.1 和 374.0。PartyScene 32 的 k=1、m=1 实际 159 次，两端为 115.1 和 149.0。单次实现也会波动，这些观测用于检查区间假设是否稳妥。

## R142　用已到达的标志更新权重

考察两个端点的因果混合。强校正固定为 R139，另一端分别使用 R136 原行或 R141 行。每张图计分从零开始。比较所有受迫变化共用一个分数与分别为 k=1、2 计分。当前分数只包含过去事件的原生费用差。候选行通过 [整数权重](../../source/Lib/CommonLib/TsTemporalEvidence.h) 和 [combine](../../source/Lib/CommonLib/TsTemporalOnline.h) 合并，使用原有 1/128 位的索引、Q24 权重和中点舍入。达到正负 25 位时权重取端点。当前标志解出后才把弱校正费用减强校正费用加到有符号 64 位饱和计数器。两行相等时更新增量恰为零。

[Lean 反馈与误差分解](../../lean/TSPred/BorderMix.lean) · [逐次核对](../../lean/CheckBorderMix.lean) · [逐窗](results/r142_mix/first/points.csv) · [逐状态段](results/r142_mix/first/segments.csv)。事后整段选择费用最低者记为段最小值。分开记录不能增大事后最小值。在真实预测中，新增的学习代价若超过事后减少量，分开就会更差。整数费用没有沿用理想混合的一位上界。下表给出 C 类 33 帧初始 13 点相对 R136 的费用变化。

| 弱校正行 | 计分方式 | 段数 | 事后最小值 | 实际超出 | 实际差值 |
| --- | --- | ---: | ---: | ---: | ---: |
| R136 | 共享 | 357 | −347.84 | 137.86 | −209.98 |
| R136 | 分开 | 625 | −409.11 | 203.37 | −205.74 |
| R141 | 共享 | 357 | −320.37 | 82.59 | −237.79 |
| R141 | 分开 | 625 | −352.74 | 115.67 | −237.07 |

选择 R136 与 R139 共用一份分数的 base_pool 作首选。四个组合中的这两个端点在所有 15 个初始点均降低价格，按 k 分开需要双份状态且合计收益较低。用 R141 代替 R136 的组合在 PartyScene QP32 出现退化。没有对新增 QP 回调参数。

## 算术重写与校正记录

[实际重写](results/r142_mix/wire16/points.csv) · [分数结果](results/r142_mix/wire16/prices.csv)。增加 PartyScene 96 QP27 作迁移点。16 个窗口各重写 7 个控制臂，原始臂逐字节还原 R136。C++ 每次前后状态、切换条件、Q15 价格、原有和备选行分别核对。第一次分开计分的 Python 核验在第 32 个位置失败。k=0 旁路时 C++ 查看第一个状态而不更新，Python 另开了一个空状态。两者实际输出同为 100。将核验器的索引改为与 C++ 相同，增加 k=1 之后紧跟 k=0 的回归用例。算法和已有原始输出未改变，旧签收通过复核。Lean 只在有更新机会的 12516 个事件上推进状态，旁路由独立状态回放核验。

| 方案 | 14 个 C 类 33 帧的分数位 | 实发位 | 实发增加点数 | 新增 PartyScene 27 分数 / 实发 |
| --- | ---: | ---: | ---: | ---: |
| R139 固定 | −227.63 | −272 | 2 | +15.07 / +40 |
| R141 | −197.13 | −200 | 2 | −5.84 / −16 |
| R136 混合共享 | −212.73 | −256 | 1 | −2.74 / −8 |
| R136 混合分开 | −207.71 | −200 | 3 | −1.97 / −8 |
| R141 混合共享 | −236.59 | −248 | 2 | +1.20 / +24 |
| R141 混合分开 | −235.18 | −200 | 3 | +1.89 / +16 |

首选在 C 类 14 点中的 BasketballDrill QP37 多发 16 位，BQMall、PartyScene 的 QP37 持平。重归一化、收尾和转义合计分别为 −218、−22、−16 位。单列 B 类 Cactus QP37 少 16 位，C 类 BQMall 65 帧 QP37 少 8 位。此次固定 R136 头，没有给对照分配独立语法。

## 大整数压缩与正式实现

[阈值与整数范围](../../lean/TSPred/BorderCompression.lean) · [检查器](../../lean/CheckBorderCompression.lean) · [紧约束所在行](results/r142_mix/wire16/compressed.txt)。在输入行 j 得到输出 q 的赔率下界为 q(1023−2j)/[(512−q)(2j+1)]。取所有输入行下界的最大者。它低于或等于原始大整数比且满足所有行的下界，故原来每行的输出都保留。R139 的一次和两次变化分别可用 103545/156281、30739/99091 表达，达到下界的行分别为 246、251。1024 个投影全部一致。这个压缩只要求输出相同，并不要求有理数本身相等。

源码 a692cee 在 [TsForcedBreak.h](../../source/Lib/CommonLib/TsForcedBreak.h) 预计算两个 512 项 uint16 表及 75 个计数，合计 2123 字节。与 R136 共享边界读取，每张图增加一个 int64 分数。首 CTU 清零，跨图无状态。沿用单切片、单 tile、4:2:0、无 WPP 的现有前提。[TsTemporal.h](../../source/Lib/CommonLib/TsTemporal.h) 只在最终熵写入和对应读取路径生效，没有第二次量化。RA 使用已有 8 位版本字段 142，LB 保持 82，逐块零新增信令。默认仍是 R82。

## 双端短窗签收

[构建、补丁和命令](results/r142_mix/build.json) · [逐点](results/r142_mix/fixed_c15/points.csv) · [同质量码率与分量](results/r142_mix/fixed_c15/knots.csv) · [曲线](results/r142_mix/fixed_c15/curves.csv)。通过独立解码的 C 类 33 帧 15 点加 B 类 33 帧 1 点、C 类 65 帧 1 点共 593 帧次。固定 Current 搜索时，R136 旧版和 R142 新版重建逐帧相同，R136 旧码流逐字节复现。逐事件核对边码、替代行、混合行、更新前后分数、Q15 和物理输出。价格检查在读端完成，普通搜索另列。重叠的 65 帧前缀只计核验次数。

| RA C 33 帧 | Y % | U % | V % | 6:1:1 % | R136 % | R82 LB 32 帧 % |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| BQMall 256 | −0.13928 | −0.13926 | −0.13931 | −0.13928 | −0.13747 | −0.11483 |
| BasketballDrill 192 | −0.22235 | −0.22216 | −0.22082 | −0.22213 | −0.21964 | −0.18343 |
| RaceHorsesC 128 | −0.10725 | −0.10972 | −0.11047 | −0.10796 | −0.10609 | −0.10000 |
| 三条等权 | −0.15629 | −0.15704 | −0.15687 | −0.15646 | −0.15440 | −0.13275 |

首两条序列提供了训练点。RaceHorsesC 未提供训练行，QP22 在方法选择后加入，该点比 R136 下降 28.59 个分数位、少发 8 位。PartyScene 96 的 QP27、32、37 对 Current 分别为 −0.17944%、−0.17611%、−0.12579%，QP22 未齐。B 类 [Cactus 96 QP37](results/r142_mix/cactus37/points.csv) −0.17824%，C 类 [BQMall 256 QP37 的 65 帧](results/r142_mix/mall65/points.csv) −0.10795%，均单列，不作曲线。

[对 R136 的增量](results/r142_mix/fixed_c15/paired.csv) 在 393299 个 C 类 33 帧位置中触发 14870 次，改变 14815 行，7703 次降低、7112 次升高。15 点局部费用均下降，合计 −7907408/32768 位。实发 12 点节省、2 点持平、1 点增加，合计 −264 位，重归一化 −226、收尾 −22、转义 −16、SPS 0。BasketballDrill 37 的 −5、+21 令实发增加 16 位。RaceHorsesC 37 的 −5、−19、−16 令实发减少 40 位。

### 从局部费用到曲线

用 R136 实发码率作起点，固定 Current 的质量坐标，按四个加项重算四个 QP。各项分别是 m=1 和 m=2 的原生价格差、重归一化与这两项合计的差、收尾加转义和版本开销。评估 16 组记账组合，按四项的全部 24 个到达顺序平均分摊每项对 BD-Rate 的边际贡献。中间组合没有独立码流。它们解释同一笔已实测总差的非线性归因，不能作为独立消融。分量分别积分，最后 6:1:1 合成。

[Lean](../../lean/TSPred/CurveAttribution.lean) 证明 Q15 费用闭合、顺序平均的加和恒等式、分量合成可交换和缺失序列阈值。[复算脚本](../../scripts/ts_curve_attribution.py) 核对每个已签收的基准与版本号、144 次有理 PCHIP 积分及二进制浮点输出转成共同整数单位后的分摊。对数及指数仍用主项目数值实现。[三条分量归因](results/r142_mix/attribution_c15/effects.csv) 的等权结果中，m=1 为 −0.001899、m=2 为 −0.000347、整数区间为 +0.000221、封装为 −0.000035 个百分点。合计 −0.002060 个百分点。仅加入价格项为 −0.156644%，完整实发为 −0.156458%。

另从 Current 侧按 R142 全部分数价格加 SPS 预测三条为 −0.155066%。[误差压力](results/r142_mix/stress_fixed_c15/scenarios.csv) 仅使用完整曲线之外的 PartyScene 和 Cactus 计价残差。按 BQMall 一对时长的变化做更宽压力测试，上端 −0.12349%，较匹配 LB 高 0.00926 个百分点。[四条 C 类必要阈值](results/r142_mix/attribution_c15/threshold.csv) 表明若 PartyScene 对 Current 的四点 6:1:1 不高于 −0.0960784%，R142 即可在 C 类等权追平 LB C。该名额仍未填入汇总。此处没有给出整个 A/B/C 的收益保证。

## 最终行的同步与直接回放

[BorderCodec](../../lean/TSPred/BorderCodec.lean) 以已形成的 R136 原行、相同的邻边网格、版本、上下文和当前图分数为输入。证明 75 个边码的取值与受迫变化计数的等价性。未激活时原行与计分状态都不变。对 64 至 510 的合法输入区间，任意已编码子区间内的码点附加任意 7 位低位，均恢复同一个标志，原生上下文与增量计分状态的下一步一致，重归一化后的区间仍在范围内。规格使用原生饱和运算，图片起始清零。该局部定理没有形式化整个参考图管理、切片解析、字节补入或 C++ 编译器。之前的 R136 轨迹和真实读写端由独立核验连接。

[直接核验](../../scripts/ts_r142_codec.py) 从另行签收的 R136 读取输入行、边码、位置和实际标志，[Lean 检查器](../../lean/CheckBorderCodec.lean) 逐事件与 R142 原生读路径中的变化次数、强校正行、混合行、更新前后分数和价格比较。包括旁路在内的 [17 窗 424859 个位置](results/r142_mix/direct17/points.csv) 全部相符。其中 15759 处备选行不同，15704 处输出行改变。此总数只用于实现核对，未混合帧长计算收益。lake build TSPred 通过，paired 只使用 propext、Classical.choice、Quot.sound，countAgreement 无公理依赖。87 项 Python 测试通过。

## 正常编码和低延迟验证

[写端回执](results/r142_mix/writer_c37/identity.json) · [逐图](results/r142_mix/writer_c37/pictures.csv) · [分布](results/r142_mix/writer_c37/distribution.csv)。BQMall 256 QP37 的 33 帧普通搜索与 R136 的 924 个 CTU 逐项相同，搜索 D=4481432018，累计 R=5123573882 个 Q15 单位，J/λ 合计 555577.0384。最终 4645 个显式 skip 位置中，4556 个不介入，88 个 m=1 贡献 −49878，1 个 m=2 贡献 +8230。共 −41648 个 Q15 单位，即 −1.270996 位。CTU 中 23 个改善、26 个退化、875 个相同。新码流和预先的回放逐字节相同。相对 R136 长度持平，相对 Current 少 224 位。计费版的耗时不纳入性能验收。

[LB 独立接收](results/r142_mix/lb_ce7/receiver.csv) 33 个点分别来自 B 类 1、C 类 18、E 类 14。R142 程序在无重排时发送 82，RA 分支未启用。相同决策的 LB 码流与冻结 R82 完全相同，1056 帧重建与 Current 一致。没有逐点重跑普通 LB 搜索。[分组核验](results/r142_mix/cohort_c15_b1/coverage.csv) 同时检查 33 个原始回执和 B 类辅助窗口。LB C/E 七条等权 −0.14340%，B 类 Cactus 只有一个 QP，正式 B/C/E 仍不计算。

## 首批未插桩解码计时

同一个 R142 解码程序，CPU 10，对匹配的 Current 和候选码流各预热一次，每点再测双向各 4 对。[逐次](results/r142_mix/dec_d14a/pairs.csv) · [逐点](results/r142_mix/dec_d14a/points.csv)。C 类 33 帧 [15 点共 120 对](results/r142_mix/timed_c15_d14/summary.json) 累计 CPU 比 100.758%，四序列等权 100.759%。BQMall 4 点、BasketballDrill 4 点、PartyScene 3 点、RaceHorsesC 4 点分别为 100.815%、100.893%、100.631%、100.696%。以总 CPU 计算，超过 101% 的单点为 BQMall QP37、32，BasketballDrill QP32 和 RaceHorsesC QP27，最高 101.652%。另列 [Cactus 33 帧](results/r142_mix/timed_b1_d14/summary.json) 100.423%、[BQMall 65 帧](results/r142_mix/timed_c65_d14/summary.json) 100.450%。这批不覆盖后来补测的 PartyScene 两点。R136 与 R142 使用不同 CPU 核和不完全相同的样本，不据此认定新机制加快了解码。

R136 [普通编码首对](results/r136_symmetric/enc_a26c_ab/points.csv) 先候选后对照，在 BQMall 256 QP37 的 33 帧 CPU 比为 99.176%。有单线程编译重叠。反序完成后统一复算。R142 同样独立配对，均与本版本关闭实验的程序比较，控制码流需与重训练 Current 相同。

## 不重叠的第二个 65 帧窗口

PartyScene 起点 320、QP37 的 [65 帧单点](results/r142_mix/party65/points.csv) 和起点 96 的 33 帧样本无重叠。R136 有事前预测，R142 在新窗口结果出现前确定参数和实现，但没有为 R142 登记提前预测值。R142 相对 Current 少 1056 位，−0.15209%，相对 R136 少 16 位。[直接状态重算](results/r142_mix/direct_party65/identity.json) 核对 13122 个位置，322 处改变行。价格降低 136 次、升高 186 次，费用合计 −217380/32768 位。重归一化 −6、收尾 −10、转义与 SPS 0。用本窗实际事件的 Q15 与头部预测为 −0.14917%，这一数字只说明同轨迹的价格到字节误差。时长和内容偏差分列于 [R136](TS_Predictor_R136_Symmetric.md#partyscene-非重叠区间)。

## C 类全部四条短窗

2026-12-14。补齐 PartyScene 96 QP22 后，取 [16 个质量和码率点](results/r142_mix/fixed_c16/knots.csv) 的 [四条曲线](results/r142_mix/fixed_c16/curves.csv)。重训练 Current 为分母，按每条序列的各分量独立计算，再用 6:1:1 汇总。所有序列等权。此前的两条与三条子集保留时间顺序，不能累计。下表单位为 %。

| C 类序列 | RA R142 Y | U | V | RA R142 | RA R136 | LB R82 | RA R142 − LB R82，百分点 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| BQMall | −0.13928 | −0.13926 | −0.13931 | −0.13928 | −0.13747 | −0.11483 | −0.02446 |
| BasketballDrill | −0.22235 | −0.22216 | −0.22082 | −0.22213 | −0.21964 | −0.18343 | −0.03871 |
| PartyScene | −0.16853 | −0.16888 | −0.16894 | −0.16862 | −0.16771 | −0.16720 | −0.00143 |
| RaceHorsesC | −0.10725 | −0.10972 | −0.11047 | −0.10796 | −0.10609 | −0.10000 | −0.00796 |
| 四条等权 | −0.15935 | −0.16000 | −0.15988 | −0.15950 | −0.15773 | −0.14136 | −0.01814 |

PartyScene 符合原先的 −0.0960784% 条件。未参与 R136 拟合的 PartyScene、RaceHorsesC 相对对应 LB 的差距较小，有内容依赖。不能把四条都改善推断为其它类别的无条件保证。新增 PartyScene QP22 在 R142 上比 Current 少 6088 位，−0.15343%。相对 R136 的归一化费用下降 9.42 位，但重归一化持平、收尾多 16 位。R142 相对 Current 在 16 个点均少发，最弱为 RaceHorsesC QP37 −0.06291%。

[增量分账](results/r142_mix/fixed_c16/paired.csv) 对 R136 共 469912 个显式 skip 位置，触发 17778 次，实际换行 17720 次，9175 次降价、8545 次涨价。16 点价格各自更低，合计 −8215991/32768 位。实发 12 点减少、2 点不变、2 点增加，合计 −248 位，重归一化 −226、收尾 −6、转义 −16 位。两处增加各 16 位，已在上文列出。B 类辅助与两种 65 帧窗口不并入此计数。

[四条边际贡献](results/r142_mix/attribution_c16/effects.csv) 按 m=1、m=2、区间和封装分摊，分别为 −0.001434、−0.000344、+0.000135、−0.000131 个百分点，合计 −0.001774 个百分点。覆盖完整后，R136 实发加 R142 价格项预测 −0.159503%，与实发均值接近，但部分费用在曲线之间抵消。按 Current 加全部费用及 SPS 得 −0.157936%。[外部误差压力](results/r142_mix/stress_fixed_c16/scenarios.csv) 仅有 Cactus 单点作为完整曲线之外的见证。按 33 到 65 帧差异的较宽情形为 −0.19245% 到 −0.12653%，上端劣于 LB C 0.01483 个百分点。

[覆盖表](results/r142_mix/cohort_c16_b1/coverage.csv) 复核 RA A/B/C 为 4/15，LB B/C/E 为 7/12。D 不加入分母。若未测 LB B 的均值恰等于现有 C/E 的 −0.1433984%，则 RA 未齐的 A、B 共 11 条等权需要达到 −0.1375434% 或更低。这个等式没有假定这些内容已经测得。短窗结论限于现有组。两个 65 帧单点分别检验相同起点和不同起点，不作为第二套 BD-Rate。

[全部 19 窗直接状态核对](results/r142_mix/direct19/identity.json) 在 691 帧次、514594 个 skip 位置逐次重算，18989 处替代行不同，18931 处最终换行，R136 输入与 R142 状态均对应。不同长度的总数只表示核验量。

## 源码交付与启用

原始实现提交 a692cee4c4fb0164fe53912f098a7919c8d9410c。直接在研究分支使用时，[TypeDef.h](../../source/Lib/CommonLib/TypeDef.h) 中 JVET_BJUT_TS_R82 维持 1，将 JVET_BJUT_TS_R142 从 0 设为 1 即可，其它实验宏沿用源文件的依赖关系。工作树保留原来的默认值。若选用以下已启用的补丁，不再改宏。

| 基础源码 | 工作区交付文件 | 变化 |
| --- | --- | ---: |
| Current 0b22a34 或源码树相同的 dab4d9a | `runs/ts_r142/delivery/R142-on-from-Current.patch` | source 下 72 个文件 |
| 冻结 R82 ebe9fa1 | `runs/ts_r142/delivery/R142-on-from-R82.patch` | source 下 29 个文件 |

两个补丁按基础版本选一个使用。脚本 [ts_r142_delivery.py](../../scripts/ts_r142_delivery.py) 用独立索引还原同一启用版源树 cfaea9732217b2b802b5e2cf9e555069c4b30845，[校验值](results/r142_mix/enabled_patches.json) 记录基础树、目标树和 SHA256。已对上级 dab4d9a 执行 git apply --check，未修改上级代码。研究基线不随其它方向的文档提交变化。

在已启用的源码目录重新构建。实验构建使用单独的输出目录并关闭 LTO，耗时以同一构建的对照为准。以下命令使用 CMake 默认选项。

```bash
cmake -S . -B build
cmake --build build --target DecoderApp EncoderApp --parallel 1
```

使用干净环境，尤其不要遗留 TS_R82_MODE=7。该显式值会选择原 R82。在当前默认编译依赖下，正常 RA 应出现 `TS R142 encoder compiled=1 enabled=1`，LB 应为 `enabled=0` 并保持 R82 mask=7。测试同程序的关闭对照时使用 TS_R82_MODE=0，已测对照需匹配重训练 Current 的码流。实验的参考程序本身仍以 0b22a34 登记身份为准。

### 默认构建复核

从 R82 的 Git 内容在独立目录导出构建输入，应用 R142 的纯源码改动。逐文件核对 410 个受控源码后，仅把 TypeDef.h 的 JVET_BJUT_TS_R142 定义改为 1。重新生成的目录与已启用补丁具有相同的源树。默认 CMake 采用 Release 和 LTO，缓存中 CMAKE_CXX_FLAGS 为空，编译器命令没有额外实验宏。编译器串行执行链接时优化。使用 [ts_r142_macro.py](../../scripts/ts_r142_macro.py) 的 prepare 与 verify 分别生成新目录和核验结果，verify 之前在新目录执行上面的两行命令。

默认程序对 [52 个码流](results/r142_mix/macro/receiver.csv) 的 1747 帧次进行独立解码，匹配签收重建。包括 RA 的 19 个 R142 码流和 LB 的 33 个 R82 码流。额外正常编码 BQMall 256 QP37 33 帧，码流、逐帧 MD5、位数和十六进制 PSNR 均与普通搜索计费版一致。[程序和表格指纹](results/r142_mix/macro/identity.json)。该构建仅用于核对默认入口，不混入同构建计时结果。

## 独立序列的普通搜索与封装偏差

RaceHorsesC 128 QP37 是 C 类 R142 对 Current 收益最小的一个点，未贡献拟合数据。使用 [两版普通编码的同键 CTU](results/r142_mix/writer_race37/identity.json) 直接复核该点。R136、R142 在 924 个 CTU 的搜索 D、R、缩放和 J 相同，D 合计 12808611862。每个版本实际输出都等于固定决策重写。151 个 CTU 换行，64 处改善、87 处退化，另 773 处相同。[逐图](results/r142_mix/writer_race37/pictures.csv) · [分布](results/r142_mix/writer_race37/distribution.csv)。

298 个 m=1 事件贡献 −156624 个 Q15 单位，2 个 m=2 事件贡献 +25142 个单位。局部费用相对 R136 为 −4.01251 位。实际比 R136 少 40 位、比 Current 少 296 位。额外的重归一化 −5、收尾 −19、转义 −16 位解释了差异。不能把节省的 40 位都归给更准的概率估计。两个正常搜索点均没有改变失真或搜索轨迹。

## LB 正常编码、解码时间补全及负载偏差

[LB 普通写端](results/r142_mix/lb_normal/points.csv) 采用非插桩 R142 进行两次独立的 32 帧搜索。BQMall 256 QP37 从 136784 降至 136720 位，Johnny 560 QP37 从 85784 降至 85680 位，均与 R82 已签收码流逐字节相同。共 64 帧重建同 Current，R142 运行状态均为关闭，R82 mask=7。两个点仍属原有曲线。

追加 [PartyScene 22 与 65 帧 37](results/r142_mix/dec_a26c_last/points.csv) 后，C 类 16 个 33 帧点 [128 对解码](results/r142_mix/timed_c16_a26c/sequences.csv) 总 CPU 比 100.790%，四序列等权 100.794%。BQMall、BasketballDrill、PartyScene、RaceHorsesC 分别为 100.815%、100.893%、100.773%、100.696%。PartyScene QP22 单点 101.123%，连同原来的四点共五个点超过 101%。[65 帧 16 对](results/r142_mix/timed_c65_2_a26c/sequences.csv) 总 CPU 比 100.370%，两序列等权 100.384%。B 类 Cactus 保持单列。

[同核编码](results/r142_mix/enc_a26c_ba/combined.json) 只测 BQMall 256 QP37。CPU 10 先候选后对照 99.965%，先对照后候选 95.846%，累计 CPU 比 97.908%。后一次候选的 105 个采样中有 24 次仅一路编码，30 次两路，36 次三路。对照期间有编译和其它编解码活动。此处不能据此认定加速。为隔离负载变化，追加两轮同时启动的双核交叉对照。

[CrossedTime](../../lean/TSPred/CrossedTime.lean) 对每核固定乘数和每轮固定乘数的模型证明，两轮互换后取 CPU 时间比的几何平均可消去这两类乘数。实际调度、缓存争用或其它交互仍可能引起误差。只验证给定观测是否低于 101% 的精确整数比较，不能赋予统计置信含义。脚本 ts_r142_crossed.py 与记录的原命令对齐，按每轮的单调时间戳和进程身份区分两轮，避免按四段截短的采样路径混淆角色。

## 双核复测与阶段交付

所有背景编解码、编译和检查点任务结束后，再按相同配置和输入执行两轮未插桩的编码与独立解码。使用物理核心 4、5，对应逻辑 CPU 8、10。先测 CPU 8 候选和 CPU 10 对照，再交换。控制码流与重训练 Current 匹配，候选码流与 R142 正常编码和固定决策匹配。

| 同时启动轮次 | 候选 CPU 秒 | 对照 CPU 秒 | CPU 比 | 两路同时采样 | 启动时间差 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 968.089 | 965.706 | 100.247% | 103 | 0.484 ms |
| 2 | 980.311 | 978.129 | 100.223% | 105 | 0.471 ms |

[四次签收](results/r142_mix/cross_a26c/pairs.csv) · [交叉估计](results/r142_mix/cross_a26c/identity.json) · [整数判定](results/r142_mix/cross_a26c/exact.txt)。CPU 比的几何平均 100.234916%，总时间比 100.234841%，墙钟比几何平均 100.228907%。采用此组作为编码时间的主要依据。两轮均无其它编码、解码、检查点或编译采样重叠。程序最初按完整五段路径读取资源名，采样器只存前四段，导致四份编码已成功后负载合并报错。执行 --reconcile 时按原始时间分界、逻辑核心、进程标识和回执哈希重新关联。没有修改测量或补跑编码。该结果只代表一个序列的一个 QP。

[资源记录](results/r142_mix/load_a26c/summary.json) · [按任务采样](results/r142_mix/load_a26c/tasks.csv)。a26c 启动周期共 1389 个采样，最多四个编解码或编译进程，系统 CPU 利用率中位 33.46%，最小可用内存 16804.8 MiB，任务合计驻留峰值 6120.1 MiB。26 个检查点均已签收，图像生成及封存并发峰值均为 1。采样存在约 157 秒间隙。OOM 计数没有增加。早期工具退出与启动标识变化分别记录，没有归因给内存不足。

**短窗支持交付第二条路线的候选 R142。** 已测 C 类 RA 与对应 LB 的增量为 −0.018136 个百分点。R142 保持 LB R82 路径，没有追求 LB 收益增加 50%。正式 A/B/C、B/C/E 尚无全组均值，也没有全帧结果。当前不为两个收尾退化点设置特例。若后续实测偏离，先对齐脚本、码流、重建及帧内刷新位置，再分开检查新内容的命中率、分量价格和封装残差。

### 本地复现入口

在研究仓库根目录运行。以下示例向新目录生成报告。它们复核现存签收材料，不重复启动编码，也不覆盖原始结果。

```bash
cd lean
lake build TSPred
cd ..
python3 -B scripts/ts_r142_summary.py --out runs/ts_r142/recheck-short
python3 -B scripts/ts_r142_package.py --patches runs/ts_r142/delivery --summary runs/ts_r142/recheck-short --dst runs/ts_r142/recheck.zip
```

已交付压缩包位于 `runs/ts_r142/delivery/R142-short-window.zip`，SHA256 为 `6f889248c03a3c1c432a441554bd49787fa71480d4544d4b950215e39ddec936`。包内 23 个校验项全部通过，从签收目录独立重算并重新打包的内容逐字节一致。[分类](results/r142_mix/short_release/groups.csv) · [序列配对](results/r142_mix/short_release/matched.csv) · [逐点](results/r142_mix/short_release/points.csv) · [普通编码](results/r142_mix/short_release/normal.csv) · [计时](results/r142_mix/short_release/time.csv)。项目 Lean 构建和 93 项相关 Python 检查通过。

## 给脚本窗口的交接单

1. 轮次 ts_r142，分支 codex/ts-r85-ra-support，源码 a692cee，接收核对 b001f81，投影证书 6e77119。设计见本文。
2. 对照后运行 R142，旧覆盖清空，只设 JVET_BJUT_TS_R142=1。RA 两端 compiled=1 enabled=1，LB 关闭 RA 工具、R82 mask=7。
3. 以重训练 Current 0b22a34 为正式参考，R82 ebe9fa1 为 LB 冻结对照，R136 5eb497b 为增量对照。已有签收按指纹复用。
4. 本地 RA 33 帧 C 16 点和 B 单点，RA 65 帧两点，LB 32 帧 33 点。序列、起点和 QP 见 [主表](results/r142_mix/cohort_c16_b1/coverage.csv) 与 [两个时段](results/r142_mix/short_release/points.csv)。完整曲线取 QP 22、27、32、37，D 只作历史参考。
5. 使用 EncoderApp、DecoderApp。普通程序关闭统计，配对观察仅用于 J。保留码流指纹、逐帧 MD5、十六进制 PSNR 和时间顺序。
6. 按项目脚本规范汇总，Y、U、V 各自计算后取 6:1:1。按序列等权，长度和通道分开，回传原始报告和程序指纹。
7. 已完成授权短窗。正式范围 RA A/B/C、LB B/C/E。全帧由用户安排，未自动提交。
