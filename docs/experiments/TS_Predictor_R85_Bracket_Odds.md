# R85 · 用已解码的双向参考估计残差支撑

2026-12-13，研究分支 `codex/ts-r85-ra-support`，首个编解码实现 `57fe550`。重训练 Current 为 `0b22a34`，改进起点为 R82 快版 `ebe9fa1`，mode 7。两者的远端提交与已登记源码一致。仅执行 LB 32 帧、RA 33 或 65 帧的独立编码。全帧任务不运行。

## 假设与可观测条件

R82 同时使用 POC−1、POC−2 的条件在分层 RA 上很少成立。当前图的每个显式 skip 事件已经有 R82 的原生概率和实时更新的 CABAC 上下文。这里仅在最终写入阶段修改该 bin 的概率，所有试探、量化次数、逆量化、符号、系数和 R82 专家更新保持原样。实际选择结果仍由原搜索确定，若未来把价格反馈到模式搜索，固定重建证据须重做。

从当前 slice 两个活动参考列表中筛选同层、POC 校验通过、同尺寸且残差网格已完成的图。排除 intra 和 IRAP。按显示顺序在两侧各取时间最近的一幅，仅在两侧到当前图距离相同时启用。右侧图按解码顺序必须已经收到。区域按原 R82 的 4×4 亮度格映射，任一分量峰值非零即有支撑。当间距为 1 时，R82 已经使用左图，保留左右占用顺序，共 4 个条件。当间距大于 1 时，用有支撑的端点数区分 3 个条件。未满足条件时回退到 R82。小样本风险由异序列检查监测。

## 从配对不一致事件推导赔率

记 R82 原生行号为 j，p=2j+1，z=1024−p。将已选 bit 与概率 p/1024 的独立虚拟 bit 配对，直接对虚拟 bit 积分。若真实的一和零的相对质量为 a·p 与 b·z，两个不一致方向的质量分别正比于 a·p·z 与 b·z·p。条件于不一致，赔率为 a/b，消去了原生行的异质性。该假设只在同一分组中成立时才能跨行迁移。

开发数据中按组累加 A=512+Σ[y=1]·z 和 B=512+Σ[y=0]·p。常数 512 对应每侧半个不一致样本。给分母 d=A+B，损失 A(d−x)²+B x² 相对 x=A 的增量为 (A+B)(x−A)²。最终行取 `floor(512 A p / (A p + B z))`，等距时向上选取。7×512 张表项为 16 位，运行时无概率除法。

[Lean 规格](../../lean/TSPred/BracketOdds.lean) 证明不一致质量恒等式、该局部平方损失的最小性、原生中点取整的最小性、整数乘积范围、无未来图时的恒等性、单 bin CABAC 区间读取和相同 native 状态更新。结论以有效参考网格、两端输入一致及合法区间为条件。参考管理、码流封装和整个编码决策树依靠真实实现验证。平方损失不能保证 Q15 价格、文件长度或 BD-Rate 改善。

## 实现与核验

[编码器](../../source/Lib/EncoderLib/EncLib.cpp) 与[解码器](../../source/Lib/DecoderLib/VLCReader.cpp) 共用[参考选择和查表](../../source/Lib/CommonLib/TsBracketOdds.h)。`JVET_BJUT_TS_R85=1` 且启用 R82 时，使用默认 mask 7 并允许图像重排的编码配置发 SPS 85，保持原 8 位版本号和 3 位掩码。显式 `TS_R82_MODE=7` 和普通 LB 保留 SPS 82。普通解码按 SPS 驱动。原生 Current、R82 和 R85 使用各自身份，R85 无需逐块标志。四个 RA 点的 SPS 相比 R82 新增字节均为 0。

通过真实 R82 正常编码和接收取得 CABAC 行、实际 bit、前后格点数，完成 CTU 后另外读取当前真实支撑。后者不参与编码。[独立观察器](../../scripts/ts_r85_observe.h) 逐事件比对字节网格与打包计数。[Lean 重放](../../lean/CheckBracketOdds.lean) 核对类别、训练质量、各事件概率行、原生 Q15 整数价与累计差。[冻结回执](results/r85_bracket/fit/identity.json) · [BlowingBubbles](results/r85_bracket/blind_bubbles/identity.json) · [BQMall](results/r85_bracket/blind_mall/identity.json)。

## 短帧数据和偏差

RA 使用 RAeu 的 nx2High、对应 C 或 D 类配置和逐序列配置。四点均为 33 帧，RaceHorses 的 IntraPeriod 为 32，其余三条为 64。分母采用 Current 编码日志中的图像位数，另核对文件字节差。每行只有一个 QP，不计算 BD-Rate。

| 序列与起点 | QP | 数据用途 | 原双图可用 / 新双图可用 / 显式 skip | R85 相对 R82 分数位 | 相对 R82 实发位 | 相对 Current 实发位 | 相对 Current 码率 |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| BQSquare 96 | 32 | 开发 | 0 / 2734 / 3605 | −104.07 | −104 | −160 | −0.09217% |
| RaceHorses 160 | 32 | 开发 | 0 / 9498 / 9498 | −213.57 | −256 | −280 | −0.11387% |
| BlowingBubbles 256 | 37 | 独立复核 | 0 / 2416 / 3521 | −29.63 | −32 | −48 | −0.03883% |
| BQMall 256 | 37 | 独立复核 | 0 / 3382 / 4645 | −87.30 | −96 | −128 | −0.07864% |

