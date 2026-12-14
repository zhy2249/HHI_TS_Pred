# R136　保持导数的对称赔率映射

2026-12-14。上轮 [R135](TS_Predictor_R133_R135_Borders.md) 的两个开发窗在二阶预测时倾向联合整数解，在原有赔率映射时第一次反转。保持两个输入信号、训练中心、系数和全部状态不变，仅修正从整数目标量到概率行的映射。参考 Current 0b22a34，冻结 R82 ebe9fa1，局部基准 R131 65e17ae。

## 数学与整数域

记 U=2²²，d 为 R135 预测的带符号整数。原规则沿偏好方向改变赔率的倍数为 1+|d|/U。若希望零点附近的赔率响应到二阶符合对数赔率线性化，正向大小 x=|d| 应接近 1+x/U+x²/(2U²)。取分子和分母截距同为 2U 的仿射质量。符号反转时交换两项且一阶斜率为 1/U，唯一系数为 +1 和 −1。使用

    N = 2U + d
    D = 2U − d
    j' = ⌊512 N (2j+1) / (N (2j+1)+D (1023−2j))⌋

[Lean](../../lean/TSPred/SymmetricTilt.lean) 证明上述唯一性、互逆性、合法范围与中点展开的精确交叉乘积。原方向倍数与二阶多项式相差 x²/(2U²)，新方向倍数相差 x³/[2U²(2U−x)]，后者在 0≤x≤U 时不更大。两者相对多项式的误差符号不同。只有 |d|<2U 时才使用这组正质量。所选联合表的实际范围为 −2976687 至 1646712，全部满足更紧的 |d|≤U。这里没有证明对数费用或真实码长必然下降。

为复用 [已构建的原生观察器](../../scripts/ts_r134_build.py)，将 |d| 转换为 2U|d|/(2U−|d|) 的最近整数，恢复符号后送旧映射。该等价性逐行检查，不对所有 d 假设成立。[检查器](../../lean/CheckSymmetricTilt.lean) 对两套冻结系数的 75×512×2 个组合全部核对，并对 150301 个真实位置重算原行和两套新行的 Q15。检查失败则禁止复用观察器。实际双端可直接取新式，免去二次舍入。

## 初始诊断和迁移条件

[脚本](../../scripts/ts_r136_symmetric.py) · [窗口](results/r136_symmetric/c9/points.csv) · [核验](results/r136_symmetric/c9/identity.json)。R136 联合系数 9510、22809 来自 R135 的既定二次目标。相加对照 12286、25336 只拟合两条轴。9 个 C 类 33 帧点和单列 65 帧点保持当前版最终 skip 轨迹，数值为 ΔJ/λ 位。

| 方法 | 两个开发点 | 其它 7 个 33 帧点 | 65 帧单点 |
| --- | ---: | ---: | ---: |
| R135 独立相加 | −23.650 | −264.782 | −13.951 |
| R135 联合 | −22.780 | −252.212 | −13.827 |
| R136 独立相加 | −22.802 | −269.671 | −14.993 |
| R136 联合 | −23.626 | −260.973 | −14.726 |

开发窗联合解在新映射下重新领先。其它窗口仍然偏向相加，说明概率表达与样本迁移是两个不同问题。R136 联合相对 R135 联合在 9 点中有 8 点下降，RaceHorsesC 128 QP37 多 0.831 位。相加在该点多 2.675 位。优先核验联合解，保留相加及原两条轴。此时没有读取新映射在额外 4 个 33 帧点上的结果。若在新增内容上出现明显反转，需核对不同组对 C 类收益和 B 类迁移的影响。当前版本不再使用新增窗口调整系数。

## 冻结后迁移与实发

[逐窗实发](results/r136_symmetric/wire14/points.csv) · [分数价格](results/r136_symmetric/wire14/prices.csv)。对 261181 个真实 skip 事件核对所有状态，R131 原头与决策不变。每格列出相对 R131 的 ΔJ/λ 和实际位差。

| 组合 | 既有 9 个 C 点 | 新增 3 个 C 点 | B Cactus 33 帧 | C BQMall 65 帧 |
| --- | ---: | ---: | ---: | ---: |
| 对称相加 | −292.47 / −336 | −207.43 / −208 | −10.92 / −16 | −14.99 / 0 |
| 对称联合 | −284.60 / −328 | −199.10 / −200 | −12.88 / −24 | −14.73 / 0 |

