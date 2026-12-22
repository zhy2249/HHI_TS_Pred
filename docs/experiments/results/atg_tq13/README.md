# TQ13　历史数值复核与费用表

[报告与方法](../../atg_tq13/README.md) · [分析目录](catalog.csv)。表内节省记正，负值为损失。没有新码流、PSNR、BD-rate、整机计时或补点。

## 样本与身份

- [Q 六点](inputs_q.csv)按行由 0 到 5，其中前四个为 W 和 J 所在窗口。[W 价格来源](wide_inputs.csv)含四段的滤波前整数重建和分数位指纹。[J 来源](orbit_inputs.csv)为上述首帧的配对动作与搜索失真记录。
- [L 长窗](inputs.csv)由 6 到 31，LB 与 RA 保持分列。positive 是旧数据中普通变换子集的块数。旧投影误差和原轨迹来自此前研究。各组覆盖不能相加。
- [历史 CPU 输入](costs.csv)用于计算限额。沿用[原 TQ12 目录](../atg_tq12/README.md)，未启动新的计时。

## W 和 J 的结果

- [四点汇总](main.csv)、[逐点](raw.csv)和[逐行复核](check_w.csv)。net 已计选择费，net24 另扣每窗 24 bit 的假设版本费。D 和 R 是原减新贡献，debit 为选择位占比。search 不进入净值，sameword 是固定原字的另一对照。FREE 属于放宽参照。
- [W 掩码控制](shortcuts.csv)中 new 只限制新增尺度，both 为两侧都限制。sameK 只要求非零数相同，未要求支撑集合相同。[真实选择算例](example.csv)以新减旧记录 dD 和 dR，其中 dD 已除乘子。
- [W 读出比较](cross.csv)，gate 0 至 5 对应 L 至少 32、L 至少 64、K 至少 16、绝对幅值和至少 24、第一或第三条件，以及 L 至少 16 且 K 至少 8。title 和 qp 是按片名和 QP 分别互换。free 为逐行放宽值，不等同于免费任选全部尺度。
- [独立枚举](exhaustive.csv)比较 T32 的 390625 种共同规则。[J 选择器](selector.csv)和[按点映射](mapping.csv)属于七种局部动作。二者费用不同。E 无标签，S 两位终态，C 奇数个数进位，A 幅值和进位，T 幅值次低位异或，K 非零数奇偶，O 奇数个数模 4。level 0、1、2 分别为全共用、按变换分类、再分面积。
- [旧字藏符号](entrance.csv)中 exposure 为旧末位置能确认旁路的毛比例。unknown 为缺失可核验选项的比例，optim 免费跳过失败，仅作判断。

## 等宽搜索与免信令方案

- [代理汇总](compare.csv)、[逐窗主条件](price_points.csv)、[完整前向汇总](scores0.csv)、[支撑受限汇总](scores1.csv)。view 0 在 Q 用前向系数，在 L 用普通 DCT 子集。view 1 为 L 的原非零位置投影。old 为冻结费用代理。free 出现在 branch 表示允许重新择优，出现在 name 表示免费任选尺度。
- [免信令规则](small_mean.csv)、[按片名留一逐点](delayed.csv)、[四路径重选](reprice.csv)。局部与最终投影分列，hold 为每次排除整个片名，learn 为按 12 窗选参数，oracle 为在同窗选参的诊断。none 保留原索引与块内标志，tri 再用相邻转移。
- [精细步长对照](stepmean.csv)、[受限格点容量](celllimit.csv)、[可见位置](reach.csv)、[工作量](resource.csv)和[时间限额](cost.csv)。工作量估计不代表整机时间。[独立数值检查](checks.csv)含穷举与算法复核范围。
- 分支搜索记录、其他候选和归档复算输入见本地复算包。不上传原始视频、码流、重建或旧入口数组。