四点 R82 与 Current 的 132 帧三分量重建 MD5 及每图十六进制 PSNR 一致。R85 对全部实际语法做[双路算术编码](../../scripts/ts_r85_mirror.py)，原分支逐片匹配输入，另一分支由正常 R85 程序独立解码并验证全部 MD5。BQSquare 和 BlowingBubbles 还使用插桩版正常 R85 编码器重做，均逐字节复现算术回放，包括码流头、对齐和防竞争字节。其余两点的 R85 使用算术回放及真实接收。[逐点码率与 PSNR](results/r85_bracket/ledger/ra.csv) · [前三点位数与区间](results/r85_bracket/first_pairs/points.csv) · [BQMall](results/r85_bracket/mall_pair/points.csv)。

J 分两处计量。搜索阶段保留每 CTU 的 D、估计分数位和 `calcRdCost`，不改变选择。在最终写入的同一 bit 上同时累计新旧原生价格。相同 D 下，以 bit 为单位的 ΔJ/λ 等于 ΔR。该差值只代表固定决策的语法价格变化。BQSquare 264 个 CTU 中 212 降、36 升、16 平。BlowingBubbles 的 264 个 CTU 中 189 降、59 升、16 平。逐 CTU 汇总再按实际 POC 对照独立接收器的统计。[BQSquare](results/r85_bracket/normal_j/RA_BQSquare_s96_n33_q32.csv) · [BlowingBubbles](results/r85_bracket/normal_j/RA_BlowingBubbles_s256_n33_q37.csv)。

RaceHorses 的 −213.57 分数位在真实算术区间中变成 −225 位，末端输出和字节对齐再少 31 位。只把 BQSquare 的参数迁移给 RaceHorses 时反而多 35.66 分数位。间距 1 且两端均有支撑的类别在 BQSquare 只有 8 次且全选 skip，迁移到 RaceHorses 的 663 次时将期望命中数推至约 638 次，实测只有 535 次，单这一类多约 165.5 分数位。反向迁移 BQSquare 为 −101.09 位。保留这项负结果，后续检查独立于训练图像的当前因果边界信息。[逐类迁移](results/r85_bracket/fit/omit_RA_RaceHorses_s160_n33_q32/slices.csv) · [反向](results/r85_bracket/fit/omit_RA_BQSquare_s96_n33_q32/points.csv)。

LB 的 BQMall 起点 256、QP37、32 帧以普通 R85 联合程序输出 SPS 82。文件与已登记 R82 逐字节相同，三分量 MD5 和 PSNR 一致。[LB 回执](results/r85_bracket/ledger/lb.json)。

## 耗时与验证范围

在同一非插桩 R85 Release 解码器上按三种 SPS 交叉测试。每序列先热身，后用全部 6 个排列，绑定同一逻辑 CPU。四窗合计 R85 / Current 100.754%，R85 / R82 100.272%。各窗对 Current 分别 99.733%、101.061%、99.437%、101.702%。共同构建禁用 LTO，结果不能替代与独立 Current 编译版的最终配对。并发运行中的编码时间及插桩程序不能验收 1% 门槛。未覆盖完整 LB B/C/E 或完整 RA 曲线。[逐窗配对](results/r85_bracket/timing/ratios.csv) · [资源采样](results/r85_bracket/resources.json)。

## 复现与脚本交接

1. 轮次 `ts_r85`，分支 `codex/ts-r85-ra-support`，源提交 `57fe550`。使用当前分支的核验脚本，R85 编解码器使用该提交构建。
2. 依次保留 Current、R82、R85。R85 构建设置 `-DCMAKE_CXX_FLAGS=-DJVET_BJUT_TS_R85=1`，普通环境清除 TS 开关。核对两端的 `TS R85 ... enabled=1`，LB 为 0。
3. Current 身份来自 [重训练审计](results/retrained_cabac_anchor_20261211.json)，R82 快版来自 [R82 编码登记](results/r82_decoder_speed/joint_encoder.json)。各点单独验证 SHA256。
4. 使用本表的序列、起点和 QP，RA 33 帧，LB 32 帧。后续独立 65 帧另列，禁止恢复全帧任务。
5. `scripts/ts_r85_point.py` 一次运行一个短窗。按[复现命令](results/r85_bracket/README.md)构建观察器、Lean 和正式双端，冻结后使用独立序列复核。
6. 结果保存于 `runs/ts_r85`。每点含命令、签名、实际 POC、时间、码流、校验。计价只保留逐 CTU 汇总与必要的压缩事件，不输出像素副本。
7. 解码 MD5、同轨 PSNR、逐图费用及实际位数分别核验。按 Y/U/V 独立积分后再加权，仅在四 QP 齐全时报告短帧 BD。未满足交付门槛，继续独立验证。