联合的 12 个 C 类 33 帧点都有节省，合计 −528 位。重归一化 −475、收尾 −69、转义 +16 位。相加共 −544 位，差距随取整和转义而变。原有理相加在 C 类累计 −584 位，其中收尾就占 −93 位。新映射联合解在新增 PartyScene 37 和 Cactus 37 相较新映射相加各少 8 位。65 帧的联合重归一化 −17，收尾 +17。保留事先选定的联合解为新双端，未宣称它在所有实发对照中最小。

R136 双端源码 5eb497b，脚本 cf3a492。[共享实现](../../source/Lib/CommonLib/TsBorderOdds.h) 将缺边编码成 0，其余编码成 1 加两位静默标志。两张表的中心与系数固定，按 2 种有信息的上下文及 5×5 个边码预计算 50 个有符号整数，200 字节。k≥2 原行返回，无新增图片状态和量化搜索。已有 8 位版本字段在 RA 中采用 136，LB 保持 82。只启用 JVET_BJUT_TS_R136=1，默认仍是 R82。固化的中心表经观察器用编译期断言核对 75 种组合。源树 f432773e1af8aac490bc291a2a2c242a1cd75c7b，从 R82 和 R131 导出的源补丁分别应用到临时索引，均精确还原该树。正式接收和普通搜索另列。

## 独立接收验证

[构建指纹、补丁与命令](results/r136_symmetric/build.json) · [逐点质量](results/r136_symmetric/fixed_c13/knots.csv) · [分量曲线](results/r136_symmetric/fixed_c13/curves.csv) · [相对 R131](results/r136_symmetric/fixed_c13/paired.csv) · [逐图分账](results/r136_symmetric/fixed_c13/pictures.csv)。R136 原生程序同时接收 R131 和 R136。R131 重写结果和旧签收流逐字节相同，两个版本保留原生轨迹、符号、支撑、强弱、面积历史。每个新增 mask 和价格均对照独立观察器。75 种边码与中心表的编译期断言通过。全部 15 点 527 帧次逐帧与 Current 重建一致。此批基于冻结的搜索决策，普通写端单独签收。

| RA 33 帧序列与起点 | Y % | U % | V % | 6:1:1 % | R131 % |
| --- | ---: | ---: | ---: | ---: | ---: |
| BQMall 256 | −0.13747 | −0.13743 | −0.13750 | −0.13747 | −0.12891 |
| BasketballDrill 192 | −0.21984 | −0.21971 | −0.21837 | −0.21964 | −0.21365 |

13 个 C 类 33 帧点均少于 R131。271675 个 skip 中 161343 次换行，其中 108334 次费用下降、53009 次上升，合计 −20497796/32768 位。重归一化 −620、收尾 −36、转义 +16、SPS 0，合计 −640 位。新增的 RaceHorsesC 128 QP27 在模型和实现冻结后才读入，较 R131 少 112 位，对 Current 少 2224 位，−0.11945%。该序列 QP37 对 Current 仅 −0.05441%，仍需 QP22。PartyScene 尚缺 QP22、27。另列 B 类 [Cactus 96 QP37](results/r136_symmetric/cactus37/points.csv) −0.17590%，C 类 [BQMall 256 QP37 的 65 帧](results/r136_symmetric/mall65/points.csv) −0.10511%。

[覆盖](results/r136_symmetric/panel_c13/identity.json) 和 [条件压力测试](results/r136_symmetric/stress_fixed_c13/scenarios.csv)。两条已齐曲线等权 −0.17855%，同序列 LB R82 −0.14913%。Q15 加 SPS 预测 −0.17611%，条件误差上端 −0.16652%。放入一个 33 到 65 帧的偏移量后，区间上端 −0.14244%，仍有落后 0.00669 个百分点的可能。两个序列都贡献过拟合样本，未将此结果外推至全部序列。RA 正式 2/15、LB 正式 7/12 有完整曲线，D 不参与。[阶段负载](results/r136_symmetric/through_dec_a26c.json) 中最多三路编码加一次编译或解码，正常写端开始后最多四路编码，未见并发检查点。

## 正常搜索、LB 兼容和新增 C 样本

