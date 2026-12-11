# R48 · 成对的原生符号损失与 CTU 末尾的条件编码

R47 原生分支分数差可以区分错误率，但大量符号集中在第一置信区间。有两个可核验的原因。累积边界 L1 随有效样本数增长，之前的比率丢失了这一数。其次，两种符号组合共有的重建误差拉大了分母，哪怕某边界样本对符号完全不敏感。

取真实前缀下两侧最小代价的符号组合。对每个原生边界样本，令 d 为较差组合的 L1 减较好组合的 L1，Δ=Σd，Q=Σd²，m 为样本数。两边相同的代价逐项抵消，Δ²≤mQ。允许单个 d 为负。用有限量表分别检验原区间、2mΔ/(a+b+2) 的尺度修正、Δ²/Q 的成对标准化及二者粗级别联合。相同分支总价单列。每个输入都来自原生反量化、色度缩放、Gray 枚举及已经解出的真实符号，严格按实际 prefix 取值。对比原生动态符号上下文，单独评估真实重建顺序是否改变同一上下文的符号顺序。[可执行量表、散度恒等式与界](../../lean/TSPred/PairedMargin.lean)

生产候选调度使用 DecSlice 已存在的 CTU 语法后、重建中、终止前的位置。在同一算术流接续解读所需符号，编码须按同序在本 CTU 主语法之后写入。此时序验证之前，使用原顺序 pre-bin 费用的实验只列为条件 J。16 格和粗联合格在四窗冻结，并保留逐源留一和不同 QP/时段的复核。若需额外荷载或上下文状态费用，计入实发对照。


## CTU 同一算术流和可独立解码的位数

选择 joint 置信量，预装表为四开发窗冻结的 8×3×16 个有符号系数。常规 EncoderApp 在原生 sign predictor 已计算真实组合代价时保存离散类，按 CU/TU 的解码重建顺序在 CTU 主语法之后发出原生错误 flag。DecoderApp 只读 SPS 版本 48 和分量掩码，并用自己的预测图、反量化值和已解前缀生成概率。把 CTU 下沿原先为符号占据的空间 CABAC bin 槽预留在原处，并在真实符号出现时填入，防止改变其他上下文的短窗历史。原生 RDO 估价保持 Current，首轮先测冻结决策。码流无需第二次算术终止或独立逐图长度。

独立固定 q 的 native 重编码四臂全部由新 DecoderApp 从头解码，15 窗共 60 条流，每条 32 图均与 Current 的三个分量 MD5 相同。下表为同时启用两分量组的真实文件位数，百分比分母为原图片比特。尚未据此预测全帧达标。

| 序列 | 起始帧 | QP | 实发差（位） | 占原图片比特 | 解码图数 |
|---|---:|---:|---:|---:|---:|
| BQSquare | 96 | 27 | -48 | -0.0147% | 32 |
| BasketballPass | 96 | 27 | -160 | -0.0487% | 32 |
| PartyScene | 96 | 27 | -600 | -0.0308% | 32 |
| Johnny | 192 | 32 | -64 | -0.0335% | 32 |
| BQMall | 256 | 22 | -264 | -0.0248% | 32 |
| BQMall | 256 | 27 | -144 | -0.0299% | 32 |
| BQMall | 256 | 32 | -16 | -0.0064% | 32 |
| BQMall | 256 | 37 | 40 | +0.0292% | 32 |
| FourPeople | 352 | 27 | -264 | -0.0521% | 32 |
| FourPeople | 352 | 32 | -104 | -0.0362% | 32 |
| BasketballDrill | 192 | 22 | -1976 | -0.1063% | 32 |
| RaceHorsesC | 128 | 27 | -464 | -0.0283% | 32 |
| KristenAndSara | 256 | 37 | 24 | +0.0194% | 32 |
| PartyScene | 464 | 37 | 32 | +0.0092% | 32 |
| Johnny | 560 | 22 | -240 | -0.0367% | 32 |

[开发三窗](results/r48_paired/wire_development/wire.csv) · [BQSquare](results/r48_paired/wire_smoke/wire.csv) · [11 个独立留出及分量消融](results/r48_paired/wire_heldout/wire.csv)

正常编译命令为 `cmake -S . -B build/r48-native -DCMAKE_BUILD_TYPE=Release -DNX2_TOPLEVEL_OUTPUT_DIRS=OFF -DNX2_ENABLE_LINK_TIME_OPT=OFF -DNX2_ENABLE_TRACING=FALSE -DCMAKE_CXX_FLAGS=-DJVET_BJUT_TS_R48=1` 及 `cmake --build build/r48-native --target EncoderApp DecoderApp -j6`。编码侧环境 TS_R48_MODE=0/1/2/3 为关闭/亮度/色度/两者，解码只依据 SPS。首个 BQSquare 1 帧功能点主动重建相同，完整 32 帧的正常编解码核对保存到 runs/ts_r48/native/。



正常 32 帧 Entry 验证完成。BQSquare QP27 和 BQMall QP32 的活动 EncoderApp 输出与独立 recoder 均逐字节相同，分别少 48、16 位。两者各 32 幅 Y/U/V 的重建 MD5 和三分量十六进制 PSNR 均未变化。同一构建关闭 R48 的 BQSquare 流与官方 retrained Current 逐字节相同。该点编码 CPU 用时从 437.659 秒变为 441.264 秒（+0.824%）；两次分别绑定不同逻辑核，尚无配对重复。BQMall 的活动 809.649 秒和原始回执的 799.138 秒来自不同负载时段。五窗解码在固定单核按三程序的六个排列轮换，相对于官方原版累计 CPU 为 99.27% 至 100.82%，个别单次配对超过 101%。这只是 32 帧诊断。BQMall 同质量四 QP 的 32 帧分量积分 Y/U/V 为 −0.012560%、−0.013617%、−0.014616%，6:1:1 为 −0.012949%；只按 GOP 频次重权的数值投影为 −0.010749%。[正常编解码回执](results/r48_paired/native_first/points.csv) · [分项计时和离散度](results/r48_paired/timing_first/points.csv) · [独立四点积分](results/r48_paired/quality_bridge/integral.csv)

## 给脚本窗口的交接单

1. 本地 ts_r48，重训练 Current 及同一 32 帧数据身份。
2. Oracle 原顺序条件价、各置信统计与公共参数、真实重建顺序和原生控制独立。
3. 逐样本绝对损失、联合分量缩放及每个预测符号的真实位核对。
4. 四开发及 11 冻结留出，覆盖 QP22–37 和另一区间。
5. 保留原生价行、置信度、错误数、上下文顺序和全图分母，限制体积。
6. 任何保留方法需同一主 CABAC 的主动编解码、SPS 开关、逐图 MD5 与复杂度验证。
7. 全帧门槛和分量积分同主任务。
