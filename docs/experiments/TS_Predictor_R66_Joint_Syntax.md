# R66 · 三种解码端条件编码的整流消融

冻结三种解码端信息。第一种是 R48 已量化幅度及边界损失得到的延迟符号条件。第二种是 R61 前一已解参考图的幅度中位数，用于当前块的显著及绝对水平阈值。第三种是 R65 前一参考图的非零面积及持续累计的专家费用证据，用于显式 CBF 与 skip。R64 的第二张 skip 面积图在既有 11 个窗口仅产生少量不一致的字节差，初次组合采用存储成本较低的 R65。全部工具都只改变实际算术表达，量化次数为原有一次。

R66 的 SPS 扩展版本 66 后跟三位，最低位开启所有分量的 R48，中间位开启 TS 与普通的 R61，高位开启 R65 的 CBF 与 skip。没有逐 TU 新信令。在相同真实 q 下，分数组合费用可以分项，但算术区间、终止和转义费用不必相加。实测全部八个子集，按实际完整文件计算三个二阶和一个三阶交互，并逐子流复核各单项与旧独立实现的算术输出。双端从同一 SPS、与当前 POC 相邻的有效参考图和已解的实际 bin 恢复条件。正式性能以正常 EncoderApp 和 DecoderApp 验证。[原生划分与整流交互](../../lean/TSPred/JointSyntax.lean)

## 应用、四点曲线与跨时段校验

三单臂与各自先前的实际算术子流逐个相同。11 个既有留出中 10 个整文件减小，BQMall QP37 增加 32 位。两个事先保留的窗口中，BQMall 第二时段 QP32 少 488 位（−0.09459%），FourPeople 第二时段 QP37 少 16 位（−0.01001%）。BQMall 第一时段 QP32 的正常 EncoderApp 与独立重编码器文件逐字节相同，三分量编解码散列一致。FourPeople 第一窗口 QP27 的正常编码同样逐字节复现，真实 J −0.13255%，32 幅三分量 MD5 一致。[FourPeople 正常编码](results/r66_joint/normal_fourpeople/points.csv)

R66 v2 通过 19 个 32 帧窗口各八臂的正常 DecoderApp 验证，另有 64 帧同条件验证。[完整消融](results/r66_joint/panel/contrast.csv) · [保留 C 窗口](results/r66_joint/prospective_bqmall/contrast.csv) · [保留 E 窗口](results/r66_joint/prospective_fourpeople/contrast.csv) · [正常编码](results/r66_joint/normal_bqmall/points.csv) · [正常解码](results/r66_joint/decoded_v2/checked.csv)

32 帧四点实测加权 BD 为 BQMall −0.06871%、FourPeople −0.10833%。只按正式长度的 GOP 频率重权分别为 −0.08311%、−0.13697%。真实连续编码的 BQMall 64 帧中，前 32 帧的原始码量与活动码量序列均逐 POC 相同。后 32 帧实发 −160 位，对应 −0.09691%；仅用前窗口预测该段为 −0.03218%。同 QP 跨内容时段的稳定阶段误差在 BQMall 和 FourPeople 分别约 0.097、0.055 个百分点。按完整已观测 GOP 形成的条件上下界只对其凸包内的后续内容成立；含尾部不足一周期样本的相位均值可以落在该凸包之外。已保留所有超界值。[C 类曲线](results/r66_joint/bqmall_curve/integral.csv) · [E 类曲线](results/r66_joint/fourpeople_curve/integral.csv) · [连续与异时段实际校验](results/r66_joint/temporal_transfer64/time_transfers.csv)

正常 v1 在四窗各六轮平衡解码的相对官方 CPU 为 99.42%–102.06%。v2 确认整族所有修正为零时省掉前图扫描，普通色度的三个可达概率表相同则省去面积中位数运算。处理禁用图片、版本切换与异常 CTU 的状态具备显式重置。v2 对官方同条件为 99.11%–100.58%；对其自身关闭工具时 RaceHorsesC 为 102.00%。注册表有 13,312 个真实概率行映射以及 10,183,680 个范围 256–510 的原生划分宽度对照通过。R78 把对照扩展到低概率事件可到达的 64–255。[整数表](results/r66_joint/compiled_table/identity.json) · [v1 计时](results/r66_joint/timing_decoder_v1/points.csv) · [v2 计时](results/r66_joint/timing_decoder_v2/points.csv)

## 给脚本窗口的交接单

1. ts_r66，基线重训练 Current，SPS 版本 66，按三位开关列出完整八臂，关闭保留原版。
2. 三单项、三两项、三项联合与 Current，报告分量、逐序列和不同 QP 的实际整流收益。
3. 重编码器必须复现完整 Current，三单臂 CABAC 子流与 R48/R61/R65 独立结果逐图相同，候选须从 SPS 独立解码。
4. 四开发、十一既有复核、已注册两个未用于设计的新窗口及连续 64 帧的启动外验证。
5. 保留逐图比特、位流和原程序签名、整数模型见证。使用两份以上有效四 QP 锚点校验 6:1:1 投影。
6. 正常编解码应用比较各自输出、正式同机配对独立计时，严禁将诊断程序的耗时当作工具复杂度。
7. 按跨序列稳定性、复杂度和实际参考启动程度决定全帧验证，负点保留。