[BQMall 起点 256 QP37](results/r136_symmetric/writer_c37/identity.json) 使用正常 33 帧编码路径，带最终 CTU 统计。对 R131 的 924 个 CTU，搜索 D、R、λ 缩放和 J 逐个相同，累计 D=4481432018。写端实际价格变化 −571587/32768=−17.44345 位。按原生 k=0、1、2 分拆为 −203005、−368582、0 个 Q15 单位。[逐图](results/r136_symmetric/writer_c37/pictures.csv) · [分布](results/r136_symmetric/writer_c37/distribution.csv)。143 个 CTU 受影响，104 次改善、39 次退化、781 次相同。收尾和重归一化后对 R131 少 8 位，较 Current 少 224 位。候选逐字节等于独立回放，逐帧重建不变。此运行带统计，不能用于普通编码计时。

[LB 32 帧 33 个点](results/r136_symmetric/lb_ce7/receiver.csv) 重写 R82 均匹配冻结的码流，新解码器关闭 RA 功能后 1056 帧重建与 Current 相同。这是读端和固定轨迹验证。沿用同质量下 [C/E 七条完整曲线](results/r114_budget/lb_ce7/curves.csv) 的 −0.14340%。B 类只有辅助单点。

新增 [PartyScene 96 QP27](results/r136_symmetric/party27/points.csv) RA 33 帧，同质量相对 Current −3624 位，−0.17904%。在 R131 后少 55.74 个分数位，重归一化和收尾分别 −52、−12 位。该点未用于冻结 R136，未混入首批 13 点及原压力测试。PartyScene 仍缺 QP22。

11:04 同一 a26c 启动标识下两路 QP22 的工具会话以 143 退出。检查锁和进程已消失，最后的采样中无打开的检查点，未见 OOM 增量。原因未确定。仅改变托管方式，以用户级、有时限的临时任务恢复原检查点，系统重启后不会自动重启任务。命令见 runs/ts_short_lanes/a26c_race22_v2.sh 和 a26c_party22_v2.sh，CPU 10 和 0，保持 840 秒周期。

## C 类 15 点与独立序列曲线

补到 [RaceHorsesC 128 QP22](results/r136_symmetric/race22/points.csv) 后，合并已匹配的 [C 类 15 点](results/r136_symmetric/fixed_c15/knots.csv) 和 [三条曲线](results/r136_symmetric/fixed_c15/curves.csv)。这一扩展覆盖前面的 13 点以及新增两个 QP，不能重复加权。RaceHorsesC 的 R136 结果为 Y −0.10531%，U −0.10804%，V −0.10885%，6:1:1 −0.10609%。R131 同序列 −0.09898%，同序列 LB R82 为 −0.10000%。该序列没有贡献 R136 拟合质量。新增 QP22 较 R131 少 168 位，比 Current 少 4240 位。

三条等权 Y/U/V/6:1:1 为 −0.15420/−0.15506/−0.15491/−0.15440%。相同序列的 R82 RA −0.05533%，R131 RA −0.14718%，R82 LB −0.13275%。R136 相对同序列 LB 的差为 −0.02165 个百分点。15 个点与 R131 对照，393299 个位置改变 246961 次，Q15 合计 −26355804，实发 −872 位，含重归一化 −823、收尾 −65、转义 +16、SPS 0。[组内匹配](results/r136_symmetric/panel_c15/coverage.csv) 尚缺 PartyScene QP22。RA A/B/C 和 LB B/C/E 正式平均均保留为空。

[压力测试](results/r136_symmetric/stress_fixed_c15/scenarios.csv) 从三条已齐序列以外的内容估计费用误差，排除 RaceHorsesC 自身。三条费用预测为 −0.15282%，条件上端 −0.14998%。套用 BQMall 的时长对数差后，上端为 −0.11827%，相对匹配 LB 可能落后 0.01448 个百分点。

## 解码时间

[全部配对](results/r136_symmetric/dec_d14a/pairs.csv) 用同一未插桩程序解码匹配的 Current 和 R136 码流，在 CPU 8 每点预热一对并以两个顺序各实测 4 对。与先前 C 类 13 点的读端范围对应。计时不含新到的 PartyScene 27 和 RaceHorsesC 22。C 类 33 帧 [104 对](results/r136_symmetric/timed_c13_d14/summary.json) 累计 CPU 比 100.870%，四条序列等权 100.907%。BQMall、BasketballDrill、PartyScene 和 RaceHorsesC 分别 100.600%、100.874%、101.308%、100.846%。[单点](results/r136_symmetric/dec_d14a/points.csv) 超过 101% 的有 PartyScene 32、37，RaceHorsesC 37，BasketballDrill 22、27。B 类 Cactus QP37 为 100.445%，BQMall 65 帧 QP37 为 101.271%。不能保证所有点的增加都小于 1%。与 R131 的测次和覆盖有差别。

## PartyScene 非重叠区间

2026-12-14。起点 96 的 33 帧作为预测源，起点 320 的 65 帧作为测试，均为 50 fps、QP37、IP64。目标开始前冻结于 0c22db8。[预测](results/r136_symmetric/party65_prior/forecast.csv) · [逐项差异](results/r136_symmetric/party65_validation/error.csv) · [分组费用](results/r136_symmetric/party65_validation/families.csv) · [实测](results/r136_symmetric/party65/points.csv)。首段 33 帧加入 POC64 的 CRA 和另 31 个普通帧作为结构模型。直接重复模型则将 POC32 视作再次出现的普通端点。以相同的原生费用单位重算。

R136 结构预测为 Current 983248 位，节省 1196.25 位，−0.12166%。实际 Current 694328 位，节省 1040 位，−0.14979%。实际节省数量偏少但比例增大。位差占比的偏差 −0.02812 个百分点，可分为覆盖量变化 +0.08045、单位价格变化 −0.05637、区间费用 −0.00071、收尾 −0.00086 和基数 −0.05063。skip 事件数从预测 28257 缩减至 13122，按对称分解增加 460.47 分数位，单位响应改善抵消 238.33 位。结构预测的首段和第二段价格分别低估 81.27 和 85.90 位。直接重复模型的比例 −0.14766% 更接近观测，但未计第二帧内组新增的 24 位版本开销，其基数也高估 84960 位。不同时间段有内容差异，不能据这一点否定 CRA 结构。

本轮 [Lean 核对](results/r136_symmetric/party65_validation/identity.json) 使用 CheckPhaseForecast 重算 6 个结构字段，80 个覆盖及响应分解和 4 个归一化误差恒等式。没有将 65 帧结果混入 33 帧曲线。

## 补齐配对

原生非插桩程序、同一启动周期和 CPU 8。补测 [RaceHorsesC QP22、PartyScene QP27、22 及第二个 65 帧点](results/r136_symmetric/dec_a26c_last/points.csv)。[完整 C 类 33 帧 128 对](results/r136_symmetric/timed_c16_a26c/sequences.csv) 的累计 CPU 比 100.945%，四条等权 100.914%。BQMall、BasketballDrill、PartyScene、RaceHorsesC 分别为 100.600%、100.874%、101.087%、101.095%。[两条 65 帧 QP37](results/r136_symmetric/timed_c65_2_a26c/sequences.csv) 合计 100.541%，等权 100.687%。B 类辅测保持单列。

[普通编码正反序](results/r136_symmetric/enc_a26c_ba/combined.json) 只测 BQMall 256 QP37 RA 33 帧。先 R136、再同程序关闭实验，反向次序复测。两次控制码流均与重训练 Current 逐字节相同。候选 CPU 合计 2053.83 秒，控制 2065.86 秒，CPU 比 99.418%，墙钟比 99.371%。第一次与编译重叠 39 个采样，反向次序单独的 CPU 比 99.659%。样本不足以推断稳定提速。

## 给脚本窗口的交接单

1. 目录 ts_r134 复用观察器，ts_r136 独立派生，分支 codex/ts-r85-ra-support。
2. 诊断使用 R131 与 1c8ff74 的观察器。双端使用 5eb497b 源码、JVET_BJUT_TS_R136=1，整数映射 35f404f。
3. 对照 R131、R135 同一组信号和斜率，Current 0b22a34 与 R82 ebe9fa1 不变。
4. 33 帧 C 类优先，B Cactus 辅助，65 帧 BQMall 单列。D 只作历史参考。LB 32 帧仅在双端版本改变时验证。
5. 运行 ts_r136_symmetric.py，再用 ts_r136_wire.py --source 指向已核验的 R135 记录。新输出指定独立 --out。
6. 核验等价适配表的 76800 种输入和每个实测事件。计费与实发分开。保留相加与联合、原赔率与新赔率。
7. ts_r136_report.py 核对独立接收，ts_r123_j.py --version 136 核对普通搜索，ts_r96_time.py --version 136 独立计时。只测授权短窗。
