# TS predictor 实验结果台账

最后更新于 2026-12-27。修复版 Current 的复测单独登记。历史 LB 数值各自保留修复前 Current 参考。

本文件仅记录实验标识、测试范围、数值结果和数据状态，不记录算法分析或后续建议。
历史库已登记固定 predictor、条件/历史选择及 R2～R15 的 117 组方法。修复版复测按收件批次单列。
逐点与逐序列查询见 [详细数据索引](results/README.md)：每组按配置、序列、QP 记录码率、Y/U/V PSNR，
并列 Current 参考点，提供逐序列分量 BD-rate 和 6:1:1 加权 BD-rate。

- [修复前逐 QP 数据 CSV](results/rd_points.csv) 共 3,796 条，含 3,728 实测、16 历史 anchor 补点、52 缺失点。
- [修复前逐序列 BD-rate CSV](results/sequence_bdrate.csv) 共 949 条，904 条可计算（889 完整实测、15 含历史补点），另 44 条缺点、1 条参考点未通过。
- [类别汇总 CSV](results/group_summary.csv) 与 [源表、单元格和文件指纹核验](results/sources.json)。
- [QP 分析逐序列 CSV](results/qp_bdrate.csv) 与 [QP 分析类别汇总 CSV](results/qp_group_summary.csv) 覆盖 R3/R6/R13/R14 及已登记的四个 R15，汇总见[第18节](#qp-analysis)。
- 按轮次浏览：[固定 predictor](results/fixed.md)、[条件选择](results/conditional.md)、[R2](results/r2.md)、[R3](results/r3.md)、[R4](results/r4.md)、[R5](results/r5.md)、[R6](results/r6.md)、[R7](results/r7.md)、[R8](results/r8.md)、[R9](results/r9.md)、[R10](results/r10.md)、[R11](results/r11.md)、[R12](results/r12.md)、[R13](results/r13.md)、[R14](results/r14.md)。

R15 的本次范围和分量数值见[历史 LB CE](#r15-lb-ce)与[逐点明细](results/r15.md)。20 组方法的历史 CE、BCE 与覆盖见[复测清单](TS_Predictor_Bugfix20_LB_CE.md)。

2026-10-24 相对 `395f32f` 登记版，R14 新增 132 个实测点，实验 2 的 18 个排除点按新来源重新登记（12 点改值、6 点数值相同）。当时五张数据 CSV 只更新 R14。

2026-10-25双源解码收件/验收：R13-1/2各48条码流，12序列×4QP，共96条、167073025字节，
复制指纹全部一致；原件保留。三对300帧文件及既有17帧前缀共1834帧/观察状态，on/off均通过，
38个采样TU的native回放通过。来源未知字段和CE01缺完整fixture状态见[核验明细](results/r13_dual_decoder_audit_20261025/README.md)。
本次没有新增编码RD/BD数据，不改正式整体及逐QP查询表，也不将固定q估计码率作为BD-rate。

## 2027-01-01 · SIR-D6-89　Line89 预测与残差

Line89，重训练 Current 参考，LB_HIGH 7 片 32 帧、RA_HIGH C 4 片 33 帧，QP22/27/32/37，44 点齐、无补点。LB 的 Y/U/V/6∶1∶1 为 −2.77654/−2.76703/−2.77082/−2.77463%，RA 为 −1.96410/−1.95688/−1.94500/−1.96081%。固定决策写入、原生解码，未测全帧与原视频重搜索。[来源](results/atg_e10_mixed/sir_d6_89/README.md)

## 2027-01-01 · SIR-D6-88　预测块与时序代价

BVI-DVC 拟合 52 条、开发 20 条，LB 16 帧、RA 33 帧。两次只读采集各 1764 帧并核对对照重建。两批 460 点次和 180 点次类别计费为整数重放，不含新候选原生验证或 BD-rate。[来源](results/atg_e10_mixed/sir_d6_88/README.md)

## 2027-01-01 · SIR-D6-87　条件继续概率与分数传递

BVI-DVC 拟合 52 条、开发 20 条，LB 16 帧、RA 33 帧。共核对 19,404,201 条系数路径。两批各 660 点次含控制，整数重放，未新增 Y、U、V 或 6∶1∶1 BD-rate。[来源](results/atg_e10_mixed/sir_d6_87/README.md)

## 2027-01-01 · SIR-D6-86　直接符号与因果次序

BVI-DVC 十片源 52 条拟合，四片源 20 条开发。LB 16 帧、RA 33 帧。490 帧对照定位与重建，640 点次整数重放，次序批 100 点次及 20 点非因果名义对照。无新 BD-rate。[来源](results/atg_e10_mixed/sir_d6_86/README.md)

## 2027-01-01 · SIR-D6-85　校准共享与精度

BVI-DVC 10 个片源 52 条拟合，4 个片源 20 条开发。LB 16 帧、RA 33 帧，三批 1780 点次含对照。整数算术载荷，未新增主窗和原生结果。[来源](results/atg_e10_mixed/sir_d6_85/README.md)

## 2027-01-01 · SIR-D6-84　联合校准与稳态近似

BVI-DVC 10 个拟合片源 52 条、4 个开发片源 20 条。LB 16 帧、RA 33 帧。两批合计 900 点次整数算术载荷重放。未测原生、Y、U、V 或 6∶1∶1 BD-rate。[来源](results/atg_e10_mixed/sir_d6_84/README.md)

## 2027-01-01 · SIR-D6-83　慢速上下文写回

BVI-DVC 开发区各 10 条旧短流，LB 16 帧、RA 33 帧。两版各 490 帧原生重建，四个 QP22 点六版 312 次含预热。实际码量，未新增 Y、U、V 或 6∶1∶1 BD-rate。[来源](results/atg_e10_mixed/sir_d6_83/README.md)

## 2027-01-01 · SIR-D6-82　变换分量与空间摘要

72 条 BVI-DVC 旧流，1,764 帧。匹配 1,073,010 个变换分量。原 Core57 重建与输出核验，开发三批 560、460、240 项整数价格。未测新增算法视频重建、分量 BD-rate 和 CPU。[来源](results/atg_e10_mixed/sir_d6_82/README.md)

## 2027-01-01 · SIR-D6-81　幅值入口与后续判断

BVI-DVC 72 条轨迹，20 条开发短流。两版各 490 帧原生重建，四个 QP22 点 220 次计时含预热。各片 QP 不齐，无新增分量 BD-rate。[来源](results/atg_e10_mixed/sir_d6_81/README.md)

## 2027-01-01 · SIR-D6-80　单快历史原生重建与解码时间

BVI-DVC LB 10 条×16 帧、RA 10 条×33 帧。Fold80 和 Dry80 各 490 帧重建通过，向量实现复核同一批 490 帧。两批各 220 次计时含预热。各片 QP 不齐，不登记分量或完整 BD-rate。[来源](results/atg_e10_mixed/sir_d6_80/README.md)

## 2027-01-01 · SIR-D6-79　读写共享及条件转移

52 条 BVI-DVC 拟合旧流，20 条异源开发旧流。680 加 560 次载荷，后者含 20 个重复对照，61 个不同算法方案。无新增原生解码时间或分量 BD-rate。[来源](results/atg_e10_mixed/sir_d6_79/README.md)

## 2027-01-01 · SIR-D6-78　单快历史与方向表

BVI-DVC 旧流 20 条，开发整数重放 680 项，独立模块 160 项，各版复核 490 帧、26,065,082 个算术事件。未测新候选视频重建、分量 BD-rate 或原生时间。[来源](results/atg_e10_mixed/sir_d6_78/README.md)

## 2027-01-01 · SIR-D6-77　共同校准状态

BVI-DVC 52 条拟合，20 条开发。600 条独立反馈整数载荷和 520 项直接比较。没有新增原生解码时间及分量 BD-rate。[来源](results/atg_e10_mixed/sir_d6_77/README.md)

## 2027-01-01 · SIR-D6-76　分歧与共同误差写回

BVI-DVC 旧流 20 条、490 帧。固定前缀 1,400 项，独立更新 640 项。只读原参考码流重建核验。无新候选计时及分量 BD-rate。[来源](results/atg_e10_mixed/sir_d6_76/README.md)

## 2027-01-01 · SIR-D6-75　配对与分歧

BVI-DVC 20 条开发流，共 490 帧、160 对相同位置，49 对实际 QP 也相同。分歧试验 540 条固定路径价格。无新增原生计时或分量 BD-rate。[来源](results/atg_e10_mixed/sir_d6_75/README.md)

## 2027-01-01 · SIR-D6-74　分开融合即时项与慢校准

BVI-DVC 固定路径开发 20 条，490 帧，420 项价格与两轮 9,310 及 8,330 条逐帧记录。未测新候选原生计时及分量 BD-rate。[来源](results/atg_e10_mixed/sir_d6_74/README.md)

## 2027-01-01 · SIR-D6-73　互补门控与九档移位

BVI-DVC 旧流 1,764 帧、77,817,883 个事件。LB 16 帧、RA 33 帧。1,000 项整数载荷，1,600 项直接比较。未测新候选原生 CPU 时间和 BD-rate。[来源](results/atg_e10_mixed/sir_d6_73/README.md)

## 2027-01-01 · SIR-D6-72　有理函数基与路径终点滤波

BVI-DVC 历史 LB 16 帧、RA 33 帧。52,232,516 次常规路径终点，1,380 项载荷、1,160 项直接比较，120 项旧对照核对一致。未测新候选的原生解码时间及 BD-rate。[来源](results/atg_e10_mixed/sir_d6_72/README.md)

## 2027-01-01 · SIR-D6-71　受限码本与融合算术

BVI-DVC 旧 LB 16 帧、RA 33 帧，52 条拟合、20 条开发，含重复基准共 840 项重放。无候选原生计时或新 BD-rate。[来源](results/atg_e10_mixed/sir_d6_71/README.md)

## 2027-01-01 · SIR-D6-70　轻状态条件读出

BVI-DVC 旧 LB 16 帧、RA 33 帧。53 个版本共 1,060 项载荷、980 项直接比较、48 项独立复核。无新候选原生时间或 Y/U/V、6∶1∶1 BD-rate。[来源](results/atg_e10_mixed/sir_d6_70/README.md)

## 2027-01-01 · SIR-D6-69　终点读出与低秩恢复

BVI-DVC LB 16 帧、RA 33 帧。训练 52 条和开发 20 条。1,380 项载荷记录、420 项前轮控制。无新增候选原生计时、Y/U/V 或 6∶1∶1 BD-rate。[来源](results/atg_e10_mixed/sir_d6_69/README.md)

## 2027-01-01 · SIR-D6-68　间隔端点与历史恢复

BVI-DVC 旧流 LB 16 帧、RA 33 帧，复核 1,764 帧、71,154,594 项常规判断。开发端 17 种机制乘 3 个掩码乘 20 条流，共 1,020 项载荷，180 个原对照完全复现。无新增候选原生计时或 BD-rate。[来源](results/atg_e10_mixed/sir_d6_68/README.md)

## 2027-01-01 · SIR-D6-67　调用预算与实际省算对照

BVI-DVC 历史 LB 16 帧、RA 33 帧。71,154,594 项判断统计，700 项逐次载荷与 640 项路径对照。旧流复核 490 帧。无新候选原生 BD-rate、独立时间或正式全帧测试。[来源](results/atg_e10_mixed/sir_d6_67/README.md)

## 2027-01-01 · SIR-D6-66　分组共享选择

BVI-DVC 历史 LB 16 帧、RA 33 帧，120 项模型、2,400 项名义比较、740 项载荷重放。未新增候选原生视频、计时或 Y/U/V、6∶1∶1 BD-rate。[来源](results/atg_e10_mixed/sir_d6_66/README.md)

## 2027-01-01 · SIR-D6-65　显式选择和后验混合

沿用 BVI-DVC 历史流，LB 16 帧、RA 33 帧。2,240 项名义组合、1,360 项重放载荷含重复对照、140 项索引费用。没有新增原生视频候选、计时和 Y/U/V、6∶1∶1 BD-rate。[来源](results/atg_e10_mixed/sir_d6_65/README.md)

## 2027-01-01 · SIR-D6-64　读出方向与误差写回

BVI-DVC 52 条拟合材料和 20 条旧流开发，LB 16 帧、RA 33 帧。复核 21,333,076 项常规判断的算术位置，620 项整数载荷对照含重复核对。无新增原生候选或 Y/U/V 与 6∶1∶1 BD-rate。[来源](results/atg_e10_mixed/sir_d6_64/README.md)

## 2027-01-01 · SIR-D6-63　相邻幅值和显著性换序

历史 BVI-DVC 72 条，LB 16 帧、RA 33 帧，11,383,337 对。开发区 18 组主对照与 15 组分支近似共 660 项逐流载荷，另核对 80 项算术读回。未生成新候选原生视频和 Y/U/V、6∶1∶1 BD-rate。[来源](results/atg_e10_mixed/sir_d6_63/README.md)

## 2027-01-01 · SIR-D6-62　历史交叉更新

历史 BVI-DVC 72 条，LB 16 帧、RA 33 帧，1,764 帧及 71,154,594 个常规判断。开发区基准和 13 个矩阵共 280 项整数载荷。无新增候选原生或 Y/U/V、6∶1∶1 BD-rate。[来源](results/atg_e10_mixed/sir_d6_62/README.md)

## 2027-01-01 · SIR-D6-61　直接符号的行列证据

历史 BVI-DVC 72 条，LB 16 帧、RA 33 帧。4,229,768 个直接符号。25 组候选各 20 个开发点，共 500 项载荷对照。无新增原生候选或 Y/U/V 与 6∶1∶1 BD-rate。[来源](results/atg_e10_mixed/sir_d6_61/README.md)

## 2027-01-01 · SIR-D6-60　同 TU 的跨分量可恢复信息

历史 BVI-DVC 72 条，LB 16 帧、RA 33 帧。原生观察 1,764 帧、52,302,751 项。34 种固定决策候选各 20 点共 680 项载荷对照。没有新增 Y/U/V 或 6∶1∶1 BD-rate。[来源](results/atg_e10_mixed/sir_d6_60/README.md)

## 2027-01-01 · SIR-D6-59　路径与历史摘要计价

BVI-DVC 72 条，LB 16 帧、RA 33 帧。71,154,594 个常规判断，20 点 1,320 项开发重放。整数算术载荷，未新增主窗、原生测速或 Y/U/V 和 6∶1∶1 BD-rate。[来源](results/atg_e10_mixed/sir_d6_59/README.md)

## 2027-01-01 · SIR-D6-58　Core57 既有表响应与叶子约束

BVI-DVC 72 条，71,154,594 次常规判断。20 条开发流原生比对，共 490 帧。固定语法下 1,480 个整数算术载荷对照。无新 CTC、耗时或正式全帧，Y/U/V 和 6∶1∶1 BD-rate 不适用。[来源](results/atg_e10_mixed/sir_d6_58/README.md)

## 2027-01-01 · SIR-D6-57　Core57 原生短窗和同核解码对照

Core57，固定决策 BVI-DVC 20 + 35 条，CTC 44 点，2,746 帧通过。LB 32 帧，RA 33 帧，QP 22、27、32、37，按片等权。相对重训练 Current 的 Y/U/V/6∶1∶1 为 LB7 -2.70705%/-2.69747%/-2.70128%/-2.70513%，LBC -2.38639%/-2.36478%/-2.37635%/-2.38243%，LBE -3.13459%/-3.14105%/-3.13453%/-3.13539%，RAC -1.89382%/-1.88673%/-1.87504%/-1.89058%。未做全帧测试，未测 EncoderApp。[来源](results/atg_e10_mixed/sir_d6_57/README.md)

## 2026-12-31 · SIR-D6-56　分量级混合与显式选择价格

历史 BVI-DVC，LB 16 帧、RA 33 帧。1,071,140 个变换分量、38,326,279 个系数判断，20 个开发点的 280 个对照。整数算术载荷，未新增主窗、计时或 BD-rate。[来源](results/atg_e10_mixed/sir_d6_56/README.md)

## 2026-12-31 · SIR-D6-55　系数排列、距离与整数共享

历史 BVI-DVC，LB 16 帧、RA 33 帧。核对 1,764 张图像、213,784,368 个邻域位置。开发区 85 种离线变化各 20 点。算术载荷，未新增主窗、计时或 BD-rate。[来源](results/atg_e10_mixed/sir_d6_55/README.md)

## 2026-12-31 · SIR-D6-54　后继概率与矩阵求解

历史 BVI-DVC，LB 16 帧、RA 33 帧。72 条原流 71,154,594 个常规判断，20 条开发流 2,620 项替换对照。整数算术载荷，未重新编码或测时，Y/U/V 和 6∶1∶1 BD-rate 不适用。[来源](results/atg_e10_mixed/sir_d6_54/README.md)

## 2026-12-31 · SIR-D6-53　有限位宽与条件恢复

历史 BVI-DVC 36 对，LB 16 帧、RA 33 帧。16 种配对、13 种量化各 20 点共 580 项，含读出和自更新对照。固定路径整数载荷，Y/U/V 与 6∶1∶1 BD-rate 不适用，未新增主窗和解码计时。[来源](results/atg_e10_mixed/sir_d6_53/README.md)

## 2026-12-31 · SIR-D6-52　共享驱动、坐标选择与条件状态恢复

BVI-DVC 36 对，LB 16 帧、RA 33 帧。72 流 71,154,594 个常规判断和 964,076 个交集样本核对。开发区 1,160 条读出和 340 条状态恢复结果为整数载荷。没有新主窗、完整编解码或时间结果，Y/U/V 和 6∶1∶1 BD-rate 不适用。[来源](results/atg_e10_mixed/sir_d6_52/README.md)

## 2026-12-31 · SIR-D6-51　宽模型归因、条件路径及写回替换

BVI-DVC 36 对，LB 16 帧、RA 33 帧。52 条拟合、20 条开发，共 71,154,594 个常规判断。开发区完成 660 个多分量读出和 1,280 个系数路径替换，均为整数载荷。无新视频编码、CTC 数据或计时，Y/U/V 及 6∶1∶1 BD-rate 不适用。[来源](results/atg_e10_mixed/sir_d6_51/README.md)

## 2026-12-31 · SIR-D6-50　有限段权重、整数重放与方向代价

BVI-DVC LB 16 帧、RA 33 帧共 36 对。原行摘要与费用核对 72 条流、1,764 帧、71,154,594 个常规判断。开发区 2,560 个联合费用和 120 个整数载荷。无新视频编码和 CTC 测试，Y/U/V 及 6∶1∶1 BD-rate 不适用。[来源](results/atg_e10_mixed/sir_d6_50/README.md)

## 2026-12-31 · SIR-D6-49　Exact49 整数映射、完整文件与六点复测

Exact49，0xD7A4。原始重训练 Current 为参考。LB_HIGH C/E 七片各 32 帧、RA_HIGH C 四片各 33 帧，QP 22、27、32、37。共 44 点 1,424 帧，与 Residue48 文件一致。两组 BVI 共 55 条 1,322 帧也一致。未测试完整编码决策或正式全帧。

|实现|范围|Y%|U%|V%|6∶1∶1%|
|---|---:|---:|---:|---:|---:|
|Exact49|LB7|−2.78232|−2.77366|−2.77689|−2.78056|
|Exact49|LBC|−2.47620|−2.45628|−2.46690|−2.47254|
|Exact49|LBE|−3.19049|−3.19684|−3.19022|−3.19125|
|Exact49|RAC|−1.98266|−1.97660|−1.96587|−1.97980|

[来源](results/atg_e10_mixed/sir_d6_49/README.md)

## 2026-12-31 · SIR-D6-48　Residue48 主窗曲线与条件符号计价

Residue48，0xD7A4。BVI-DVC 历史流 52 拟合、20 开发、35 复核。主窗 LB_HIGH C/E 七片 32 帧、RA_HIGH 四片 C 33 帧，QP 22、27、32、37。原始重训练 Current 与候选各 44 点逐帧一致，固定决策，未测重新决策和正式全帧。

|实现|范围|Y%|U%|V%|6∶1∶1%|
|---|---:|---:|---:|---:|---:|
|Residue48|LB7|−2.78232|−2.77366|−2.77689|−2.78056|
|Residue48|LBC|−2.47620|−2.45628|−2.46690|−2.47254|
|Residue48|LBE|−3.19049|−3.19684|−3.19022|−3.19125|
|Residue48|RAC|−1.98266|−1.97660|−1.96587|−1.97980|

[来源](results/atg_e10_mixed/sir_d6_48/README.md)

## 2026-12-31 · SIR-D6-47　Margin47 冻结版本、原生字节与计时

BVI-DVC 72 条旧流只读采集，1,764 帧。LB 16 帧、RA 33 帧。同源配对开发 20 条 490 帧，历史复核 35 条 832 帧。全部 Current 字节复原及候选逐帧哈希一致。六个开发点共 126 次解码计时含预热。未作 CTC 或四点 BD-rate 结论，Y/U/V 及 6∶1∶1 BD-rate 不适用。[来源](results/atg_e10_mixed/sir_d6_47/README.md)

## 2026-12-31 · SIR-D6-46　非可分变换索引顺序与名义费用

复用 36 对 BVI-DVC 历史短流，LB 16 帧、RA 33 帧。开发组 209,440 个索引，68,317 个可检查末位，完成两组分解各四档诊断。仅名义费用，Y/U/V 及 6∶1∶1 BD-rate 不适用。[来源](results/atg_e10_mixed/sir_d6_46/README.md)

## 2026-12-31 · SIR-D6-45　基础状态重建与整数载荷

36 对 BVI-DVC 旧流，LB 16 帧、RA 33 帧，72 条只读观察、1,764 帧哈希一致。开发 20 点重放 28 项单列和 39 项联合策略。无新 CTC 实验，Y/U/V 及 6∶1∶1 BD-rate 不适用。[来源](results/atg_e10_mixed/sir_d6_45/README.md)

## 2026-12-31 · SIR-D6-44　Lift44 固定决策短窗确认及单点对照

原始重训练 Current，LB_HIGH 七片 32 帧和 RA_HIGH 同名四片 33 帧，QP 22、27、32、37。先行冻结的 Lift44 经 BVI 验证后按独立记录对原窗口确认。44/44 点全部通过，1,424 帧重建一致，无补点。固定决策，未测正式全帧。[各点](results/atg_e10_mixed/sir_d6_44/ctc.csv) · [四点](results/atg_e10_mixed/sir_d6_44/bd.csv) · [时间](results/atg_e10_mixed/sir_d6_44/aggregate.csv)

|实现|范围|Y %|U %|V %|6∶1∶1 %|
|---|---:|---:|---:|---:|---:|
|Lift44|LB7|−2.74347|−2.73431|−2.73735|−2.74156|
|Lift44|LBC|−2.44425|−2.42362|−2.43447|−2.44045|
|Lift44|LBE|−3.14243|−3.14857|−3.14118|−3.14304|
|Lift44|RAC|−1.94397|−1.93729|−1.92526|−1.94080|

[来源](results/atg_e10_mixed/sir_d6_44/README.md)

## 2026-12-31 · SIR-D6-43　Link42 同码流的独立实现与计时

原版本 SIR-D6-42 Link42，重训练 Current 参考。LB_HIGH 32 帧 C/E 七片，RA_HIGH 33 帧 C 四片，QP 22、27、32、37。44/44 点文件字节等同，1,424 帧重建通过。以下复用第 42 轮实测曲线，未重复计为新收益，未做正式全帧。[逐片](results/atg_e10_mixed/sir_d6_43/bd.csv) · [逐点](results/atg_e10_mixed/sir_d6_43/ctc.csv) · [计时](results/atg_e10_mixed/sir_d6_43/aggregate.csv)

|实现|范围|Y %|U %|V %|6∶1∶1 %|
|---|---:|---:|---:|---:|---:|
|Exact43|LB7|−2.73629|−2.72774|−2.73020|−2.73446|
|Exact43|LBC|−2.43511|−2.41543|−2.42556|−2.43146|
|Exact43|LBE|−3.13786|−3.14415|−3.13638|−3.13846|
|Exact43|RAC|−1.93179|−1.92580|−1.91430|−1.92885|

[来源](results/atg_e10_mixed/sir_d6_43/README.md)

## 2026-12-31 · SIR-D6-42　Link42 固定决策短窗与同核耗时

参考为重训练 Current。LB_HIGH C/E 七片各 32 帧，RA_HIGH 同名 C 四片各 33 帧，QP 22、27、32、37。固定决策 44/44，1,424 帧独立原生解码哈希通过，无补点，未测正式全帧。[逐片](results/atg_e10_mixed/sir_d6_42/bd.csv) · [各 QP](results/atg_e10_mixed/sir_d6_42/ctc.csv) · [完整四点](results/atg_e10_mixed/sir_d6_42/bd_summary.csv)

|方法|范围|Y %|U %|V %|6∶1∶1 %|
|---|---:|---:|---:|---:|---:|
|Link42|LB7|−2.73629|−2.72774|−2.73020|−2.73446|
|Link42|LBC|−2.43511|−2.41543|−2.42556|−2.43146|
|Link42|LBE|−3.13786|−3.14415|−3.13638|−3.13846|
|Link42|RAC|−1.93179|−1.92580|−1.91430|−1.92885|

[来源](results/atg_e10_mixed/sir_d6_42/README.md)

## 2026-12-31 · SIR-D6-41　BVI 配对与跨块信息重放

36 对 BVI-DVC 同源历史 Current，LB 16 帧、RA 33 帧。72 条教师观察、1,764 帧通过，20 个开发点完成 11 种节点路由、20 组空间对照和 30 种联合读出的整数载荷重放。无本轮新 CTC 数据，Y/U/V 和 6∶1∶1 BD-rate 不适用。[来源](results/atg_e10_mixed/sir_d6_41/README.md)

## 2026-12-31 · SIR-D6-40　BVI 后继状态与整数权值

既有 BVI-DVC 36 对，LB 16 帧、RA 33 帧，开发点各 10。六种机制、两套量化训练安排已逐点重放。原始 Cover37 每个常规行均复现，压紧模型独立读入全部一致。无新增 Y/U/V、6∶1∶1 BD-rate 和正式编码数据。[来源](results/atg_e10_mixed/sir_d6_40/README.md)

## 2026-12-31 · SIR-D6-39　BVI 语法与系数路径离线验证

BVI-DVC 36 对既有 Current 流，LB 16 帧、RA 33 帧，共 1,764 帧。只读解码 72/72，开发组的 8 版系数载荷各 20/20。未开展 CTC、全帧、候选原生计时，Y/U/V 与 6∶1∶1 BD-rate 不适用。[来源](results/atg_e10_mixed/sir_d6_39/README.md)

## 2026-12-31 · SIR-D6-38　BVI 配对历史与整数载荷

按片源分区的 BVI-DVC 36 对，LB 16 帧、RA 33 帧。20 个开发点均完成固定决策常规位分析和 15 项整数载荷重放。无新 CTC 试验，Y/U/V 及 6∶1∶1 BD-rate 不适用。[来源](results/atg_e10_mixed/sir_d6_38/README.md)

## 2026-12-31 · SIR-D6-37　固定决策短窗

重训练 Current 参考。LB_HIGH C/E 七片各 32 帧、RA_HIGH 同名 C 四片各 33 帧。QP 22、27、32、37。Cover37 与 Tree37 各 44/44，逐帧哈希全部通过。无补点，无新视频重编码，未测正式全帧。[来源](results/atg_e10_mixed/sir_d6_37/catalog.csv) · [原始点](results/atg_e10_mixed/sir_d6_37/ctc.csv) · [逐片曲线](results/atg_e10_mixed/sir_d6_37/bd.csv) · [按类别](results/atg_e10_mixed/sir_d6_37/bd_summary.csv) · [单 QP](results/atg_e10_mixed/sir_d6_37/qp.csv)

|方法|范围|Y %|U %|V %|6∶1∶1 %|
|---|---:|---:|---:|---:|---:|
|Cover37|LB7|−2.64522|−2.63682|−2.63939|−2.64344|
|Cover37|LBC|−2.37096|−2.35151|−2.36114|−2.36730|
|Cover37|LBE|−3.01090|−3.01722|−3.01040|−3.01163|
|Tree37|LB7|−2.64917|−2.64085|−2.64347|−2.64742|
|Tree37|LBC|−2.37597|−2.35666|−2.36625|−2.37234|
|Tree37|LBE|−3.01344|−3.01977|−3.01309|−3.01419|
|Cover37|RAC|−1.85538|−1.84907|−1.83773|−1.85238|
|Tree37|RAC|−1.86276|−1.85647|−1.84519|−1.85978|

## 2026-12-31 · SIR-D6-36　固定决策短窗

重训练 Current 为统一参考。LB_HIGH C/E 七片各 32 帧，RA_HIGH 同名 C 四片各 33 帧，QP 22、27、32、37。Band、Shift 各 44/44，逐帧哈希通过。无补点、原图重编码或全帧结果。[身份](results/atg_e10_mixed/sir_d6_36/catalog.csv) · [逐点](results/atg_e10_mixed/sir_d6_36/ctc.csv) · [逐片](results/atg_e10_mixed/sir_d6_36/bd.csv) · [汇总](results/atg_e10_mixed/sir_d6_36/bd_summary.csv) · [逐 QP](results/atg_e10_mixed/sir_d6_36/qp.csv)

|实现|范围|Y %|U %|V %|6∶1∶1 %|
|---|---:|---:|---:|---:|---:|
|Band|LB7|−2.57822|−2.56995|−2.57260|−2.57649|
|Band|LBC|−2.31363|−2.29456|−2.30375|−2.31001|
|Band|LBE|−2.93101|−2.93715|−2.93106|−2.93179|
|Shift|LB7|−2.57796|−2.56972|−2.57236|−2.57623|
|Shift|LBC|−2.31364|−2.29464|−2.30380|−2.31003|
|Shift|LBE|−2.93039|−2.93649|−2.93043|−2.93116|
|Band|RAC|−1.79944|−1.79247|−1.78054|−1.79621|
|Shift|RAC|−1.79902|−1.79204|−1.78011|−1.79578|

## 2026-12-30 · SIR-D6-35　系数路径短窗结果

相对重训练 Current。LB_HIGH 七片 C/E 各 32 帧、RA_HIGH 同名四片 C 各 33 帧，QP 22、27、32、37。固定编码决策，整数算术写入和独立原生解码，三版各 44 点，合计 4,272 帧次哈希一致。无补点。另有 BVI 预检和历史复核 8、35 流，共 3,084 帧次。无 BVI 四点 BD-rate 和正式全帧结果。

|曲线|范围|Y %|U %|V %|6∶1∶1 %|
|---|---|---|---|---|---|
|Pool35|LB7|-2.54277|-2.53323|-2.53673|-2.54083|
|End35|LB7|-2.52510|-2.51545|-2.51890|-2.52312|
|Line35|LB7|-2.52723|-2.51757|-2.52107|-2.52525|
|Pool35|RAC|-1.75509|-1.74690|-1.73413|-1.75145|
|End35|RAC|-1.74350|-1.73534|-1.72244|-1.73985|
|Line35|RAC|-1.74403|-1.73591|-1.72283|-1.74037|

[身份](results/atg_e10_mixed/sir_d6_35/catalog.csv) · [逐点码量及 PSNR](results/atg_e10_mixed/sir_d6_35/ctc.csv) · [逐片](results/atg_e10_mixed/sir_d6_35/bd.csv) · [逐 QP](results/atg_e10_mixed/sir_d6_35/qp.csv) · [复核](results/atg_e10_mixed/sir_d6_35/native_check.csv)

## 2026-12-30 · SIR-D6-34　相对坐标四点结果

相对重训练 Current。LB_HIGH 七片 C/E 各 32 帧，RA_HIGH 四片 C 各 33 帧，QP 22、27、32、37。固定原始决策，实际整数码流写入和独立原生解码。三个候选各 44 点，4,272 帧次 MD5 一致。无补点，无正式全帧数据。BVI 预检和历史复核各 8、35 流，另计 3,084 帧次核验，未计算 BVI BD-rate。

|曲线|范围|Y %|U %|V %|6∶1∶1 %|
|---|---|---|---|---|---|
|Refit34|LB7|-2.52450|-2.51486|-2.51839|-2.52253|
|Radius34|LB7|-2.53870|-2.52918|-2.53270|-2.53676|
|Offset34|LB7|-2.53300|-2.52363|-2.52694|-2.53107|
|Refit34|RAC|-1.72980|-1.72168|-1.70902|-1.72619|
|Radius34|RAC|-1.74994|-1.74175|-1.72879|-1.74627|
|Offset34|RAC|-1.74142|-1.73322|-1.72029|-1.73775|

[身份](results/atg_e10_mixed/sir_d6_34/catalog.csv) · [计费和 PSNR](results/atg_e10_mixed/sir_d6_34/ctc.csv) · [逐序列](results/atg_e10_mixed/sir_d6_34/bd.csv) · [逐 QP](results/atg_e10_mixed/sir_d6_34/qp.csv) · [独立复核](results/atg_e10_mixed/sir_d6_34/native_check.csv)

## 2026-12-30 · SIR-D6-33　D6-30 原流复核

相对重训练 Current。复用 D6-30 固定路径重放曲线。LB_HIGH C/E 七片各 32 帧、RA_HIGH 四片 C 各 33 帧，QP 22、27、32、37。SmallSlim30、SmallByte30、SmallOpen30 分别对应同名原模型，44 点各自重建一致，合计 4,272 帧次。无补点，无新增编码曲线，无全帧结果。

|曲线|范围|Y %|U %|V %|6∶1∶1 %|
|---|---|---|---|---|---|
|567|LB7|-1.97024|-1.96018|-1.96362|-1.96816|
|Slim30|LB7|-2.52322|-2.51346|-2.51708|-2.52123|
|Byte30|LB7|-2.52639|-2.51661|-2.52028|-2.52440|
|Open30|LB7|-2.53947|-2.53002|-2.53345|-2.53754|
|567|RAC|-1.16033|-1.15461|-1.14442|-1.15763|
|Slim30|RAC|-1.72502|-1.71678|-1.70388|-1.72135|
|Byte30|RAC|-1.73381|-1.72564|-1.71282|-1.73016|
|Open30|RAC|-1.73151|-1.72347|-1.71040|-1.72787|

[版本和范围](results/atg_e10_mixed/sir_d6_33/catalog.csv) · [逐点](results/atg_e10_mixed/sir_d6_33/source.csv) · [逐序列](results/atg_e10_mixed/sir_d6_33/bd.csv) · [逐 QP](results/atg_e10_mixed/sir_d6_33/qp.csv) · [校验](results/atg_e10_mixed/sir_d6_33/native.csv)

## 2026-12-30 · SIR-D6-32　初始权值和同步更新复核

Warm32、Few32、Rare32。固定决策，重训练 Current 及 Slim30 对照。8 条开发流、35 条历史复核流，三版各 43 点，合计 3,084 帧次重建一致。Y / U / V / 6∶1∶1 BD-rate 未测。无补点，无新增 CTC。

[程序](results/atg_e10_mixed/sir_d6_32/cards.csv) · [开发](results/atg_e10_mixed/sir_d6_32/native_select.csv) · [复核](results/atg_e10_mixed/sir_d6_32/native_check.csv) · [实际码量](results/atg_e10_mixed/sir_d6_32/fee_check.csv)

## 2026-12-30 · SIR-D6-31　BVI-DVC 在线更新复核

Tiny31、Pair31、Quad31。固定决策，重训练 Current 参考。25 条开发流、35 条历史复核流，三版各 60 点，4,257 帧次重建一致。仅记录逐点实际码量与校验，Y / U / V / 6∶1∶1 BD-rate 未测。无补点，无 CTC。

[版本](results/atg_e10_mixed/sir_d6_31/cards.csv) · [开发](results/atg_e10_mixed/sir_d6_31/select_actual.csv) · [复核](results/atg_e10_mixed/sir_d6_31/check_actual.csv) · [分点](results/atg_e10_mixed/sir_d6_31/check_fee_points.csv)

## 2026-12-30 · SIR-D6-30 冻结短窗

重训练 Current 参考，固定决策整数写入、原生解码，QP 22、27、32、37。复用 1,628 个同窗参考点，三版各 44 点，4,272 帧次逐帧重建相同，无补点。单位为 %，按 Y / U / V / 6∶1∶1 列出。

|候选|LB_HIGH 七片 32 帧|RA_HIGH 四片 C 33 帧|
|---|---|---|
|Slim30|−2.52322 / −2.51346 / −2.51708 / −2.52123|−1.72502 / −1.71678 / −1.70388 / −1.72135|
|Byte30|−2.52639 / −2.51661 / −2.52028 / −2.52440|−1.73381 / −1.72564 / −1.71282 / −1.73016|
|Open30|−2.53947 / −2.53002 / −2.53345 / −2.53754|−1.73151 / −1.72347 / −1.71040 / −1.72787|

[版本](results/atg_e10_mixed/sir_d6_30/catalog.csv) · [逐点](results/atg_e10_mixed/sir_d6_30/ctc.csv) · [逐片](results/atg_e10_mixed/sir_d6_30/bd.csv) · [逐 QP](results/atg_e10_mixed/sir_d6_30/qp.csv) · [校验](results/atg_e10_mixed/sir_d6_30/checks.csv)

## 2026-12-30 · SIR-D6-29 冻结短窗

重训练 Current 参考，固定决策整数写入、原生解码，QP 22、27、32、37。复用 1,496 个同窗参考点，三版各 44 点，4,272 帧次逐帧重建相同，无补点。单位为 %，按 Y / U / V / 6∶1∶1 列出。

|候选|LB_HIGH 七片 32 帧|RA_HIGH 四片 C 33 帧|
|---|---|---|
|Lean29|−2.41491 / −2.40535 / −2.40913 / −2.41299|−1.63631 / −1.62815 / −1.61573 / −1.63272|
|Core29|−2.42940 / −2.41998 / −2.42367 / −2.42751|−1.64548 / −1.63747 / −1.62522 / −1.64195|
|Duo29|−2.45367 / −2.44438 / −2.44798 / −2.45180|−1.66855 / −1.66084 / −1.64895 / −1.66514|

[版本](results/atg_e10_mixed/sir_d6_29/catalog.csv) · [逐点](results/atg_e10_mixed/sir_d6_29/ctc.csv) · [逐片](results/atg_e10_mixed/sir_d6_29/bd.csv) · [逐 QP](results/atg_e10_mixed/sir_d6_29/qp.csv) · [校验](results/atg_e10_mixed/sir_d6_29/checks.csv)

## 2026-12-30 · SIR-D6-28 冻结短窗

重训练 Current 参考，固定决策整数重放、R2 原生解码，QP 22、27、32、37。复用 1,320 个参考点，四版各 44 点，5,696 帧次逐帧重建相同，无补点。单位为 %，按 Y / U / V / 6∶1∶1 列出。

|候选|LB_HIGH 七片 32 帧|RA_HIGH 四片 C 33 帧|
|---|---|---|
|Fork28|−2.45735 / −2.44777 / −2.45071 / −2.45532|−1.59879 / −1.59035 / −1.57808 / −1.59514|
|Wide28|−2.42628 / −2.41652 / −2.41976 / −2.42424|−1.58701 / −1.57851 / −1.56621 / −1.58335|
|Line28|−2.35663 / −2.34695 / −2.35034 / −2.35463|−1.52716 / −1.51859 / −1.50608 / −1.52345|
|Lite28|−2.33159 / −2.32185 / −2.32529 / −2.32959|−1.50107 / −1.49243 / −1.48019 / −1.49738|

[版本](results/atg_e10_mixed/sir_d6_28/catalog.csv) · [逐点](results/atg_e10_mixed/sir_d6_28/ctc.csv) · [逐片](results/atg_e10_mixed/sir_d6_28/bd.csv) · [逐 QP](results/atg_e10_mixed/sir_d6_28/qp.csv) · [校验](results/atg_e10_mixed/sir_d6_28/checks.csv)

## 2026-12-30 · SIR-D6-27 冻结短窗

重训练 Current 参考，固定决策整数重放，QP 22、27、32、37。复用 1,144 个参考点，四版各 44 点，5,696 帧次全部完成原生解码一致性核验，无补点。单位为 %，按 Y / U / V / 6∶1∶1 列出。

|候选|LB_HIGH 七片 32 帧|RA_HIGH 四片 C 33 帧|
|---|---|---|
|Twin27|−3.00320 / −2.99470 / −2.99723 / −3.00139|−2.06731 / −2.06187 / −2.05210 / −2.06472|
|Cell27|−2.99556 / −2.98702 / −2.98951 / −2.99374|−2.06012 / −2.05465 / −2.04492 / −2.05754|
|Joint27|−3.01158 / −3.00310 / −3.00566 / −3.00978|−2.07486 / −2.06925 / −2.05917 / −2.07220|
|Pair27|−3.00694 / −2.99836 / −3.00086 / −3.00511|−2.06893 / −2.06331 / −2.05331 / −2.06628|

[版本](results/atg_e10_mixed/sir_d6_27/catalog.csv) · [逐点](results/atg_e10_mixed/sir_d6_27/ctc.csv) · [逐片](results/atg_e10_mixed/sir_d6_27/bd.csv) · [逐 QP](results/atg_e10_mixed/sir_d6_27/qp.csv) · [校验](results/atg_e10_mixed/sir_d6_27/checks.csv)

## 2026-12-30 · SIR-D6-26 冻结短窗

重训练 Current 参考，固定决策整数重放，QP 22、27、32、37。复用 968 个参考点，四版各 44 点，5,696 帧次全部完成原生解码一致性核验，无补点。单位为 %，按 Y / U / V / 6∶1∶1 列出。

|候选|LB_HIGH 七片 32 帧|RA_HIGH 四片 C 33 帧|
|---|---|---|
|Byte26|−3.01234 / −3.00420 / −3.00656 / −3.01060|−2.06950 / −2.06396 / −2.05425 / −2.06690|
|Wide26|−3.03503 / −3.02656 / −3.02906 / −3.03323|−2.09135 / −2.08592 / −2.07615 / −2.08877|
|Mid26|−3.02596 / −3.01776 / −3.02010 / −3.02420|−2.08259 / −2.07710 / −2.06738 / −2.08000|
|Slim26|−3.00933 / −3.00126 / −3.00373 / −3.00762|−2.07403 / −2.06847 / −2.05831 / −2.07137|

[版本](results/atg_e10_mixed/sir_d6_26/catalog.csv) · [逐点](results/atg_e10_mixed/sir_d6_26/ctc.csv) · [逐片](results/atg_e10_mixed/sir_d6_26/bd.csv) · [逐 QP](results/atg_e10_mixed/sir_d6_26/qp.csv) · [校验](results/atg_e10_mixed/sir_d6_26/checks.csv)

## 2026-12-30 · SIR-D6-25 冻结短窗

重训练 Current 参考，固定决策整数重放，QP 22、27、32、37。复用 792 个参考点，四版各 44 点，5,696 帧次全部完成原生解码一致性核验，无补点。单位为 %，按 Y / U / V / 6∶1∶1 列出。

|候选|LB_HIGH 七片 32 帧|RA_HIGH 四片 C 33 帧|
|---|---|---|
|Keep25|−3.04936 / −3.04102 / −3.04340 / −3.04757|−2.10151 / −2.09583 / −2.08616 / −2.09888|
|Entry25|−3.03898 / −3.03047 / −3.03287 / −3.03715|−2.08980 / −2.08417 / −2.07427 / −2.08716|
|Side25|−3.04973 / −3.04130 / −3.04366 / −3.04791|−2.10218 / −2.09661 / −2.08691 / −2.09958|
|Path25|−3.05256 / −3.04414 / −3.04655 / −3.05076|−2.10448 / −2.09886 / −2.08935 / −2.10189|

[版本](results/atg_e10_mixed/sir_d6_25/catalog.csv) · [逐点](results/atg_e10_mixed/sir_d6_25/ctc.csv) · [逐片](results/atg_e10_mixed/sir_d6_25/bd.csv) · [逐 QP](results/atg_e10_mixed/sir_d6_25/qp.csv) · [校验](results/atg_e10_mixed/sir_d6_25/checks.csv)

## 2026-12-30 · SIR-D6-24 冻结短窗

重训练 Current 参考，固定决策整数重放，QP 22、27、32、37。复用 616 个参考点，新四版 176 个点。R1、R2 分别核验同一批 5,696 帧，无补点。单位为 %，按 Y / U / V / 6∶1∶1 排列。

|候选|LB_HIGH 七片 32 帧|RA_HIGH 四片 C 33 帧|
|---|---|---|
|Axis24|−3.04818 / −3.03982 / −3.04230 / −3.04640|−2.10086 / −2.09517 / −2.08550 / −2.09823|
|Fold24|−3.03986 / −3.03144 / −3.03394 / −3.03807|−2.09880 / −2.09328 / −2.08354 / −2.09620|
|Band24|−3.04789 / −3.03960 / −3.04191 / −3.04610|−2.09977 / −2.09428 / −2.08480 / −2.09721|
|Joint24|−3.05115 / −3.04281 / −3.04515 / −3.04936|−2.10371 / −2.09808 / −2.08845 / −2.10110|

[版本](results/atg_e10_mixed/sir_d6_24/catalog.csv) · [R2](results/atg_e10_mixed/sir_d6_24/ready.csv) · [逐点](results/atg_e10_mixed/sir_d6_24/ctc.csv) · [逐片](results/atg_e10_mixed/sir_d6_24/bd.csv) · [逐 QP 替换](results/atg_e10_mixed/sir_d6_24/qp.csv) · [六点计时](results/atg_e10_mixed/sir_d6_24/time_summary.csv)。无正式全帧、重新编码时间或 BVI 独立四点。

## 2026-12-30 · SIR-D6-23 冻结短窗

重训练 Current 参考，固定决策整数重放和原生解码，QP 22、27、32、37。复用 440 个参考点，新四版 176 个点、5,696 帧。无补点。单位为 %，按 Y / U / V / 6∶1∶1 排列。

|候选|LB_HIGH 七片 32 帧|RA_HIGH 四片 C 33 帧|
|---|---|---|
|Pulse23|−3.04913 / −3.04070 / −3.04304 / −3.04731|−2.10004 / −2.09428 / −2.08444 / −2.09737|
|Trim23|−3.03492 / −3.02686 / −3.02901 / −3.03317|−2.09110 / −2.08528 / −2.07570 / −2.08845|
|Small23|−2.94528 / −2.93784 / −2.93999 / −2.94369|−2.05415 / −2.04864 / −2.03949 / −2.05163|
|Mini23|−3.02092 / −3.01219 / −3.01465 / −3.01905|−2.06875 / −2.06254 / −2.05236 / −2.06593|

[版本](results/atg_e10_mixed/sir_d6_23/catalog.csv) · [逐 QP 码率和分量](results/atg_e10_mixed/sir_d6_23/ctc.csv) · [逐片](results/atg_e10_mixed/sir_d6_23/bd.csv) · [单点替换](results/atg_e10_mixed/sir_d6_23/qp.csv) · [六点时间](results/atg_e10_mixed/sir_d6_23/time_summary.csv)。未测 BVI 独立 BD-rate、编码器重编码时间或正式全帧。

## 2026-12-30 · SIR-D6-22 等价解码复核

复用 D6-21 的 0xD699。重训练 Current 参考，QP 22、27、32、37。Fuse22 原生复核全部 44 个点 1,424 帧，Reuse22 仅作六点计时。无重训、补点、重新编码或新曲线。

|已有码流|范围|Y %|U %|V %|6∶1∶1 %|
|---|---|---:|---:|---:|---:|
|Split21|LB_HIGH 七片 32 帧|−3.06458|−3.05633|−3.05858|−3.06280|
|Split21|RA_HIGH 四片 C 33 帧|−2.12254|−2.11681|−2.10710|−2.11990|

[原始逐点](results/atg_e10_mixed/sir_d6_21/ctc.csv) · [原始逐片](results/atg_e10_mixed/sir_d6_21/bd.csv) · [程序身份](results/atg_e10_mixed/sir_d6_22/catalog.csv) · [校验](results/atg_e10_mixed/sir_d6_22/proof.csv) · [六点时间](results/atg_e10_mixed/sir_d6_22/times.csv)。BVI 未测独立 BD-rate，无正式全帧。

## 2026-12-30 · SIR-D6-21 冻结短窗

原始重训练 Current 参考，QP 22、27、32、37，固定决策整数重放，实际码流与逐帧原生解码核对。复用 6 组 264 点，新增 4 组 176 点、5,696 帧，无补点。以下为 Y / U / V / 6∶1∶1 BD-rate，单位 %。

|候选|LB_HIGH 七片 32 帧|RA_HIGH 四片 C 33 帧|
|---|---|---|
|Sum21|−3.05730 / −3.04909 / −3.05129 / −3.05553|−2.12059 / −2.11493 / −2.10519 / −2.11796|
|Split21|−3.06458 / −3.05633 / −3.05858 / −3.06280|−2.12254 / −2.11681 / −2.10710 / −2.11990|
|Thin21|−3.04309 / −3.03502 / −3.03706 / −3.04132|−2.11117 / −2.10563 / −2.09614 / −2.10860|
|Share21|−3.05072 / −3.04267 / −3.04472 / −3.04896|−2.11299 / −2.10722 / −2.09781 / −2.11037|

[版本](results/atg_e10_mixed/sir_d6_21/catalog.csv) · [逐点](results/atg_e10_mixed/sir_d6_21/ctc.csv) · [逐片](results/atg_e10_mixed/sir_d6_21/bd.csv) · [逐 QP 替换](results/atg_e10_mixed/sir_d6_21/qp.csv) · [六点计时](results/atg_e10_mixed/sir_d6_21/time_summary.csv)。BVI 及 Line21 未测独立四点曲线，未测正式全帧或完整编码时间。

## 2026-12-30 · SIR-D6-20 离线整数载荷

BVI-DVC 77 条拟合、25 条开发、35 条冻结后复核。参考 Wave18，逐点以 Current 文件比特归一。复核 LB 19 条、RA 16 条。266 表版 LB / RA 载荷变化 +0.01855 / +0.00970 个百分点，168 表版 +0.05098 / +0.04480 个百分点。Y、U、V、6∶1∶1 BD-rate 及完整编解码时间均未测。未开展 CTC、补点或正式全帧测试。

[范围](results/atg_e10_mixed/sir_d6_20/README.md) · [逐源](results/atg_e10_mixed/sir_d6_20/final_clips.csv) · [逐点](results/atg_e10_mixed/sir_d6_20/final_points.csv) · [身份](results/atg_e10_mixed/sir_d6_20/artifacts.csv)

## 2026-12-30 · SIR-D6-19 冻结短窗

重训练 Current 参考，QP 22、27、32、37，固定决策整数重放与原生解码。复用六组 264 点，新增一组 44 点、1,424 帧，无补点。下表依次为 Y / U / V / 6∶1∶1 BD-rate，单位 %。

|候选|LB_HIGH 七片 32 帧|RA_HIGH 四片 C 33 帧|
|---|---|---|
|Gate19|−3.01843 / −3.01007 / −3.01259 / −3.01666|−2.08145 / −2.07579 / −2.06642 / −2.07887|

[程序](results/atg_e10_mixed/sir_d6_19/catalog.csv) · [逐点](results/atg_e10_mixed/sir_d6_19/ctc.csv) · [逐片](results/atg_e10_mixed/sir_d6_19/bd.csv) · [逐 QP 替换](results/atg_e10_mixed/sir_d6_19/qp.csv) · [六点原生时间](results/atg_e10_mixed/sir_d6_19/time_summary.csv)。D4 仅有同窗名义费用。BVI 未测 BD-rate，未测正式全帧及完整编码时间。

## 2026-12-30 · SIR-D6-18 冻结短窗

重训练 Current 参考，QP 22、27、32、37，固定决策整数重放与原生解码。复用五组 220 点，新增三组 132 点、4,272 帧，无补点。下表依次为 Y / U / V / 6∶1∶1 BD-rate，单位 %。

|候选|LB_HIGH 七片 32 帧|RA_HIGH 四片 C 33 帧|
|---|---|---|
|Wave18|−3.04507 / −3.03684 / −3.03910 / −3.04330|−2.11094 / −2.10539 / −2.09587 / −2.10837|
|Byte18|−3.01824 / −3.00999 / −3.01244 / −3.01648|−2.09181 / −2.08592 / −2.07613 / −2.08912|
|Swift18|−3.01992 / −3.01181 / −3.01389 / −3.01815|−2.09098 / −2.08513 / −2.07563 / −2.08833|

[程序](results/atg_e10_mixed/sir_d6_18/catalog.csv) · [逐点](results/atg_e10_mixed/sir_d6_18/ctc.csv) · [逐片](results/atg_e10_mixed/sir_d6_18/bd.csv) · [逐 QP 替换](results/atg_e10_mixed/sir_d6_18/qp.csv) · [六点原生时间](results/atg_e10_mixed/sir_d6_18/time_summary.csv)。D4 仅有同窗名义费用。BVI 未测 BD-rate，未测正式全帧及完整编码时间。

## 2026-12-30 · SIR-D6-17 冻结短窗

重训练 Current 参考，QP 22、27、32、37，固定决策整数重放与原生解码。复用五组 220 点，新增三组 132 点、4,272 帧，无补点。下表依次为 Y / U / V / 6∶1∶1 BD-rate，单位 %。

|候选|LB_HIGH 七片 32 帧|RA_HIGH 四片 C 33 帧|
|---|---|---|
|Pair17|−3.05491 / −3.04664 / −3.04892 / −3.05312|−2.11320 / −2.10765 / −2.09799 / −2.11060|
|Lean17|−3.04066 / −3.03252 / −3.03473 / −3.03890|−2.10180 / −2.09609 / −2.08627 / −2.09915|
|One17|−3.03085 / −3.02248 / −3.02485 / −3.02905|−2.09496 / −2.08921 / −2.07929 / −2.09228|

[程序](results/atg_e10_mixed/sir_d6_17/catalog.csv) · [逐点](results/atg_e10_mixed/sir_d6_17/ctc.csv) · [逐片](results/atg_e10_mixed/sir_d6_17/bd.csv) · [逐 QP 替换](results/atg_e10_mixed/sir_d6_17/qp.csv) · [六点原生时间](results/atg_e10_mixed/sir_d6_17/time_summary.csv)。D4 仅有同窗名义费用。BVI 未测 BD-rate，未测正式全帧及完整编码时间。

## 2026-12-30 · SIR-D6-16 冻结短窗

重训练 Current 参考，QP 22、27、32、37，固定决策整数重放与原生解码。复用五组 220 点，新增两组 88 点、2,848 帧，无补点。下表依次为 Y / U / V / 6∶1∶1 BD-rate，单位 %。

|候选|LB_HIGH 七片 32 帧|RA_HIGH 四片 C 33 帧|
|---|---|---|
|Sum384|−3.04464 / −3.03609 / −3.03861 / −3.04281|−2.10260 / −2.09691 / −2.08687 / −2.09993|
|Sum512|−3.06075 / −3.05239 / −3.05490 / −3.05897|−2.11627 / −2.11076 / −2.10077 / −2.11364|

[程序](results/atg_e10_mixed/sir_d6_16/catalog.csv) · [逐点](results/atg_e10_mixed/sir_d6_16/ctc.csv) · [逐片](results/atg_e10_mixed/sir_d6_16/bd.csv) · [逐 QP 替换](results/atg_e10_mixed/sir_d6_16/qp.csv) · [六点原生时间](results/atg_e10_mixed/sir_d6_16/time_summary.csv)。D4 仅有同窗名义费用。BVI 未测 BD-rate，未测正式全帧及完整编码时间。

## 2026-12-30 · SIR-D6-15 冻结短窗

重训练 Current 参考，QP 22、27、32、37，固定决策整数重放与原生解码。复用五组 220 点，新增两组 88 点、2,848 帧，无补点。下表依次为 Y / U / V / 6∶1∶1 BD-rate，单位 %。

|候选|LB_HIGH 七片 32 帧|RA_HIGH 四片 C 33 帧|
|---|---|---|
|Arc384|−3.00887 / −3.00064 / −3.00334 / −3.00715|−2.09344 / −2.08817 / −2.07810 / −2.09086|
|Arc512|−3.02316 / −3.01507 / −3.01767 / −3.02146|−2.10024 / −2.09486 / −2.08502 / −2.09767|

[程序](results/atg_e10_mixed/sir_d6_15/catalog.csv) · [逐点](results/atg_e10_mixed/sir_d6_15/ctc.csv) · [逐片](results/atg_e10_mixed/sir_d6_15/bd.csv) · [逐 QP 替换](results/atg_e10_mixed/sir_d6_15/qp.csv) · [六点原生时间](results/atg_e10_mixed/sir_d6_15/time_summary.csv)。D4 仅有同窗名义费用。BVI 未测 BD-rate，未测正式全帧及完整编码时间。

## 2026-12-30 · SIR-D6-14 同流成本复核

Index、Rank 原生程序复用 PrismS 0xD65D。LB_HIGH 32 帧、RA_HIGH 33 帧，每配置 BasketballDrill QP22、BQMall QP27、RaceHorsesC QP32，同期测 Current、567、PrismS、Index、Rank。六点共 180 次，5,850 帧核验完成。无新增 BD-rate 点。分量和 6∶1∶1 仅引用 [SIR-D6-13](results/atg_e10_mixed/sir_d6_13/bd_summary.csv)，[逐点](results/atg_e10_mixed/sir_d6_13/ctc.csv) · [计时](results/atg_e10_mixed/sir_d6_14/measured.csv) · [程序身份](results/atg_e10_mixed/sir_d6_14/native.csv)。

## 2026-12-29 · SIR-D6-13 冻结短窗

重训练 Current 参考，QP 22、27、32、37，固定决策整数重放与原生解码。五组 220 条历史记录，新增两组 88 条、2,848 帧，无补点。下表为 Y / U / V / 6∶1∶1 BD-rate，单位 %。

|候选|LB_HIGH 七片 32 帧|RA_HIGH 四片 C 33 帧|
|---|---|---|
|PrismS|−3.00635 / −2.99785 / −3.00067 / −3.00458|−2.08534 / −2.08016 / −2.07039 / −2.08282|
|PrismH|−3.01186 / −3.00352 / −3.00632 / −3.01012|−2.09142 / −2.08629 / −2.07671 / −2.08894|

[程序](results/atg_e10_mixed/sir_d6_13/catalog.csv) · [逐点](results/atg_e10_mixed/sir_d6_13/ctc.csv) · [逐片](results/atg_e10_mixed/sir_d6_13/bd.csv) · [逐 QP 替换](results/atg_e10_mixed/sir_d6_13/qp.csv) · [原生时间](results/atg_e10_mixed/sir_d6_13/time_summary.csv)。D4 仅有同窗名义费用，BVI 样本未测 BD-rate，未测全编码器。

## 2026-12-29 · SIR-D6-12 冻结短窗

重训练 Current 参考，QP 22、27、32、37，固定决策整数重放与原生解码。五组 220 条历史记录，新增两组 88 条、2,848 帧，无补点。下表为 Y / U / V / 6∶1∶1 BD-rate，单位 %。

|候选|LB_HIGH 七片 32 帧|RA_HIGH 四片 C 33 帧|
|---|---|---|
|Axis4|−2.97074 / −2.96163 / −2.96489 / −2.96887|−2.05298 / −2.04727 / −2.03698 / −2.05027|
|Axis8|−2.98734 / −2.97849 / −2.98147 / −2.98550|−2.07695 / −2.07151 / −2.06118 / −2.07430|

[程序](results/atg_e10_mixed/sir_d6_12/catalog.csv) · [逐点](results/atg_e10_mixed/sir_d6_12/ctc.csv) · [逐片](results/atg_e10_mixed/sir_d6_12/bd.csv) · [逐 QP 替换](results/atg_e10_mixed/sir_d6_12/qp.csv) · [原生时间](results/atg_e10_mixed/sir_d6_12/time_summary.csv)。D4 仅有同窗名义费用，BVI 样本未测 BD-rate，未测全编码器。

## 2026-12-29 · SIR-D6-11 冻结短窗

重训练 Current 参考，QP 22、27、32、37，固定决策整数重放与原生解码。五组 220 条历史记录，新增两组 88 条、2,848 帧，无补点。下表为 Y / U / V / 6∶1∶1 BD-rate，单位 %。

|候选|LB_HIGH 七片 32 帧|RA_HIGH 四片 C 33 帧|
|---|---|---|
|Pulse4|−2.95286 / −2.94341 / −2.94672 / −2.95091|−2.03371 / −2.02755 / −2.01682 / −2.03083|
|Pulse8|−2.96435 / −2.95508 / −2.95814 / −2.96242|−2.05174 / −2.04579 / −2.03480 / −2.04888|

[程序](results/atg_e10_mixed/sir_d6_11/catalog.csv) · [逐点](results/atg_e10_mixed/sir_d6_11/ctc.csv) · [逐片](results/atg_e10_mixed/sir_d6_11/bd.csv) · [逐 QP 替换](results/atg_e10_mixed/sir_d6_11/qp.csv) · [原生时间](results/atg_e10_mixed/sir_d6_11/time_summary.csv)。D4 仅有同窗名义费用，BVI 样本未测 BD-rate，未测全编码器。

## 2026-12-29 · SIR-D6-10 冻结短窗

重训练 Current 参考，QP 22、27、32、37，固定决策整数重放与原生解码。五组 220 条历史记录，新增两组 88 条、2,848 帧，无补点。下表为 Y / U / V / 6∶1∶1 BD-rate，单位 %。

|候选|LB_HIGH 七片 32 帧|RA_HIGH 四片 C 33 帧|
|---|---|---|
|Scale4|−2.89972 / −2.88974 / −2.89335 / −2.89768|−1.98646 / −1.97987 / −1.96829 / −1.98336|
|Scale8|−2.90918 / −2.89924 / −2.90267 / −2.90712|−1.98881 / −1.98220 / −1.97073 / −1.98572|

[程序](results/atg_e10_mixed/sir_d6_10/catalog.csv) · [逐点](results/atg_e10_mixed/sir_d6_10/ctc.csv) · [逐片](results/atg_e10_mixed/sir_d6_10/bd.csv) · [逐 QP 替换](results/atg_e10_mixed/sir_d6_10/qp.csv) · [原生时间](results/atg_e10_mixed/sir_d6_10/time_summary.csv)。D4 仅有同窗名义费用，BVI 样本未测 BD-rate，未测全编码器。

## 2026-12-29 · SIR-D6-09 冻结短窗

重训练 Current 参考，QP 22、27、32、37，固定决策整数重放与原生解码。五组 220 条历史记录，新增两组 88 条、2,848 帧，无补点。下表为 Y / U / V / 6∶1∶1 BD-rate，单位 %。

|候选|LB_HIGH 七片 32 帧|RA_HIGH 四片 C 33 帧|
|---|---|---|
|Flow4|−2.82228 / −2.81213 / −2.81580 / −2.82020|−1.92762 / −1.92100 / −1.90942 / −1.92452|
|Flow8|−2.83121 / −2.82095 / −2.82461 / −2.82911|−1.93568 / −1.92926 / −1.91779 / −1.93264|

[程序](results/atg_e10_mixed/sir_d6_09/catalog.csv) · [逐点](results/atg_e10_mixed/sir_d6_09/ctc.csv) · [逐片](results/atg_e10_mixed/sir_d6_09/bd.csv) · [逐 QP 替换](results/atg_e10_mixed/sir_d6_09/qp.csv) · [原生时间](results/atg_e10_mixed/sir_d6_09/time_summary.csv)。D4 仅有同窗名义费用，BVI 样本未测 BD-rate，未测全编码器。

## 2026-12-29 · SIR-D6-08 冻结短窗

重训练 Current 参考，QP 22、27、32、37，固定决策整数重放与原生解码。五组 220 条历史记录，新增两组 88 条、2,848 帧，未补点。下表为 Y / U / V / 6∶1∶1 BD-rate，单位 %。

|候选|LB_HIGH 七片 32 帧|RA_HIGH 四片 C 33 帧|
|---|---|---|
|Proj1|−2.76604 / −2.75544 / −2.75941 / −2.76389|−1.89640 / −1.88993 / −1.87827 / −1.89332|
|Proj4|−2.77438 / −2.76384 / −2.76777 / −2.77224|−1.90596 / −1.89959 / −1.88812 / −1.90293|

[版本](results/atg_e10_mixed/sir_d6_08/catalog.csv) · [逐点](results/atg_e10_mixed/sir_d6_08/ctc.csv) · [逐片](results/atg_e10_mixed/sir_d6_08/bd.csv) · [逐 QP 替换](results/atg_e10_mixed/sir_d6_08/qp.csv) · [解码计时](results/atg_e10_mixed/sir_d6_08/time_summary.csv)。D4 仅复用历史同窗名义费用，BVI 文件重放未计算 BD-rate，未测全编码器。

## 2026-12-29 · SIR-D6-07 冻结短窗

重训练 Current 参考，QP 22、27、32、37，固定决策整数重放与原生解码。六组 264 条历史记录，新增 44 条 Edge4 流共 1,424 帧，未补点。下表为 Y / U / V / 6∶1∶1 BD-rate，单位 %。

|候选|LB_HIGH 七片 32 帧|RA_HIGH 四片 C 33 帧|
|---|---|---|
|Edge4|−2.74984 / −2.73907 / −2.74288 / −2.74762|−1.87000 / −1.86318 / −1.85101 / −1.86677|

[方法目录](results/atg_e10_mixed/sir_d6_07/catalog.csv) · [各点与来源](results/atg_e10_mixed/sir_d6_07/ctc.csv) · [逐片](results/atg_e10_mixed/sir_d6_07/bd.csv) · [逐 QP 替换](results/atg_e10_mixed/sir_d6_07/qp.csv) · [解码计时](results/atg_e10_mixed/sir_d6_07/time_summary.csv)。[BVI 文件重放](results/atg_e10_mixed/sir_d6_07/bvi_charges.csv)未测 BD-rate。未测全编码器。

## 2026-12-29 · SIR-D6-06 冻结短窗

重训练 Current 参考，QP 22、27、32、37，固定决策整数重放与原生解码。五组 220 条历史记录，两套新增 88 条流共 2,848 帧，未补点。下表为 Y / U / V / 6∶1∶1 BD-rate，单位 %。

|候选|LB_HIGH 七片 32 帧|RA_HIGH 四片 C 33 帧|
|---|---|---|
|Drift16|−2.67510 / −2.66333 / −2.66769 / −2.67270|−1.78133 / −1.77392 / −1.76100 / −1.77787|
|Fold16|−2.69432 / −2.68224 / −2.68681 / −2.69187|−1.78611 / −1.77847 / −1.76493 / −1.78251|

[版本目录](results/atg_e10_mixed/sir_d6_06/catalog.csv) · [各点与来源](results/atg_e10_mixed/sir_d6_06/ctc.csv) · [逐片](results/atg_e10_mixed/sir_d6_06/bd.csv) · [逐 QP 替换](results/atg_e10_mixed/sir_d6_06/qp.csv) · [解码时间](results/atg_e10_mixed/sir_d6_06/time_summary.csv)。[BVI 文件重放](results/atg_e10_mixed/sir_d6_06/bvi_charges.csv)未测 BD-rate。未测视频全编码器。

## 2026-12-29 · SIR-D6-05 冻结短窗

重训练 Current 参考，QP 22、27、32、37，固定决策整数重放与原生解码。复用五组 220 条历史记录，新增两套 88 条流共 2,848 帧，未补点。下表为 Y / U / V / 6∶1∶1 BD-rate，单位 %。

|候选|LB_HIGH 七片 32 帧|RA_HIGH 四片 C 33 帧|
|---|---|---|
|C8|−2.65087 / −2.63910 / −2.64340 / −2.64847|−1.75903 / −1.75116 / −1.73787 / −1.75540|
|C4|−2.63874 / −2.62687 / −2.63112 / −2.63631|−1.74701 / −1.73919 / −1.72582 / −1.74338|

[版本目录](results/atg_e10_mixed/sir_d6_05/catalog.csv) · [各点与来源](results/atg_e10_mixed/sir_d6_05/ctc.csv) · [逐片](results/atg_e10_mixed/sir_d6_05/bd.csv) · [逐 QP 替换](results/atg_e10_mixed/sir_d6_05/qp.csv) · [解码时间](results/atg_e10_mixed/sir_d6_05/time_summary.csv)。[BVI 上下文反馈初筛](results/atg_e10_mixed/sir_d6_05/context_summary.csv)仅有八点名义费用，BD-rate 未测。

## 2026-12-29 · SIR-D6-04 冻结短窗

重训练 Current 参考，QP 22、27、32、37，固定决策整数重放与原生解码。复用五组 220 条历史记录，新增两套 88 条流共 2,848 帧，未补点。下表为 Y / U / V / 6∶1∶1 BD-rate，单位 %。

|候选|LB_HIGH 七片 32 帧|RA_HIGH 四片 C 33 帧|
|---|---|---|
|P128|−2.54059 / −2.52931 / −2.53338 / −2.53828|−1.75028 / −1.74314 / −1.73029 / −1.74689|
|L128|−2.52423 / −2.51298 / −2.51713 / −2.52193|−1.73752 / −1.73021 / −1.71717 / −1.73406|

[版本目录](results/atg_e10_mixed/sir_d6_04/catalog.csv) · [各点与来源](results/atg_e10_mixed/sir_d6_04/ctc.csv) · [逐片](results/atg_e10_mixed/sir_d6_04/bd.csv) · [逐 QP 替换](results/atg_e10_mixed/sir_d6_04/qp.csv) · [解码时间](results/atg_e10_mixed/sir_d6_04/time_summary.csv)。

## 2026-12-29 · SIR-D6-03 冻结短窗

重训练 Current 参考，QP 22、27、32、37，固定决策整数重放与原生解码。复用四组 176 条历史记录，新增两套 88 条流共 2,848 帧，未补点。下表为 Y / U / V / 6∶1∶1 BD-rate，单位 %。

|候选|LB_HIGH 七片 32 帧|RA_HIGH 四片 C 33 帧|
|---|---|---|
|R38|−2.48978 / −2.47743 / −2.48202 / −2.48727|−1.68386 / −1.67598 / −1.66184 / −1.68013|
|R10|−2.47075 / −2.45853 / −2.46320 / −2.46828|−1.66762 / −1.65956 / −1.64528 / −1.66382|

[版本目录](results/atg_e10_mixed/sir_d6_03/catalog.csv) · [原始点及来源](results/atg_e10_mixed/sir_d6_03/ctc.csv) · [逐片](results/atg_e10_mixed/sir_d6_03/bd.csv) · [逐 QP 替换](results/atg_e10_mixed/sir_d6_03/qp.csv) · [计时](results/atg_e10_mixed/sir_d6_03/time_summary.csv)。

## 2026-12-29 · SIR-D6-02 冻结短窗

重训练 Current 参考，QP 22、27、32、37，固定编码决策整数重放，原生解码校验。5 个版本共 220 条流，7,120 帧次。无补点。下表为 Y / U / V / 6∶1∶1 BD-rate，单位 %。

|候选|LB_HIGH 七片 32 帧|RA_HIGH 四片 C 33 帧|
|---|---|---|
|567|−1.97024 / −1.96018 / −1.96362 / −1.96816|−1.16033 / −1.15461 / −1.14442 / −1.15763|
|A4|−2.64824 / −2.63599 / −2.63994 / −2.64567|−1.69509 / −1.68669 / −1.67379 / −1.69138|
|Flux8|−2.37355 / −2.36104 / −2.36526 / −2.37095|−1.56590 / −1.55765 / −1.54381 / −1.56211|
|Mix4|−2.37249 / −2.36030 / −2.36417 / −2.36992|−1.54286 / −1.53492 / −1.52156 / −1.53921|

[原始点与来源](results/atg_e10_mixed/sir_d6_02/ctc.csv) · [逐片](results/atg_e10_mixed/sir_d6_02/bd.csv) · [逐 QP 替换](results/atg_e10_mixed/sir_d6_02/qp_summary.csv) · [计时](results/atg_e10_mixed/sir_d6_02/time_summary.csv)。

## 2026-12-29 · SIR-D6-01 BVI 轨迹

复用 137 条 Current 旧流，3,110 帧。拟合 77 条、选型 25 条、冻结复核 35 条。Q4 对 567 增量 LB 0.37758、RA 0.40176 个百分点，Q8 分别为 0.38716、0.40829。名义费用，无新增 Y/U/V、6∶1∶1 BD-rate、候选码流或原生时间。[逐流数据](results/atg_e10_mixed/sir_d6_01/check.csv) · [范围与来源](results/atg_e10_mixed/sir_d6_01/README.md)。

## 2026-12-29 · SIR-D5 既有费用和轨迹统计

历史 LB 七片 28 点、RA 四片 C 16 点的逐任务事后选择上界为 2.66647% 和 1.74485% 名义节省。BVI 102 条拟合轨迹的限定线性族上界另列。无新增编解码、Y/U/V 或 6∶1∶1 BD-rate。[统计范围与来源](results/atg_e10_mixed/sir_d5/README.md)。

## 2026-12-29 · SIR-D5-R1 解码短测

Current、V-F 567、A4、D4 共 24 条码流。LB_HIGH 32 帧、RA_HIGH 33 帧各三点，BasketballDrill QP22、BQMall QP27、Johnny QP32。固定路径重放，实解 120 次，3,900 帧次哈希匹配。单片单 QP，Y/U/V 及 6∶1∶1 BD-rate 均不可计算。[逐点与时间](results/atg_e10_mixed/sir_d5/speed_all_points.csv) · [来源](results/atg_e10_mixed/sir_d5/README.md)。

## 2026-12-29 · SIR-D5 离线评价

BVI-DVC 137 条 Current 旧流只读回放，3,110 帧重建哈希一致。LB_HIGH 32 帧、RA_HIGH 33 帧，QP 22、27、32、37，冻结 A4 后复核 64 个既有数值点。LB 七片 28 点及 RA 四片 C 16 点相对 Current 名义节省 2.60059%、1.68606%。无新增 Y/U/V、6∶1∶1 BD-rate、候选码流或原生时间。[范围和原始来源](results/atg_e10_mixed/sir_d5/README.md) · [逐点](results/atg_e10_mixed/sir_d5/bv_primary.csv)。

## 2026-12-29 · SIR-D4 常规事件复核

以完整 567 为技术对照，复用 LB_HIGH 32 帧、RA_HIGH 33 帧，QP22/27/32/37 的 64 个旧点。40 点开发轮换，24 点固定参数留出。只登记名义费用，无新 Y、U、V、6∶1∶1 BD-rate 或实际时间。[历史来源](results/atg_e10_mixed/nj3/q2/points.csv) · [范围和记录](results/atg_e10_mixed/sir_d4/README.md)。

## 2026-12-28 · SIR-D3 数值复核

N07、N02 复用 LB_HIGH 32 帧及 RA_HIGH 33 帧、QP22/27/32/37 的已有事件。N02 共 64 点，N07 共 36 点，两项联合成套 32 点。无新 Y、U、V、6∶1∶1 BD-rate 和编解码时间。[数据与范围](results/atg_e10_mixed/sir_d3/README.md) · [原始参考点](results/atg_e10_mixed/nj3/q2/points.csv)。

## 2026-12-28 · SIR-D2 数值复核

沿用 NJ3-Q2 的 LB_HIGH 32 帧、RA_HIGH 33 帧，QP22/27/32/37 共 64 个历史点。36 点具备全部输入，其中 32 点成套。仅登记存量事件的名义费用，无新增 Y、U、V、6∶1∶1 BD-rate 和编解码时间。[覆盖和结果](results/atg_e10_mixed/sir_d2/README.md) · [旧参考点](results/atg_e10_mixed/nj3/q2/points.csv)。

## 2026-12-28 · SIR-D1 存量轨迹分析

复用 NJ3-Q2 的 LB_HIGH 32 帧和 RA_HIGH 33 帧，QP22/27/32/37，合计 64 点。仅统计名义费用和资源，未测新增 Y、U、V、6∶1∶1 BD-rate 或编解码时间。[输入及状态](results/atg_e10_mixed/sir_d1/README.md) · [原始参考点](results/atg_e10_mixed/nj3/q2/points.csv)。

## 2026-12-28 · NJ2、NJ3、NJ3-Q1 和 NJ3-Q2 既有数据复核

[N01～N09 和旧号](results/atg_e10_mixed/nj3/tasks/names.csv) · [37 项主表](results/atg_e10_mixed/nj3/tasks/review.csv) · [Y、U、V 和 6∶1∶1](results/atg_e10_mixed/nj3/tasks/components.csv) · [逐片](results/atg_e10_mixed/nj3/tasks/sequence.csv) · [原逐 QP 来源](results/atg_e10_mixed/nj3/tasks/README.md)

主窗 BQMall 和 Johnny，LB_HIGH 32 帧、RA_HIGH 33 帧，QP22/27/32/37，原四点重放数据。主窗完整，M30 后三项的 LB7 缺后补三片，未填补。无新增编解码。

## 2026-12-28 · NJ3-Q2 预测模式与 LFNST 多任务共享

LB_HIGH 32 帧，RA_HIGH 33 帧，QP22/27/32/37。主窗 BQMall、Johnny。四套历史窗口共 64 点×221 实际身份。独立训练集为 BVI-DVC 29 源，主表使用 CTC 固定决策整数重放。四点完整，无补点。非正式全帧。原生复编码 9 个小样单列。

[模式](results/atg_e10_mixed/nj3/q2/catalog.csv) · [逐点](results/atg_e10_mixed/nj3/q2/points.csv) · [逐片](results/atg_e10_mixed/nj3/q2/curves.csv) · [全部对照](results/atg_e10_mixed/nj3/q2/direct.csv) · [单 QP 替换](results/atg_e10_mixed/nj3/q2/qp_mean.csv) · [来源及说明](results/atg_e10_mixed/nj3/q2/README.md)

| 宏 | 配置 | 试验 | 参照 | Y | U | V | 6∶1∶1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 458 | LB | R-06 | Current | −0.06120% | −0.06093% | −0.06028% | −0.06105% |
| 458 | RA | R-06 | Current | −0.01994% | −0.01988% | −0.01972% | −0.01991% |
| 509 | LB | S-06 | Current | −0.06927% | −0.06897% | −0.06827% | −0.06911% |
| 509 | LB | S-06 | R-06 | −0.00807% | −0.00804% | −0.00799% | −0.00806% |
| 509 | RA | S-06 | Current | −0.03892% | −0.03888% | −0.03861% | −0.03888% |
| 509 | RA | S-06 | R-06 | −0.01898% | −0.01900% | −0.01889% | −0.01897% |
| 518 | LB | K-06 | Current | −0.06832% | −0.06800% | −0.06729% | −0.06815% |
| 518 | LB | K-06 | R-06 | −0.00712% | −0.00707% | −0.00701% | −0.00710% |
| 518 | RA | K-06 | Current | −0.03789% | −0.03782% | −0.03749% | −0.03783% |
| 518 | RA | K-06 | R-06 | −0.01795% | −0.01794% | −0.01777% | −0.01793% |
| 568 | LB | V-06 | Current | −0.07284% | −0.07239% | −0.07175% | −0.07265% |
| 568 | LB | V-06 | R-06 | −0.01164% | −0.01147% | −0.01147% | −0.01160% |
| 568 | RA | V-06 | Current | −0.04556% | −0.04554% | −0.04503% | −0.04549% |
| 568 | RA | V-06 | R-06 | −0.02562% | −0.02567% | −0.02532% | −0.02559% |
| 462 | LB | R-14 | Current | −0.05506% | −0.05497% | −0.05519% | −0.05506% |
| 462 | RA | R-14 | Current | −0.02614% | −0.02615% | −0.02620% | −0.02615% |
| 510 | LB | S-14 | Current | −0.06539% | −0.06513% | −0.06529% | −0.06535% |
| 510 | LB | S-14 | R-14 | −0.01034% | −0.01017% | −0.01010% | −0.01029% |
| 510 | RA | S-14 | Current | −0.03795% | −0.03796% | −0.03794% | −0.03795% |
| 510 | RA | S-14 | R-14 | −0.01182% | −0.01181% | −0.01174% | −0.01181% |
| 519 | LB | K-14 | Current | −0.06074% | −0.06045% | −0.06070% | −0.06070% |
| 519 | LB | K-14 | R-14 | −0.00569% | −0.00548% | −0.00551% | −0.00564% |
| 519 | RA | K-14 | Current | −0.03519% | −0.03524% | −0.03511% | −0.03519% |
| 519 | RA | K-14 | R-14 | −0.00905% | −0.00909% | −0.00891% | −0.00904% |
| 569 | LB | V-14 | Current | −0.06348% | −0.06301% | −0.06318% | −0.06339% |
| 569 | LB | V-14 | R-14 | −0.00843% | −0.00805% | −0.00799% | −0.00833% |
| 569 | RA | V-14 | Current | −0.03627% | −0.03631% | −0.03624% | −0.03627% |
| 569 | RA | V-14 | R-14 | −0.01013% | −0.01016% | −0.01004% | −0.01012% |
| 506 | LB | R-Pair | Current | −0.12764% | −0.12722% | −0.12633% | −0.12742% |
| 506 | RA | R-Pair | Current | −0.05386% | −0.05381% | −0.05355% | −0.05382% |
| 511 | LB | S-Pair | Current | −0.14213% | −0.14154% | −0.14086% | −0.14190% |
| 511 | LB | S-Pair | R-Pair | −0.01451% | −0.01434% | −0.01454% | −0.01449% |
| 511 | RA | S-Pair | Current | −0.08754% | −0.08753% | −0.08685% | −0.08745% |
| 511 | RA | S-Pair | R-Pair | −0.03369% | −0.03374% | −0.03332% | −0.03365% |
| 520 | LB | K-Pair | Current | −0.13865% | −0.13843% | −0.13758% | −0.13849% |
| 520 | LB | K-Pair | R-Pair | −0.01102% | −0.01122% | −0.01126% | −0.01108% |
| 520 | RA | K-Pair | Current | −0.08296% | −0.08295% | −0.08225% | −0.08287% |
| 520 | RA | K-Pair | R-Pair | −0.02911% | −0.02915% | −0.02872% | −0.02907% |
| 570 | LB | V-Pair | Current | −0.14363% | −0.14307% | −0.14225% | −0.14338% |
| 570 | LB | V-Pair | R-Pair | −0.01600% | −0.01587% | −0.01594% | −0.01598% |
| 570 | RA | V-Pair | Current | −0.09025% | −0.09032% | −0.08949% | −0.09017% |
| 570 | RA | V-Pair | R-Pair | −0.03641% | −0.03653% | −0.03596% | −0.03637% |
| 386 | LB | R-F | Current | −2.10573% | −2.09603% | −2.08915% | −2.10245% |
| 386 | RA | R-F | Current | −1.26422% | −1.26517% | −1.26078% | −1.26391% |
| 508 | LB | S-F | Current | −2.11713% | −2.10747% | −2.10056% | −2.11385% |
| 508 | LB | S-F | R-F | −0.01166% | −0.01171% | −0.01167% | −0.01167% |
| 508 | RA | S-F | Current | −1.30005% | −1.30112% | −1.29607% | −1.29969% |
| 508 | RA | S-F | R-F | −0.03630% | −0.03641% | −0.03575% | −0.03625% |
| 517 | LB | K-F | Current | −2.11314% | −2.10341% | −2.09643% | −2.10983% |
| 517 | LB | K-F | R-F | −0.00758% | −0.00757% | −0.00746% | −0.00757% |
| 517 | RA | K-F | Current | −1.29537% | −1.29640% | −1.29143% | −1.29501% |
| 517 | RA | K-F | R-F | −0.03157% | −0.03165% | −0.03106% | −0.03152% |
| 567 | LB | V-F | Current | −2.12428% | −2.11434% | −2.10732% | −2.12092% |
| 567 | LB | V-F | R-F | −0.01897% | −0.01873% | −0.01858% | −0.01889% |
| 567 | RA | V-F | Current | −1.30490% | −1.30602% | −1.30100% | −1.30455% |
| 567 | RA | V-F | R-F | −0.04122% | −0.04138% | −0.04074% | −0.04118% |

## 2026-12-28 · NJ3-Q1 冻结宏 386 的 Q 族拆分

LB_HIGH 32 帧和 RA_HIGH 33 帧，QP22/27/32/37。主窗 BQMall、Johnny。四个历史窗口集合计 64 点×53 身份，固定决策整数重放，逐点核对原 Current 及 386。无缺点、无补点。Q12 恒等映射，未另计新流。非正式全帧。

[全部直接比较](results/atg_e10_mixed/nj3/q1/direct.csv) · [逐点](results/atg_e10_mixed/nj3/q1/points.csv) · [逐片](results/atg_e10_mixed/nj3/q1/curves.csv) · [单 QP 替换](results/atg_e10_mixed/nj3/q1/qp_mean.csv) · [核验索引](results/atg_e10_mixed/nj3/q1/README.md)

| 目标 | 配置 | 试验 | 参照 | Y | U | V | 6∶1∶1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| N | LB | N | Current | −1.75745% | −1.74863% | −1.74392% | −1.75465% |
| N | RA | N | Current | −1.08586% | −1.08693% | −1.08275% | −1.08561% |
| Q | LB | Q | Current | −0.34105% | −0.33982% | −0.33779% | −0.34049% |
| Q | RA | Q | Current | −0.17189% | −0.17186% | −0.17143% | −0.17183% |
| Full | LB | Full | Current | −2.10573% | −2.09603% | −2.08915% | −2.10245% |
| Full | LB | Full | N | −0.35452% | −0.35358% | −0.35136% | −0.35400% |
| Full | RA | Full | Current | −1.26422% | −1.26517% | −1.26078% | −1.26391% |
| Full | RA | Full | N | −0.18037% | −0.18025% | −0.18004% | −0.18032% |
| Q06 | LB | Q06 | Current | −0.06120% | −0.06093% | −0.06028% | −0.06105% |
| Q06 | LB | Full | Full-Q06 | −0.07284% | −0.07288% | −0.07185% | −0.07272% |
| Q06 | RA | Q06 | Current | −0.01994% | −0.01988% | −0.01972% | −0.01991% |
| Q06 | RA | Full | Full-Q06 | −0.02555% | −0.02545% | −0.02530% | −0.02551% |
| Q07 | LB | Q07 | Current | −0.07795% | −0.07679% | −0.07615% | −0.07758% |
| Q07 | LB | Full | Full-Q07 | −0.08173% | −0.08056% | −0.07981% | −0.08134% |
| Q07 | RA | Q07 | Current | −0.02335% | −0.02343% | −0.02318% | −0.02334% |
| Q07 | RA | Full | Full-Q07 | −0.03415% | −0.03421% | −0.03372% | −0.03410% |
| Q08 | LB | Q08 | Current | −0.00709% | −0.00714% | −0.00718% | −0.00711% |
| Q08 | LB | Full | Full-Q08 | −0.01892% | −0.01894% | −0.01866% | −0.01889% |
| Q08 | RA | Q08 | Current | −0.00060% | −0.00064% | −0.00074% | −0.00062% |
| Q08 | RA | Full | Full-Q08 | −0.00903% | −0.00901% | −0.00904% | −0.00903% |
| Q11 | LB | Q11 | Current | −0.01377% | −0.01384% | −0.01393% | −0.01380% |
| Q11 | LB | Full | Full-Q11 | −0.02332% | −0.02338% | −0.02340% | −0.02334% |
| Q11 | RA | Q11 | Current | −0.01595% | −0.01592% | −0.01622% | −0.01598% |
| Q11 | RA | Full | Full-Q11 | −0.02440% | −0.02434% | −0.02462% | −0.02442% |
| Q12 | LB | Current | Current | 0.00000% | 0.00000% | 0.00000% | 0.00000% |
| Q12 | LB | Full | Full | 0.00000% | 0.00000% | 0.00000% | 0.00000% |
| Q12 | RA | Current | Current | 0.00000% | 0.00000% | 0.00000% | 0.00000% |
| Q12 | RA | Full | Full | 0.00000% | 0.00000% | 0.00000% | 0.00000% |
| Q14 | LB | Q14 | Current | −0.05506% | −0.05497% | −0.05519% | −0.05506% |
| Q14 | LB | Full | Full-Q14 | −0.07042% | −0.07032% | −0.06998% | −0.07036% |
| Q14 | RA | Q14 | Current | −0.02614% | −0.02615% | −0.02620% | −0.02615% |
| Q14 | RA | Full | Full-Q14 | −0.03120% | −0.03115% | −0.03129% | −0.03121% |
| Q15 | LB | Q15 | Current | −0.01088% | −0.01123% | −0.01144% | −0.01099% |
| Q15 | LB | Full | Full-Q15 | −0.01976% | −0.02018% | −0.02022% | −0.01987% |
| Q15 | RA | Q15 | Current | −0.00141% | −0.00138% | −0.00165% | −0.00143% |
| Q15 | RA | Full | Full-Q15 | −0.00737% | −0.00730% | −0.00753% | −0.00738% |
| Q16 | LB | Q16 | Current | −0.00412% | −0.00412% | −0.00409% | −0.00412% |
| Q16 | LB | Full | Full-Q16 | −0.01312% | −0.01343% | −0.01329% | −0.01318% |
| Q16 | RA | Q16 | Current | −0.00599% | −0.00606% | −0.00600% | −0.00600% |
| Q16 | RA | Full | Full-Q16 | −0.01330% | −0.01332% | −0.01321% | −0.01329% |
| Q17 | LB | Q17 | Current | −0.00172% | −0.00167% | −0.00167% | −0.00171% |
| Q17 | LB | Full | Full-Q17 | −0.00933% | −0.00947% | −0.00938% | −0.00936% |
| Q17 | RA | Q17 | Current | 0.00303% | 0.00305% | 0.00295% | 0.00302% |
| Q17 | RA | Full | Full-Q17 | −0.00628% | −0.00624% | −0.00620% | −0.00626% |
| Q18 | LB | Q18 | Current | −0.00252% | −0.00252% | −0.00263% | −0.00253% |
| Q18 | LB | Full | Full-Q18 | −0.01142% | −0.01157% | −0.01145% | −0.01144% |
| Q18 | RA | Q18 | Current | 0.00795% | 0.00799% | 0.00778% | 0.00794% |
| Q18 | RA | Full | Full-Q18 | −0.00166% | −0.00161% | −0.00166% | −0.00165% |
| Q19 | LB | Q19 | Current | −0.03023% | −0.03005% | −0.03025% | −0.03021% |
| Q19 | LB | Full | Full-Q19 | −0.04654% | −0.04678% | −0.04646% | −0.04656% |
| Q19 | RA | Q19 | Current | −0.00313% | −0.00312% | −0.00325% | −0.00314% |
| Q19 | RA | Full | Full-Q19 | −0.01332% | −0.01330% | −0.01330% | −0.01331% |

## 2026-12-28 · NJ3 宏 386 组合复算与计时

N1-M30＋N4-S＋N5-S，其余为 R1 组三。沿用 NJ3 固定决策重放的 64 个已测点，无补点。主窗 BQMall 和 Johnny，LB_HIGH 32 帧、RA_HIGH 33 帧，QP22、27、32、37。新增 16 点独立解码计时。[逐点](results/atg_e10_mixed/nj3/s386/points.csv) · [逐片](results/atg_e10_mixed/nj3/s386/curves.csv) · [直接对照](results/atg_e10_mixed/nj3/s386/direct.csv) · [计时](results/atg_e10_mixed/nj3/s386/timing.csv)。原 NJ3 计时记录未改。

| 配置 | 参照 | Y | U | V | 6∶1∶1 |
| --- | ---: | ---: | ---: | ---: | ---: |
| LB | Current | −2.10573% | −2.09603% | −2.08915% | −2.10245% |
| LB | R-F | −0.08642% | −0.08733% | −0.08745% | −0.08666% |
| LB | R-MF | −0.05425% | −0.05583% | −0.05608% | −0.05467% |
| LB | S-only45_F | −0.03003% | −0.02970% | −0.02949% | −0.02993% |
| RA | Current | −1.26422% | −1.26517% | −1.26078% | −1.26391% |
| RA | R-F | −0.05833% | −0.05840% | −0.05883% | −0.05840% |
| RA | R-MF | −0.04783% | −0.04807% | −0.04791% | −0.04787% |
| RA | S-only45_F | −0.01015% | −0.00998% | −0.01050% | −0.01017% |

## 2026-12-28 · NJ3 五族有符号共享权值

LB_HIGH 32 帧、RA_HIGH 33 帧，QP22/27/32/37。主窗 BQMall、Johnny，其他起点、帧内周期、类别汇总和程序身份见[本轮清单](results/atg_e10_mixed/nj3/README.md)。[输入](results/atg_e10_mixed/nj3/cases.csv) · [逐点](results/atg_e10_mixed/nj3/points.csv) · [逐序列](results/atg_e10_mixed/nj3/curves.csv) · [所有增量](results/atg_e10_mixed/nj3/direct.csv) · [独立诊断](results/atg_e10_mixed/nj3/factor.csv)。

主窗和补窗各 16 点 × 454 模式，追加和扩展各 16 点 × 374 模式。固定路径整数算术重放 26,496 项，独立诊断 1,152 项。各曲线四点齐全，无补点。非正式全帧。下列为主窗七种单项与重要组合对 Current 或同范围原表的直接四点结果。

| 版本 | 配置 | 对照 | Y | U | V | 6∶1∶1 |
|---|---|---|---:|---:|---:|---:|
| N5-S | LB | Current | −0.06804% | −0.06831% | −0.06898% | −0.06819% |
| N5-S | LB | N5-R | −0.01282% | −0.01257% | −0.01286% | −0.01279% |
| N5-S | RA | Current | −0.11905% | −0.11915% | −0.11945% | −0.11911% |
| N5-S | RA | N5-R | −0.01675% | −0.01691% | −0.01675% | −0.01677% |
| N4-S | LB | Current | −0.17553% | −0.17877% | −0.17972% | −0.17646% |
| N4-S | LB | N4-R | −0.03754% | −0.03880% | −0.03896% | −0.03787% |
| N4-S | RA | Current | −0.20155% | −0.20175% | −0.20189% | −0.20162% |
| N4-S | RA | N4-R | −0.03309% | −0.03321% | −0.03302% | −0.03310% |
| N2-S | LB | Current | −0.27585% | −0.27522% | −0.27574% | −0.27575% |
| N2-S | LB | N2-R | −0.00170% | −0.00182% | −0.00180% | −0.00173% |
| N2-S | RA | Current | −0.08529% | −0.08511% | −0.08595% | −0.08535% |
| N2-S | RA | N2-R | 0.00536% | 0.00542% | 0.00506% | 0.00533% |
| N3-S | LB | Current | −0.07449% | −0.07470% | −0.07420% | −0.07448% |
| N3-S | LB | N3-R | −0.00464% | −0.00467% | −0.00473% | −0.00465% |
| N3-S | RA | Current | −0.12107% | −0.12118% | −0.12026% | −0.12098% |
| N3-S | RA | N3-R | −0.00320% | −0.00318% | −0.00328% | −0.00320% |
| N6-S | LB | Current | −0.34260% | −0.33918% | −0.33742% | −0.34153% |
| N6-S | LB | N6-R | 0.01010% | 0.01011% | 0.01004% | 0.01009% |
| N6-S | RA | Current | −0.12861% | −0.12872% | −0.12782% | −0.12852% |
| N6-S | RA | N6-R | −0.00007% | −0.00008% | −0.00014% | −0.00008% |
| N5-M | LB | Current | −0.06021% | −0.06091% | −0.06143% | −0.06045% |
| N5-M | LB | N5-R | −0.00498% | −0.00515% | −0.00529% | −0.00504% |
| N5-M | RA | Current | −0.10860% | −0.10853% | −0.10926% | −0.10867% |
| N5-M | RA | N5-R | −0.00629% | −0.00628% | −0.00655% | −0.00632% |
| N4-M | LB | Current | −0.15582% | −0.15878% | −0.15915% | −0.15661% |
| N4-M | LB | N4-R | −0.01781% | −0.01878% | −0.01836% | −0.01800% |
| N4-M | RA | Current | −0.17752% | −0.17763% | −0.17830% | −0.17763% |
| N4-M | RA | N4-R | −0.00901% | −0.00905% | −0.00939% | −0.00907% |
| R-45 | LB | Current | −0.20258% | −0.20518% | −0.20589% | −0.20332% |
| R-45 | RA | Current | −0.28081% | −0.28076% | −0.28165% | −0.28091% |
| R-5 | LB | Current | −0.93262% | −0.93148% | −0.92948% | −0.93209% |
| R-5 | RA | Current | −0.64635% | −0.64647% | −0.64496% | −0.64619% |
| R-F | LB | Current | −2.02103% | −2.01041% | −2.00340% | −2.01750% |
| R-F | RA | Current | −1.20662% | −1.20750% | −1.20268% | −1.20623% |
| R-MF | LB | Current | −2.05257% | −2.04130% | −2.03417% | −2.04886% |
| R-MF | RA | Current | −1.21698% | −1.21770% | −1.21347% | −1.21663% |
| S-45 | LB | Current | −0.25060% | −0.25423% | −0.25547% | −0.25166% |
| S-45 | LB | R-45 | −0.04810% | −0.04913% | −0.04965% | −0.04842% |
| S-45 | RA | Current | −0.33055% | −0.33073% | −0.33132% | −0.33067% |
| S-45 | RA | R-45 | −0.04988% | −0.05012% | −0.04981% | −0.04990% |
| S-5 | LB | Current | −0.97236% | −0.97270% | −0.97132% | −0.97228% |
| S-5 | LB | R-5 | −0.04009% | −0.04158% | −0.04221% | −0.04054% |
| S-5 | RA | Current | −0.69230% | −0.69249% | −0.69183% | −0.69226% |
| S-5 | RA | R-5 | −0.04627% | −0.04634% | −0.04720% | −0.04639% |
| S-F | LB | Current | −2.06703% | −2.05802% | −2.05173% | −2.06399% |
| S-F | LB | R-F | −0.04694% | −0.04857% | −0.04929% | −0.04744% |
| S-F | RA | Current | −1.25539% | −1.25646% | −1.25209% | −1.25511% |
| S-F | RA | R-F | −0.04940% | −0.04959% | −0.05004% | −0.04951% |
| S-MF | LB | Current | −2.09268% | −2.08302% | −2.07662% | −2.08946% |
| S-MF | LB | R-MF | −0.04092% | −0.04255% | −0.04330% | −0.04142% |
| S-MF | RA | Current | −1.26515% | −1.26609% | −1.26205% | −1.26488% |
| S-MF | RA | R-MF | −0.04880% | −0.04902% | −0.04921% | −0.04888% |
| P-5 | LB | Current | −0.98606% | −0.98624% | −0.98472% | −0.98592% |
| P-5 | LB | R-5 | −0.05392% | −0.05524% | −0.05574% | −0.05431% |
| P-5 | RA | Current | −0.70746% | −0.70771% | −0.70719% | −0.70746% |
| P-5 | RA | R-5 | −0.06152% | −0.06165% | −0.06265% | −0.06168% |
| P-F | LB | Current | −2.07092% | −2.06207% | −2.05546% | −2.06788% |
| P-F | LB | R-F | −0.05090% | −0.05268% | −0.05308% | −0.05139% |
| P-F | RA | Current | −1.26831% | −1.26937% | −1.26529% | −1.26806% |
| P-F | RA | R-F | −0.06247% | −0.06265% | −0.06339% | −0.06261% |
| P-MF | LB | Current | −2.10153% | −2.09227% | −2.08554% | −2.09838% |
| P-MF | LB | R-MF | −0.04997% | −0.05200% | −0.05240% | −0.05052% |
| P-MF | RA | Current | −1.27903% | −1.27997% | −1.27639% | −1.27882% |
| P-MF | RA | R-MF | −0.06284% | −0.06307% | −0.06372% | −0.06298% |
| M-45 | LB | Current | −0.22328% | −0.22694% | −0.22729% | −0.22424% |
| M-45 | LB | R-45 | −0.02073% | −0.02179% | −0.02142% | −0.02095% |
| M-45 | RA | Current | −0.29266% | −0.29262% | −0.29392% | −0.29281% |
| M-45 | RA | R-45 | −0.01188% | −0.01190% | −0.01230% | −0.01193% |
| S-only45_F | LB | Current | −2.07631% | −2.06693% | −2.06025% | −2.07313% |
| S-only45_F | LB | R-F | −0.05640% | −0.05764% | −0.05798% | −0.05675% |
| S-only45_F | RA | Current | −1.25421% | −1.25532% | −1.25042% | −1.25387% |
| S-only45_F | RA | R-F | −0.04818% | −0.04842% | −0.04834% | −0.04823% |

## 2026-12-27 · NJ2 N1 多任务训练与固定容量比较

LB_HIGH 32 帧、RA_HIGH 33 帧、QP22/27/32/37。主窗 BQMall、Johnny。补窗 LB BasketballDrill、FourPeople，RA RaceHorsesC、BlowingBubbles。追加窗 LB BasketballDrill、Johnny，RA BasketballDrill、PartyScene。350 模式 × 48 点，共 16,800 个整数重放记录。另列扩展复核及固定开关机制对照。无补点，未做正式全帧。

[数据与范围](results/atg_e10_mixed/nj2/README.md) · [逐点](results/atg_e10_mixed/nj2/points.csv) · [直接对照](results/atg_e10_mixed/nj2/direct.csv) · [扩展复核](results/atg_e10_mixed/nj2/later_summary.csv)

| 片组 | 方法 | 配置 | 参考 | Y | U | V | 6∶1∶1 |
|---|---|---|---|---:|---:|---:|---:|
| 主窗 | R-ALL | LB | Current | −0.72619% | −0.71813% | −0.71567% | −0.72386% |
| 主窗 | R-ALL | RA | Current | −0.37692% | −0.37781% | −0.37465% | −0.37675% |
| 补窗 | R-ALL | LB | Current | −0.78671% | −0.78268% | −0.77836% | −0.78516% |
| 补窗 | R-ALL | RA | Current | −0.42727% | −0.42046% | −0.41468% | −0.42485% |
| 追加窗 | R-ALL | LB | Current | −0.62337% | −0.61878% | −0.61329% | −0.62153% |
| 追加窗 | R-ALL | RA | Current | −0.47682% | −0.47334% | −0.46906% | −0.47541% |
| 主窗 | H-ALL | LB | Current | −0.75387% | −0.74537% | −0.74268% | −0.75141% |
| 主窗 | H-ALL | RA | Current | −0.38555% | −0.38638% | −0.38332% | −0.38537% |
| 补窗 | H-ALL | LB | Current | −0.81916% | −0.81480% | −0.81019% | −0.81750% |
| 补窗 | H-ALL | RA | Current | −0.46049% | −0.45316% | −0.44688% | −0.45787% |
| 追加窗 | H-ALL | LB | Current | −0.63276% | −0.62801% | −0.62247% | −0.63088% |
| 追加窗 | H-ALL | RA | Current | −0.49154% | −0.48789% | −0.48341% | −0.49007% |
| 主窗 | M30-ALL | LB | Current | −0.75743% | −0.74864% | −0.74593% | −0.75489% |
| 主窗 | M30-ALL | RA | Current | −0.38666% | −0.38737% | −0.38489% | −0.38653% |
| 补窗 | M30-ALL | LB | Current | −0.81173% | −0.80768% | −0.80335% | −0.81018% |
| 补窗 | M30-ALL | RA | Current | −0.43906% | −0.43260% | −0.42681% | −0.43672% |
| 追加窗 | M30-ALL | LB | Current | −0.63338% | −0.62838% | −0.62230% | −0.63137% |
| 追加窗 | M30-ALL | RA | Current | −0.48963% | −0.48620% | −0.48152% | −0.48819% |
| 主窗 | M34-ALL | LB | Current | −0.75706% | −0.74826% | −0.74562% | −0.75453% |
| 主窗 | M34-ALL | RA | Current | −0.39282% | −0.39356% | −0.39094% | −0.39267% |
| 补窗 | M34-ALL | LB | Current | −0.80682% | −0.80276% | −0.79855% | −0.80528% |
| 补窗 | M34-ALL | RA | Current | −0.44481% | −0.43827% | −0.43238% | −0.44244% |
| 追加窗 | M34-ALL | LB | Current | −0.63144% | −0.62641% | −0.62037% | −0.62943% |
| 追加窗 | M34-ALL | RA | Current | −0.49539% | −0.49195% | −0.48728% | −0.49395% |
| 主窗 | PrM-ALL | LB | Current | −0.75365% | −0.74541% | −0.74287% | −0.75128% |
| 主窗 | PrM-ALL | RA | Current | −0.38572% | −0.38654% | −0.38342% | −0.38553% |
| 补窗 | PrM-ALL | LB | Current | −0.81359% | −0.80940% | −0.80515% | −0.81201% |
| 补窗 | PrM-ALL | RA | Current | −0.46244% | −0.45557% | −0.44957% | −0.45997% |
| 追加窗 | PrM-ALL | LB | Current | −0.64305% | −0.63825% | −0.63223% | −0.64110% |
| 追加窗 | PrM-ALL | RA | Current | −0.50079% | −0.49686% | −0.49247% | −0.49926% |
| 主窗 | R-minus1 | LB | Current | −0.17270% | −0.17162% | −0.17190% | −0.17246% |
| 主窗 | R-minus1 | RA | Current | −0.05902% | −0.05898% | −0.05986% | −0.05912% |
| 补窗 | R-minus1 | LB | Current | −0.22999% | −0.23002% | −0.22994% | −0.22998% |
| 补窗 | R-minus1 | RA | Current | −0.09378% | −0.09282% | −0.09208% | −0.09345% |
| 追加窗 | R-minus1 | LB | Current | −0.17826% | −0.17787% | −0.17759% | −0.17813% |
| 追加窗 | R-minus1 | RA | Current | −0.09577% | −0.09491% | −0.09468% | −0.09553% |
| 主窗 | H-minus1 | LB | Current | −0.18346% | −0.18179% | −0.18227% | −0.18310% |
| 主窗 | H-minus1 | RA | Current | −0.06341% | −0.06334% | −0.06421% | −0.06350% |
| 补窗 | H-minus1 | LB | Current | −0.25061% | −0.25078% | −0.25066% | −0.25064% |
| 补窗 | H-minus1 | RA | Current | −0.09879% | −0.09794% | −0.09728% | −0.09850% |
| 追加窗 | H-minus1 | LB | Current | −0.18666% | −0.18608% | −0.18568% | −0.18647% |
| 追加窗 | H-minus1 | RA | Current | −0.09737% | −0.09660% | −0.09654% | −0.09717% |
| 主窗 | M30-minus1 | LB | Current | −0.18665% | −0.18535% | −0.18579% | −0.18638% |
| 主窗 | M30-minus1 | RA | Current | −0.06513% | −0.06501% | −0.06597% | −0.06522% |
| 补窗 | M30-minus1 | LB | Current | −0.25233% | −0.25253% | −0.25249% | −0.25238% |
| 补窗 | M30-minus1 | RA | Current | −0.10559% | −0.10494% | −0.10446% | −0.10537% |
| 追加窗 | M30-minus1 | LB | Current | −0.19038% | −0.18972% | −0.18936% | −0.19017% |
| 追加窗 | M30-minus1 | RA | Current | −0.10851% | −0.10758% | −0.10722% | −0.10823% |
| 主窗 | M34-minus1 | LB | Current | −0.18083% | −0.17964% | −0.18006% | −0.18058% |
| 主窗 | M34-minus1 | RA | Current | −0.06374% | −0.06361% | −0.06458% | −0.06383% |
| 补窗 | M34-minus1 | LB | Current | −0.24957% | −0.24960% | −0.24938% | −0.24955% |
| 补窗 | M34-minus1 | RA | Current | −0.10252% | −0.10180% | −0.10140% | −0.10229% |
| 追加窗 | M34-minus1 | LB | Current | −0.18487% | −0.18408% | −0.18371% | −0.18462% |
| 追加窗 | M34-minus1 | RA | Current | −0.10539% | −0.10448% | −0.10408% | −0.10511% |

## 2026-12-27 · NJ1 四项划分冻结权值独选与合并

主窗 BQMall、Johnny。补窗 LB 为 BasketballDrill、FourPeople，RA 为 RaceHorsesC、BlowingBubbles。追加窗 LB 为 BasketballDrill、Johnny，RA 为 BasketballDrill、PartyScene。各窗 LB_HIGH 32 帧、RA_HIGH 33 帧，QP22/27/32/37，主窗及补窗各 290 模式，追加 218 模式。固定决策整数重放共 12,768 条，无补点。未做全帧。

[身份与范围](results/atg_e10_mixed/nj1/README.md) · [逐点](results/atg_e10_mixed/nj1/points.csv) · [分量与直接参照](results/atg_e10_mixed/nj1/direct.csv) · [逐子项](results/atg_e10_mixed/nj1/per_task.csv)

| 窗口 | 方法 | 配置 | 参考 | Y | U | V | 6∶1∶1 |
|---|---|---|---|---:|---:|---:|---:|
| 主窗 | R-ALL | LB | Current | −0.72619% | −0.71813% | −0.71567% | −0.72386% |
| 主窗 | R-ALL | RA | Current | −0.37692% | −0.37781% | −0.37465% | −0.37675% |
| 补窗 | R-ALL | LB | Current | −0.78671% | −0.78268% | −0.77836% | −0.78516% |
| 补窗 | R-ALL | RA | Current | −0.42727% | −0.42046% | −0.41468% | −0.42485% |
| 追加窗 | R-ALL | LB | Current | −0.62337% | −0.61878% | −0.61329% | −0.62153% |
| 追加窗 | R-ALL | RA | Current | −0.47682% | −0.47334% | −0.46906% | −0.47541% |
| 主窗 | H-ALL | LB | Current | −0.75387% | −0.74537% | −0.74268% | −0.75141% |
| 主窗 | H-ALL | RA | Current | −0.38555% | −0.38638% | −0.38332% | −0.38537% |
| 补窗 | H-ALL | LB | Current | −0.81916% | −0.81480% | −0.81019% | −0.81750% |
| 补窗 | H-ALL | RA | Current | −0.46049% | −0.45316% | −0.44688% | −0.45787% |
| 追加窗 | H-ALL | LB | Current | −0.63276% | −0.62801% | −0.62247% | −0.63088% |
| 追加窗 | H-ALL | RA | Current | −0.49154% | −0.48789% | −0.48341% | −0.49007% |
| 主窗 | B-ALL | LB | Current | −0.73717% | −0.72850% | −0.72606% | −0.73470% |
| 主窗 | B-ALL | RA | Current | −0.37858% | −0.37943% | −0.37650% | −0.37843% |
| 补窗 | B-ALL | LB | Current | −0.80051% | −0.79655% | −0.79238% | −0.79899% |
| 补窗 | B-ALL | RA | Current | −0.43251% | −0.42582% | −0.41991% | −0.43010% |
| 追加窗 | B-ALL | LB | Current | −0.63187% | −0.62720% | −0.62155% | −0.62999% |
| 追加窗 | B-ALL | RA | Current | −0.47936% | −0.47603% | −0.47186% | −0.47801% |
| 主窗 | L-ALL | LB | Current | −0.67636% | −0.66833% | −0.66587% | −0.67405% |
| 主窗 | L-ALL | RA | Current | −0.33391% | −0.33466% | −0.33187% | −0.33375% |
| 补窗 | L-ALL | LB | Current | −0.73582% | −0.73227% | −0.72863% | −0.73447% |
| 补窗 | L-ALL | RA | Current | −0.38148% | −0.37563% | −0.37056% | −0.37938% |
| 追加窗 | L-ALL | LB | Current | −0.57361% | −0.56924% | −0.56494% | −0.57198% |
| 追加窗 | L-ALL | RA | Current | −0.42612% | −0.42320% | −0.41973% | −0.42496% |
| 主窗 | L28-ALL | LB | Current | −0.65159% | −0.64368% | −0.64139% | −0.64933% |
| 主窗 | L28-ALL | RA | Current | −0.34042% | −0.34135% | −0.33803% | −0.34024% |
| 补窗 | L28-ALL | LB | Current | −0.70547% | −0.70172% | −0.69801% | −0.70407% |
| 补窗 | L28-ALL | RA | Current | −0.41001% | −0.40375% | −0.39832% | −0.40776% |
| 追加窗 | L28-ALL | LB | Current | −0.54996% | −0.54525% | −0.54055% | −0.54819% |
| 追加窗 | L28-ALL | RA | Current | −0.45127% | −0.44794% | −0.44389% | −0.44993% |
| 主窗 | B56-ALL | LB | Current | −0.73543% | −0.72712% | −0.72466% | −0.73305% |
| 主窗 | B56-ALL | RA | Current | −0.37934% | −0.38020% | −0.37715% | −0.37918% |
| 补窗 | B56-ALL | LB | Current | −0.78208% | −0.77820% | −0.77407% | −0.78059% |
| 补窗 | B56-ALL | RA | Current | −0.45177% | −0.44478% | −0.43866% | −0.44926% |
| 追加窗 | B56-ALL | LB | Current | −0.62547% | −0.62095% | −0.61572% | −0.62369% |
| 追加窗 | B56-ALL | RA | Current | −0.49585% | −0.49196% | −0.48750% | −0.49432% |
| 主窗 | Pr-ALL | LB | Current | −0.74204% | −0.73414% | −0.73135% | −0.73972% |
| 主窗 | Pr-ALL | LB | R-ALL | −0.01597% | −0.01612% | −0.01579% | −0.01597% |
| 主窗 | Pr-ALL | RA | Current | −0.37833% | −0.37916% | −0.37601% | −0.37814% |
| 主窗 | Pr-ALL | RA | R-ALL | −0.00141% | −0.00135% | −0.00136% | −0.00139% |
| 补窗 | Pr-ALL | LB | Current | −0.78933% | −0.78527% | −0.78095% | −0.78778% |
| 补窗 | Pr-ALL | LB | R-ALL | −0.00264% | −0.00262% | −0.00261% | −0.00263% |
| 补窗 | Pr-ALL | RA | Current | −0.44715% | −0.43997% | −0.43375% | −0.44458% |
| 补窗 | Pr-ALL | RA | R-ALL | −0.01997% | −0.01960% | −0.01915% | −0.01982% |
| 追加窗 | Pr-ALL | LB | Current | −0.62752% | −0.62282% | −0.61703% | −0.62562% |
| 追加窗 | Pr-ALL | LB | R-ALL | −0.00417% | −0.00406% | −0.00376% | −0.00411% |
| 追加窗 | Pr-ALL | RA | Current | −0.48915% | −0.48532% | −0.48082% | −0.48763% |
| 追加窗 | Pr-ALL | RA | R-ALL | −0.01239% | −0.01204% | −0.01182% | −0.01228% |

## 2026-12-27 · SF1 冻结 R1 SplitFlag 查表级交叉

LB_HIGH 32 帧、RA_HIGH 33 帧，各窗口配置内两片等权，QP22/27/32/37。主窗为 BQMall、Johnny。补窗 LB 为 BasketballDrill、FourPeople，RA 为 RaceHorsesC、BlowingBubbles。追加窗 LB 为 BasketballDrill、Johnny，RA 为 BasketballDrill、PartyScene。主窗与补窗各 214 模式，追加窗 47 模式，合计 7,600 条整数重放记录。没有补值，未做全帧。

[来源与定义](results/atg_e10_mixed/sf1/README.md) · [逐点记录](results/atg_e10_mixed/sf1/rd.csv) · [直接比较](results/atg_e10_mixed/sf1/rd_direct.csv) · [分块对照](results/atg_e10_mixed/sf1/factor_direct.csv)

| 窗口 | 方法 | 配置 | 参考 | Y | U | V | 6∶1∶1 |
|---|---|---|---|---:|---:|---:|---:|
| 主窗 | A | LB | Current | −0.46295% | −0.45591% | −0.45409% | −0.46096% |
| 主窗 | A | RA | Current | −0.14074% | −0.14091% | −0.14062% | −0.14074% |
| 补窗 | A | LB | Current | −0.43700% | −0.43354% | −0.43072% | −0.43578% |
| 补窗 | A | RA | Current | −0.25363% | −0.24858% | −0.24523% | −0.25195% |
| 主窗 | B | LB | Current | −0.21895% | −0.21677% | −0.21551% | −0.21825% |
| 主窗 | B | RA | Current | −0.20753% | −0.20824% | −0.20473% | −0.20727% |
| 补窗 | B | LB | Current | −0.24994% | −0.24801% | −0.24541% | −0.24913% |
| 补窗 | B | RA | Current | −0.14045% | −0.13859% | −0.13641% | −0.13971% |
| 主窗 | C | LB | Current | −0.54152% | −0.53435% | −0.53190% | −0.53942% |
| 主窗 | C | RA | Current | −0.31012% | −0.31108% | −0.30688% | −0.30984% |
| 补窗 | C | LB | Current | −0.55262% | −0.54845% | −0.54418% | −0.55104% |
| 补窗 | C | RA | Current | −0.32748% | −0.32209% | −0.31729% | −0.32553% |
| 主窗 | T7 | LB | Current | −0.54599% | −0.53864% | −0.53615% | −0.54384% |
| 主窗 | T7 | RA | Current | −0.31287% | −0.31381% | −0.30988% | −0.31262% |
| 补窗 | T7 | LB | Current | −0.54923% | −0.54478% | −0.54052% | −0.54758% |
| 补窗 | T7 | RA | Current | −0.34281% | −0.33697% | −0.33184% | −0.34071% |
| 主窗 | T9 | LB | Current | −0.55204% | −0.54454% | −0.54197% | −0.54984% |
| 主窗 | T9 | RA | Current | −0.31119% | −0.31210% | −0.30824% | −0.31093% |
| 补窗 | T9 | LB | Current | −0.55799% | −0.55379% | −0.54946% | −0.55640% |
| 补窗 | T9 | RA | Current | −0.34742% | −0.34179% | −0.33679% | −0.34539% |
| 主窗 | U6 | LB | Current | −0.55401% | −0.54656% | −0.54398% | −0.55182% |
| 主窗 | U6 | LB | C | −0.01256% | −0.01227% | −0.01214% | −0.01247% |
| 主窗 | U6 | RA | Current | −0.31552% | −0.31648% | −0.31241% | −0.31525% |
| 主窗 | U6 | RA | C | −0.00541% | −0.00541% | −0.00555% | −0.00543% |
| 补窗 | U6 | LB | Current | −0.55323% | −0.54922% | −0.54504% | −0.55171% |
| 补窗 | U6 | LB | C | −0.00061% | −0.00078% | −0.00087% | −0.00067% |
| 补窗 | U6 | RA | Current | −0.34936% | −0.34349% | −0.33826% | −0.34724% |
| 补窗 | U6 | RA | C | −0.02196% | −0.02147% | −0.02105% | −0.02179% |
| 追加窗 | A | LB | Current | −0.32009% | −0.31619% | −0.31244% | −0.31864% |
| 追加窗 | A | RA | Current | −0.25929% | −0.25752% | −0.25503% | −0.25853% |
| 追加窗 | B | LB | Current | −0.21369% | −0.21261% | −0.20994% | −0.21308% |
| 追加窗 | B | RA | Current | −0.19807% | −0.19704% | −0.19464% | −0.19751% |
| 追加窗 | C | LB | Current | −0.44309% | −0.43923% | −0.43391% | −0.44146% |
| 追加窗 | C | RA | Current | −0.38064% | −0.37812% | −0.37398% | −0.37949% |
| 追加窗 | T7 | LB | Current | −0.43318% | −0.42942% | −0.42506% | −0.43170% |
| 追加窗 | T7 | RA | Current | −0.38335% | −0.38052% | −0.37625% | −0.38211% |
| 追加窗 | T9 | LB | Current | −0.44411% | −0.44020% | −0.43499% | −0.44248% |
| 追加窗 | T9 | RA | Current | −0.38694% | −0.38400% | −0.37991% | −0.38569% |
| 追加窗 | U6 | LB | Current | −0.44668% | −0.44269% | −0.43737% | −0.44502% |
| 追加窗 | U6 | LB | C | −0.00360% | −0.00348% | −0.00347% | −0.00357% |
| 追加窗 | U6 | RA | Current | −0.39339% | −0.39038% | −0.38605% | −0.39210% |
| 追加窗 | U6 | RA | C | −0.01280% | −0.01230% | −0.01212% | −0.01265% |

## 2026-12-27 · FD2 冻结 R1 的六项与细项测试

主窗为 BQMall、Johnny，补窗 LB 为 BasketballDrill、FourPeople，RA 为 RaceHorsesC、BlowingBubbles。LB_HIGH 32 帧、RA_HIGH 33 帧，各 QP22、27、32、37。冻结权值 210 模式与另列的后验 X7 共 6,752 个整数重放点，均有四点，无补值。原生短验为 X3、X5、X7 各 LB 5 帧、RA 41 帧的 128×128 片段。未做正式全帧。

[211 模式与来源](results/atg_e10_mixed/fd2/README.md) · [主窗明细](results/atg_e10_mixed/fd2/points.csv) · [补窗明细](results/atg_e10_mixed/fd2/hold_detail.csv) · [X7 明细](results/atg_e10_mixed/fd2/x7_points.csv)

| 窗口 | 模式 | 配置 | 参考 | Y | U | V | 6∶1∶1 |
|---|---|---|---|---:|---:|---:|---:|
| 主窗 | A-六项 | LB | Current | −1.1869% | −1.1779% | −1.1757% | −1.1844% |
| 主窗 | A-六项 | RA | Current | −0.2962% | −0.2959% | −0.2968% | −0.2963% |
| 主窗 | B-六项 | LB | Current | −0.9166% | −0.9155% | −0.9105% | −0.9157% |
| 主窗 | B-六项 | RA | Current | −0.8630% | −0.8641% | −0.8586% | −0.8626% |
| 主窗 | C-六项 | LB | Current | −1.6709% | −1.6611% | −1.6565% | −1.6679% |
| 主窗 | C-六项 | RA | Current | −1.0277% | −1.0286% | −1.0240% | −1.0273% |
| 主窗 | X3 | LB | Current | −1.6991% | −1.6892% | −1.6830% | −1.6958% |
| 主窗 | X3 | RA | Current | −1.0916% | −1.0927% | −1.0874% | −1.0912% |
| 主窗 | X5 | LB | Current | −1.7062% | −1.6963% | −1.6899% | −1.7029% |
| 主窗 | X5 | RA | Current | −1.0947% | −1.0959% | −1.0903% | −1.0943% |
| 主窗 | X7 | LB | Current | −1.7081% | −1.6988% | −1.6932% | −1.7051% |
| 主窗 | X7 | RA | Current | −1.0536% | −1.0546% | −1.0495% | −1.0532% |
| 补窗 | A-六项 | LB | Current | −1.2229% | −1.2175% | −1.2141% | −1.2211% |
| 补窗 | A-六项 | RA | Current | −0.4979% | −0.4909% | −0.4868% | −0.4957% |
| 补窗 | B-六项 | LB | Current | −1.0670% | −1.0641% | −1.0567% | −1.0653% |
| 补窗 | B-六项 | RA | Current | −0.5250% | −0.5214% | −0.5148% | −0.5232% |
| 补窗 | C-六项 | LB | Current | −1.8901% | −1.8842% | −1.8763% | −1.8877% |
| 补窗 | C-六项 | RA | Current | −0.8086% | −0.8010% | −0.7938% | −0.8058% |
| 补窗 | X3 | LB | Current | −1.8862% | −1.8798% | −1.8705% | −1.8834% |
| 补窗 | X3 | RA | Current | −0.8808% | −0.8718% | −0.8622% | −0.8773% |
| 补窗 | X5 | LB | Current | −1.8869% | −1.8805% | −1.8712% | −1.8841% |
| 补窗 | X5 | RA | Current | −0.8830% | −0.8740% | −0.8644% | −0.8795% |
| 补窗 | X7 | LB | Current | −1.9163% | −1.9099% | −1.9011% | −1.9136% |
| 补窗 | X7 | RA | Current | −0.8447% | −0.8356% | −0.8263% | −0.8413% |

## 2026-12-27 · FD1 三组原表按族拆解复核

BQMall、Johnny，LB_HIGH 32 帧，RA_HIGH 33 帧，QP 22/27/32/37。三组各 16 点均恢复 M1 原始文件。完整及六项合开 96 条独立解码、3,120 帧重建一致。[逐点与对照](results/atg_e10_mixed/fd1/README.md)

| 模型 | 配置 | 重组方式 | 参考 | Y | U | V | 6∶1∶1 |
|---|---|---|---|---:|---:|---:|---:|
| VRM-L-M1 | LB | SIX | Current | −1.2413% | −1.2320% | −1.2287% | −1.2385% |
| VRM-L-M1 | LB | JOIN7 | Current | −1.4245% | −1.4151% | −1.4105% | −1.4216% |
| VRM-L-M1 | RA | SIX | Current | −0.3562% | −0.3564% | −0.3558% | −0.3562% |
| VRM-L-M1 | RA | JOIN7 | Current | −0.3813% | −0.3816% | −0.3811% | −0.3813% |
| W1 | LB | SIX | Current | −1.0132% | −1.0119% | −1.0042% | −1.0119% |
| W1 | LB | JOIN7 | Current | −1.3175% | −1.3165% | −1.3052% | −1.3159% |
| W1 | RA | SIX | Current | −0.8163% | −0.8171% | −0.8121% | −0.8159% |
| W1 | RA | JOIN7 | Current | −0.9689% | −0.9693% | −0.9624% | −0.9682% |
| J3-Add-M1 | LB | SIX | Current | −1.8134% | −1.8040% | −1.7962% | −1.8101% |
| J3-Add-M1 | LB | JOIN7 | Current | −2.2173% | −2.2066% | −2.1961% | −2.2133% |
| J3-Add-M1 | RA | SIX | Current | −1.0692% | −1.0700% | −1.0658% | −1.0689% |
| J3-Add-M1 | RA | JOIN7 | Current | −1.2403% | −1.2408% | −1.2367% | −1.2399% |

## 2026-12-27 · NL1 与 NL4 族级查表消融

NL1 四族 288 版，NL4 末位置补充 70 版。LB_HIGH 各 32 帧、RA_HIGH 各 33 帧，BQMall 和 Johnny 四点等权。固定决策整数重放，5,728 个候选点齐全。各版原生抽查两配置三帧前缀。另有原生裁剪验证及部分版本整窗计时。无全帧，未补点。

| 版本 | 配置 | 参考 | Y | U | V | 6∶1∶1 |
|---|---|---|---:|---:|---:|---:|
| N6-全01 | LB | Current | -0.4266% | -0.4226% | -0.4204% | -0.4253% |
| N6-全01 | RA | Current | -0.2056% | -0.2057% | -0.2047% | -0.2055% |
| N2-全01 | LB | Current | -0.3121% | -0.3114% | -0.3116% | -0.3120% |
| N2-全01 | RA | Current | -0.1044% | -0.1043% | -0.1046% | -0.1044% |
| N5-全01 | LB | Current | -0.0776% | -0.0781% | -0.0788% | -0.0778% |
| N5-全01 | RA | Current | -0.1413% | -0.1414% | -0.1422% | -0.1414% |
| N3-全01 | LB | Current | -0.0890% | -0.0890% | -0.0883% | -0.0889% |
| N3-全01 | RA | Current | -0.1430% | -0.1433% | -0.1419% | -0.1429% |
| N4-全03 | LB | Current | -0.1935% | -0.1964% | -0.1962% | -0.1942% |
| N4-全03 | RA | Current | -0.2883% | -0.2884% | -0.2894% | -0.2885% |

[本次结果目录](results/atg_e10_mixed/nl1/README.md) · [分量及逐片结果](results/atg_e10_mixed/nl1/results.csv) · [逐 QP 数据](results/atg_e10_mixed/nl1/points.csv) · [原组三同族比较](results/atg_e10_mixed/nl1/acceptance.csv)

## 2026-12-27 · 近五轮 N1 与 N4 消融结果索引

[版本与直接比较](results/atg_e10_mixed/recent_ablations/README.md)覆盖 N1-V3～V6、N4-V2。327 条既有记录，LB_HIGH 32 帧及 RA_HIGH 33 帧，BQMall、Johnny 各四点，合计 5,232 点。各轮分量及 6∶1∶1 沿用原记录，未新增测试或补点。

## 2026-12-27 · N1-V6 五项技术与参考图位宽

2026-12-27　重训练 Current。N1-V5 38P 为技术参照。N1 仅编码树划分。LB_HIGH 32 帧、RA_HIGH 33 帧，QP 22、27、32、37。各片分量独立积分，6∶1∶1，两片等权。固定路径整数重放与原生解码逐帧核验。主窗 BQMall 和 Johnny，LB 从 64 起，RA 分别从 256、64 起。49 个版本 784 个实验流，另有 16 个 Current 点。补充 LB 为 BasketballDrill、FourPeople，RA 为 RaceHorsesC、BlowingBubbles（D 类），12 个模型加 5 个追加模型。无补点，无正式全帧。

[逐版本](results/atg_e10_mixed/n1v6/display.csv) · [逐点](results/atg_e10_mixed/n1v6/points.csv) · [逐片](results/atg_e10_mixed/n1v6/curves.csv) · [逐 QP](results/atg_e10_mixed/n1v6/qp.csv) · [补充点](results/atg_e10_mixed/n1v6/hold_points.csv) · [追加复核](results/atg_e10_mixed/n1v6/extra_points.csv) · [计时](results/atg_e10_mixed/n1v6/timing.csv) · [来源及完整性](results/atg_e10_mixed/n1v6/README.md)

主窗架构与标签位宽，各项对 Current。

| 模式 | 组合 | 配置 | Y | U | V | 6∶1∶1 | 解码比 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 31 | SFRTH_8 | LB | −0.7850% | −0.7761% | −0.7731% | −0.7824% | 102.32% |
| 31 | SFRTH_8 | RA | −0.4289% | −0.4298% | −0.4267% | −0.4287% | 99.85% |
| 35 | SFRTH_4 | LB | −0.7744% | −0.7659% | −0.7631% | −0.7719% | 102.99% |
| 35 | SFRTH_4 | RA | −0.4204% | −0.4213% | −0.4183% | −0.4203% | 100.32% |
| 38 | SFRTH_2 | LB | −0.7444% | −0.7360% | −0.7334% | −0.7420% | 101.09% |
| 38 | SFRTH_2 | RA | −0.4075% | −0.4084% | −0.4052% | −0.4073% | 100.06% |
| 27 | SFTH | LB | −0.7184% | −0.7105% | −0.7079% | −0.7161% | 101.98% |
| 27 | SFTH | RA | −0.4016% | −0.4026% | −0.3994% | −0.4015% | 100.75% |
| 23 | SFRH_8 | LB | −0.4812% | −0.4771% | −0.4761% | −0.4800% | 100.96% |
| 23 | SFRH_8 | RA | −0.3712% | −0.3721% | −0.3693% | −0.3711% | 100.98% |
| 34 | SFRH_4 | LB | −0.4759% | −0.4713% | −0.4701% | −0.4746% | 100.33% |
| 34 | SFRH_4 | RA | −0.3458% | −0.3466% | −0.3442% | −0.3457% | 100.13% |
| 37 | SFRH_2 | LB | −0.4240% | −0.4205% | −0.4194% | −0.4230% | 100.52% |
| 37 | SFRH_2 | RA | −0.3301% | −0.3309% | −0.3279% | −0.3299% | 100.98% |
| 19 | SFH | LB | −0.3151% | −0.3131% | −0.3116% | −0.3144% | 101.18% |
| 19 | SFH | RA | −0.2769% | −0.2776% | −0.2749% | −0.2767% | 100.46% |
| 11 | SFT | LB | −0.7433% | −0.7349% | −0.7320% | −0.7409% | 101.45% |
| 11 | SFT | RA | −0.4104% | −0.4114% | −0.4081% | −0.4102% | 101.46% |

独立教师单开及删项，各项对 Current。前缀 I 表示输入受限的教师。

| 模式 | 组合 | 配置 | Y | U | V | 6∶1∶1 | 解码比 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 101 | I-S | LB | −0.2947% | −0.2925% | −0.2915% | −0.2940% | 100.31% |
| 101 | I-S | RA | −0.2398% | −0.2405% | −0.2378% | −0.2396% | 100.06% |
| 102 | I-F | LB | −0.1143% | −0.1142% | −0.1136% | −0.1142% | 99.99% |
| 102 | I-F | RA | −0.1090% | −0.1093% | −0.1084% | −0.1090% | 99.65% |
| 104 | I-R_8 | LB | −0.2843% | −0.2816% | −0.2819% | −0.2837% | 101.33% |
| 104 | I-R_8 | RA | −0.1579% | −0.1581% | −0.1574% | −0.1578% | 99.21% |
| 108 | I-T | LB | −0.5733% | −0.5659% | −0.5637% | −0.5712% | 100.74% |
| 108 | I-T | RA | −0.1864% | −0.1866% | −0.1865% | −0.1865% | 100.56% |
| 116 | I-H | LB | −0.0844% | −0.0832% | −0.0831% | −0.0841% | 99.18% |
| 116 | I-H | RA | −0.0527% | −0.0530% | −0.0524% | −0.0527% | 99.89% |
| 130 | I-FRTH_8 | LB | −0.7141% | −0.7058% | −0.7037% | −0.7118% | 101.95% |
| 130 | I-FRTH_8 | RA | −0.3304% | −0.3311% | −0.3291% | −0.3303% | 101.29% |
| 129 | I-SRTH_8 | LB | −0.7629% | −0.7535% | −0.7511% | −0.7603% | 101.50% |
| 129 | I-SRTH_8 | RA | −0.4040% | −0.4049% | −0.4021% | −0.4039% | 99.94% |
| 127 | I-SFTH | LB | −0.7462% | −0.7373% | −0.7343% | −0.7436% | 102.28% |
| 127 | I-SFTH | RA | −0.4035% | −0.4043% | −0.4014% | −0.4033% | 100.73% |
| 123 | I-SFRH_8 | LB | −0.4982% | −0.4931% | −0.4924% | −0.4969% | 101.34% |
| 123 | I-SFRH_8 | RA | −0.3792% | −0.3800% | −0.3772% | −0.3790% | 100.05% |
| 115 | I-SFRT_8 | LB | −0.7707% | −0.7619% | −0.7591% | −0.7682% | 100.97% |
| 115 | I-SFRT_8 | RA | −0.4291% | −0.4299% | −0.4267% | −0.4289% | 100.51% |
| 119 | I-SFH | LB | −0.3212% | −0.3186% | −0.3171% | −0.3204% | 100.74% |
| 119 | I-SFH | RA | −0.2744% | −0.2751% | −0.2725% | −0.2743% | 99.98% |

## 2026-12-27 · N1-V5 原组 3 划分族独立重训

2026-12-27　重训练 Current。N1 仅编码树划分。LB_HIGH 32 帧、RA_HIGH 33 帧，QP 22、27、32、37。每片各分量独立积分，6∶1∶1，两片等权。固定路径整数重放与原生解码逐帧核验。主窗 BQMall、Johnny，LB 从 64 起，RA 分别从 256、64 起。50 个实验标识，21 和 30 参数相同。补充窗 LB 为 BasketballDrill、FourPeople，RA 为 RaceHorsesC、BlowingBubbles（D 类）。另列 16 个与原 M1 拟合重叠的对照点。无补点，无正式全帧。

[组合](results/atg_e10_mixed/n1v5/display.csv) · [逐点](results/atg_e10_mixed/n1v5/points.csv) · [逐片](results/atg_e10_mixed/n1v5/curves.csv) · [逐 QP](results/atg_e10_mixed/n1v5/qp.csv) · [补充](results/atg_e10_mixed/n1v5/hold_points.csv) · [旧拟合内](results/atg_e10_mixed/n1v5/extra_points.csv) · [解码时间](results/atg_e10_mixed/n1v5/timing.csv) · [证据](results/atg_e10_mixed/n1v5/README.md)

主窗各项均对 Current。P 与 C 为同参数普通和紧凑发布工程。

| 版本 | 配置 | Y | U | V | 6∶1∶1 | 解码比 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Original 原组 3 单开 | LB | −0.7787% | −0.7702% | −0.7666% | −0.7761% | 103.31% |
| Original 原组 3 单开 | RA | −0.4087% | −0.4095% | −0.4064% | −0.4085% | 102.07% |
| 01 同权值专用实现 | LB | −0.7787% | −0.7702% | −0.7666% | −0.7761% | 102.23% |
| 01 同权值专用实现 | RA | −0.4087% | −0.4095% | −0.4064% | −0.4085% | 100.78% |
| R1 | LB | −0.7262% | −0.7181% | −0.7157% | −0.7239% | 102.62% |
| R1 | RA | −0.3769% | −0.3778% | −0.3746% | −0.3767% | 101.43% |
| Rich | LB | −0.7573% | −0.7487% | −0.7458% | −0.7548% | 102.18% |
| Rich | RA | −0.4282% | −0.4291% | −0.4257% | −0.4280% | 103.26% |
| FreshY | LB | −0.7752% | −0.7666% | −0.7640% | −0.7728% | 102.49% |
| FreshY | RA | −0.4084% | −0.4091% | −0.4066% | −0.4082% | 101.05% |
| 38P | LB | −0.7850% | −0.7761% | −0.7731% | −0.7824% | 101.05% |
| 38P | RA | −0.4289% | −0.4298% | −0.4267% | −0.4287% | 101.07% |
| 38C | LB | −0.7850% | −0.7761% | −0.7731% | −0.7824% | 102.57% |
| 38C | RA | −0.4289% | −0.4298% | −0.4267% | −0.4287% | 101.21% |
| 45P | LB | −0.7815% | −0.7727% | −0.7697% | −0.7789% | 102.01% |
| 45P | RA | −0.4336% | −0.4346% | −0.4310% | −0.4334% | 100.99% |
| 45C | LB | −0.7815% | −0.7727% | −0.7697% | −0.7789% | 102.25% |
| 45C | RA | −0.4336% | −0.4346% | −0.4310% | −0.4334% | 100.08% |

其他窗对 Current。未测时间。

| 范围 | 版本 | 配置 | Y | U | V | 6∶1∶1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 补充 | M1 | LB | −0.8052% | −0.8009% | −0.7967% | −0.8036% |
| 旧版拟合内 | M1 | LB | −0.7064% | −0.7017% | −0.6952% | −0.7044% |
| 补充 | R1 | LB | −0.7867% | −0.7827% | −0.7784% | −0.7852% |
| 旧版拟合内 | R1 | LB | −0.6234% | −0.6188% | −0.6133% | −0.6215% |
| 补充 | CoverageY | LB | −0.8127% | −0.8085% | −0.8044% | −0.8111% |
| 旧版拟合内 | CoverageY | LB | −0.6147% | −0.6101% | −0.6056% | −0.6130% |
| 补充 | M1 | RA | −0.4728% | −0.4658% | −0.4596% | −0.4703% |
| 旧版拟合内 | M1 | RA | −0.6141% | −0.6103% | −0.6048% | −0.6125% |
| 补充 | R1 | RA | −0.4273% | −0.4205% | −0.4147% | −0.4248% |
| 旧版拟合内 | R1 | RA | −0.4768% | −0.4733% | −0.4691% | −0.4754% |
| 补充 | CoverageY | RA | −0.4644% | −0.4566% | −0.4499% | −0.4616% |
| 旧版拟合内 | CoverageY | RA | −0.4999% | −0.4962% | −0.4911% | −0.4983% |

## 2026-12-27 · N1-V4 SplitFlag

2026-12-27　重训练 Current。BQMall 与 Johnny，LB_HIGH 32 帧均从 64 起，RA_HIGH 33 帧分别从 256 和 64 起，Johnny RA 为补充窗。QP 22、27、32、37，两片等权。BVI-DVC 独立拟合，100 个版本共 1,600 点，另有 16 个 Current 点和复用 ER1 的 96 个点。固定路径整数重放及逐帧原生解码哈希。无补点、无正式全帧。

[全部组合](results/atg_e10_mixed/n1v4/display.csv) · [逐点](results/atg_e10_mixed/n1v4/points.csv) · [逐片](results/atg_e10_mixed/n1v4/curves.csv) · [逐 QP](results/atg_e10_mixed/n1v4/qp.csv) · [增量](results/atg_e10_mixed/n1v4/increments.csv) · [解码时间](results/atg_e10_mixed/n1v4/timing.csv) · [证据](results/atg_e10_mixed/n1v4/README.md)

下表各项均对 Current。

| 版本 | 宏值 | 配置 | Y | U | V | 6∶1∶1 | 解码比 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Old_ALL_B | 620 | LB | −0.6607% | −0.6515% | −0.6504% | −0.6582% | 100.26% |
| Old_ALL_B | 620 | RA | −0.3663% | −0.3672% | −0.3643% | −0.3662% | 99.44% |
| Q8_ALL_B | 120 | LB | −0.6606% | −0.6514% | −0.6504% | −0.6582% | 100.68% |
| Q8_ALL_B | 120 | RA | −0.3671% | −0.3679% | −0.3650% | −0.3669% | 99.51% |
| Q8_ALL_F | 121 | LB | −0.6900% | −0.6810% | −0.6796% | −0.6876% | 101.33% |
| Q8_ALL_F | 121 | RA | −0.3977% | −0.3985% | −0.3955% | −0.3975% | 101.81% |
| Q8_ALL_FHA | 127 | LB | −0.7010% | −0.6917% | −0.6901% | −0.6985% | 100.55% |
| Q8_ALL_FHA | 127 | RA | −0.3914% | −0.3922% | −0.3891% | −0.3912% | 101.03% |
| Q4_ALL_B | 220 | LB | −0.6729% | −0.6636% | −0.6624% | −0.6704% | 101.01% |
| Q4_ALL_B | 220 | RA | −0.3684% | −0.3691% | −0.3666% | −0.3682% | 100.15% |
| Q4_ALL_F | 221 | LB | −0.7027% | −0.6937% | −0.6920% | −0.7003% | 100.41% |
| Q4_ALL_F | 221 | RA | −0.3984% | −0.3992% | −0.3960% | −0.3982% | 101.37% |
| Q4_ALL_FH | 223 | LB | −0.6965% | −0.6880% | −0.6866% | −0.6942% | 102.20% |
| Q4_ALL_FH | 223 | RA | −0.4081% | −0.4090% | −0.4058% | −0.4079% | 100.44% |
| Q4_ALL_FHA | 227 | LB | −0.7120% | −0.7027% | −0.7010% | −0.7095% | 102.63% |
| Q4_ALL_FHA | 227 | RA | −0.3965% | −0.3973% | −0.3943% | −0.3963% | 99.65% |
| Q4fix_ALL_FHA | 327 | LB | −0.6982% | −0.6891% | −0.6875% | −0.6957% | 100.86% |
| Q4fix_ALL_FHA | 327 | RA | −0.3898% | −0.3907% | −0.3875% | −0.3896% | 99.40% |
| Q4w_ALL_FHA | 427 | LB | −0.7130% | −0.7038% | −0.7022% | −0.7105% | 102.26% |
| Q4w_ALL_FHA | 427 | RA | −0.4021% | −0.4030% | −0.3999% | −0.4020% | 100.59% |
| Tree_ALL_FHA | 527 | LB | −0.7835% | −0.7739% | −0.7719% | −0.7808% | 110.51% |
| Tree_ALL_FHA | 527 | RA | −0.4538% | −0.4548% | −0.4512% | −0.4536% | 105.72% |

## 2026-12-27 · N1-V3 编码树划分

2026-12-27　原始重训练 Current。BQMall 与 Johnny，LB_HIGH 32 帧各从 64 起，RA_HIGH 33 帧分别从 256 和 64 起，QP 22、27、32、37，两片等权。H、L 各 31 个非空子集和公共条件对照，共 64 个候选、1,024 点。固定路径整数重放及普通解码逐帧哈希。另复用前轮同窗点。无补点、无正式全帧。

[全部组合](results/atg_e10_mixed/n1v3/display.csv) · [逐点](results/atg_e10_mixed/n1v3/points.csv) · [逐片](results/atg_e10_mixed/n1v3/curves.csv) · [逐 QP](results/atg_e10_mixed/n1v3/qp.csv) · [增量](results/atg_e10_mixed/n1v3/increments.csv) · [解码时间](results/atg_e10_mixed/n1v3/timing.csv) · [证据](results/atg_e10_mixed/n1v3/README.md)

下表各项均对 Current。

| 版本 | 宏值 | 配置 | Y | U | V | 6∶1∶1 | 解码比 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| H_SPV | 11 | LB | −0.7253% | −0.7164% | −0.7143% | −0.7228% | 112.49% |
| H_SPV | 11 | RA | −0.3883% | −0.3891% | −0.3862% | −0.3881% | 106.25% |
| H_SPRV | 15 | LB | −0.7559% | −0.7464% | −0.7444% | −0.7533% | 112.99% |
| H_SPRV | 15 | RA | −0.3989% | −0.3997% | −0.3974% | −0.3989% | 107.08% |
| H_SPRVJ | 31 | LB | −0.7762% | −0.7665% | −0.7644% | −0.7735% | 113.97% |
| H_SPRVJ | 31 | RA | −0.3906% | −0.3913% | −0.3891% | −0.3905% | 107.78% |
| L_SP | 35 | LB | −0.2347% | −0.2324% | −0.2317% | −0.2340% | 100.51% |
| L_SP | 35 | RA | −0.2106% | −0.2113% | −0.2094% | −0.2105% | 100.00% |
| L_SV | 41 | LB | −0.5795% | −0.5720% | −0.5708% | −0.5775% | 101.34% |
| L_SV | 41 | RA | −0.3281% | −0.3289% | −0.3261% | −0.3280% | 99.63% |
| L_SPV | 43 | LB | −0.6336% | −0.6252% | −0.6235% | −0.6313% | 101.22% |
| L_SPV | 43 | RA | −0.3450% | −0.3458% | −0.3436% | −0.3449% | 100.31% |
| L_SPRV | 47 | LB | −0.6753% | −0.6660% | −0.6650% | −0.6728% | 101.02% |
| L_SPRV | 47 | RA | −0.3595% | −0.3603% | −0.3577% | −0.3594% | 101.11% |
| L_SPRVJ | 63 | LB | −0.6607% | −0.6515% | −0.6504% | −0.6582% | 101.33% |
| L_SPRVJ | 63 | RA | −0.3663% | −0.3672% | −0.3643% | −0.3662% | 100.17% |

## 2026-12-26 · N4-V2 末非零位置

2026-12-26　原始重训练 Current。BQMall 与 Johnny，LB_HIGH 32 帧各从 64 起，RA_HIGH 33 帧分别从 256 和 64 起，QP 22、27、32、37，两片等权。H、L 各 31 个非空子集和公共条件对照，共 64 个候选、1,024 点。固定路径整数重放及普通解码逐帧哈希。另复用前轮同窗点。无补点、无正式全帧。

[全部组合](results/atg_e10_mixed/n4v2/display.csv) · [逐点](results/atg_e10_mixed/n4v2/points.csv) · [逐片](results/atg_e10_mixed/n4v2/curves.csv) · [逐 QP](results/atg_e10_mixed/n4v2/qp.csv) · [增量](results/atg_e10_mixed/n4v2/increments.csv) · [解码时间](results/atg_e10_mixed/n4v2/timing.csv) · [证据](results/atg_e10_mixed/n4v2/README.md)

下表各项均对 Current。

| 版本 | 宏值 | 配置 | Y | U | V | 6∶1∶1 | 解码比 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| H_FC | 5 | LB | −0.1392% | −0.1407% | −0.1403% | −0.1395% | 106.92% |
| H_FC | 5 | RA | −0.2396% | −0.2398% | −0.2400% | −0.2396% | 106.47% |
| H_FOC | 7 | LB | −0.1618% | −0.1637% | −0.1636% | −0.1622% | 106.14% |
| H_FOC | 7 | RA | −0.2561% | −0.2563% | −0.2569% | −0.2562% | 103.56% |
| H_FOCTP | 31 | LB | −0.1698% | −0.1723% | −0.1723% | −0.1704% | 107.26% |
| H_FOCTP | 31 | RA | −0.2740% | −0.2742% | −0.2753% | −0.2742% | 103.80% |
| L_FC | 37 | LB | −0.1018% | −0.1031% | −0.1028% | −0.1021% | 100.26% |
| L_FC | 37 | RA | −0.1927% | −0.1929% | −0.1932% | −0.1928% | 101.98% |
| L_FOC | 39 | LB | −0.1078% | −0.1095% | −0.1099% | −0.1083% | 99.98% |
| L_FOC | 39 | RA | −0.1967% | −0.1969% | −0.1977% | −0.1968% | 99.24% |
| L_FOCTP | 63 | LB | −0.1225% | −0.1244% | −0.1244% | −0.1230% | 99.88% |
| L_FOCTP | 63 | RA | −0.2098% | −0.2099% | −0.2113% | −0.2100% | 100.36% |

## 2026-12-26 · ER1 固定表与开放预算

2026-12-26　BQMall、Johnny，各配置两片等权。重训练 Current，LB_HIGH 从 64 起 32 帧，RA_HIGH 分别从 256 和 64 起 33 帧，QP 22、27、32、37。新增 93 个版本各 16 个候选点，完整整数重放与普通解码逐帧核验。附前轮 6 个版本的 96 点，共 1,584 点，834 组分配置直接对照。无补点。裁剪复编码不计入 BD-rate，无正式全帧。

[数据索引](results/atg_e10_mixed/er1/README.md) · [完整对照](results/atg_e10_mixed/er1/summary.csv) · [逐片](results/atg_e10_mixed/er1/curves.csv) · [逐点](results/atg_e10_mixed/er1/points.csv) · [按 QP 替换](results/atg_e10_mixed/er1/qp.csv) · [计时](results/atg_e10_mixed/er1/timing.csv)

以下均对 Current，完整组 3 与六项范围分别列示。

| 模型 | 配置 | Y | U | V | 6∶1∶1 | 解码时间比 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| R0_G3_all | LB | −2.2173% | −2.2066% | −2.1961% | −2.2133% | 104.60% |
| R0_G3_all | RA | −1.2403% | −1.2408% | −1.2367% | −1.2399% | 102.58% |
| R1_G3_all | LB | −2.0210% | −2.0104% | −2.0034% | −2.0175% | 105.13% |
| R1_G3_all | RA | −1.2066% | −1.2075% | −1.2027% | −1.2062% | 102.87% |
| R0_G3_six | LB | −1.8134% | −1.8040% | −1.7962% | −1.8101% | 104.36% |
| R0_G3_six | RA | −1.0692% | −1.0700% | −1.0658% | −1.0689% | 101.54% |
| R1_G3_six | LB | −1.6709% | −1.6611% | −1.6565% | −1.6679% | 105.04% |
| R1_G3_six | RA | −1.0277% | −1.0286% | −1.0240% | −1.0273% | 102.23% |
| R2_six | LB | −2.1415% | −2.1331% | −2.1276% | −2.1387% | 182.82% |
| R2_six | RA | −1.4925% | −1.4942% | −1.4884% | −1.4922% | 144.90% |
| NT_six | LB | −1.2691% | −1.2699% | −1.2648% | −1.2687% | 167.23% |
| NT_six | RA | −1.2657% | −1.2672% | −1.2620% | −1.2654% | 138.74% |
| R3_six | LB | −1.2514% | −1.2496% | −1.2466% | −1.2506% | 106.70% |
| R3_six | RA | −1.0286% | −1.0299% | −1.0254% | −1.0284% | 102.92% |

## 2026-12-26 · NX-R1 五项任务

2026-12-26　BQMall 与 Johnny，LB_HIGH 32 帧，RA_HIGH 33 帧，QP22/27/32/37，两片等权。重训练 Current。五项分别拟合，123 个非空组合、5 个公共对照及 2 个根标志对照。各 16 个候选点，2,080 点按固定路径整数重放与普通解码核验。无补点，无正式全帧。

[数据索引](results/atg_e10_mixed/nx/README.md) · [逐片](results/atg_e10_mixed/nx/curves.csv) · [逐点](results/atg_e10_mixed/nx/points.csv) · [按 QP 替换](results/atg_e10_mixed/nx/qp.csv) · [计时](results/atg_e10_mixed/nx/clock_summary.csv)

| 任务 | 配置 | 全开组合 | Y | U | V | 6∶1∶1 | 解码时间比 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| N6 | LB | FIAMP | −0.1746% | −0.1729% | −0.1721% | −0.1741% | 100.85% |
| N6 | RA | FIAMP | −0.0935% | −0.0937% | −0.0931% | −0.0935% | 100.79% |
| N4 | LB | FOCTP | −0.0949% | −0.0965% | −0.0971% | −0.0954% | 100.34% |
| N4 | RA | FOCTP | −0.1579% | −0.1579% | −0.1591% | −0.1580% | 100.19% |
| N2 | LB | SPMV | −0.1921% | −0.1919% | −0.1918% | −0.1920% | 100.21% |
| N2 | RA | SPMV | −0.0483% | −0.0481% | −0.0492% | −0.0484% | 99.76% |
| N5 | LB | SLPGA | −0.0129% | −0.0134% | −0.0141% | −0.0131% | 100.46% |
| N5 | RA | SLPGA | −0.0760% | −0.0759% | −0.0767% | −0.0761% | 100.17% |
| N3 | LB | SFCP | −0.0363% | −0.0364% | −0.0365% | −0.0363% | 99.01% |
| N3 | RA | SFCP | −0.0707% | −0.0709% | −0.0704% | −0.0707% | 101.49% |

## 2026-12-26 · N1-R2 划分信息分支

2026-12-26　BQMall 和 Johnny。LB_HIGH 32 帧，RA_HIGH 33 帧，QP22/27/32/37，片名等权。每模型 16 点。原始重训练 Current。BVI-DVC 拟合 R2 的 32 个模型为固定路径整数重放及原生解码，历史拟合 R1 为整数重放。无补点，无正式全帧。

[全部组合分量](results/atg_e10_mixed/n1/README.md) · [逐片](results/atg_e10_mixed/n1/curves.csv) · [逐点](results/atg_e10_mixed/n1/bvi_points.csv) · [QP 替换](results/atg_e10_mixed/n1/qp.csv) · [计时](results/atg_e10_mixed/n1/clock_points.csv)

| 模型 | 配置 | Y | U | V | 6∶1∶1 | 解码时间比 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| S | LB | −0.1360% | −0.1347% | −0.1348% | −0.1357% | 100.34% |
| S | RA | −0.1568% | −0.1572% | −0.1554% | −0.1567% | 99.80% |
| P | LB | −0.0789% | −0.0778% | −0.0776% | −0.0786% | 99.63% |
| P | RA | −0.0604% | −0.0608% | −0.0600% | −0.0604% | 99.18% |
| R | LB | −0.2072% | −0.2048% | −0.2052% | −0.2066% | 99.89% |
| R | RA | −0.0911% | −0.0911% | −0.0912% | −0.0911% | 100.85% |
| V | LB | −0.4227% | −0.4162% | −0.4146% | −0.4209% | 100.96% |
| V | RA | −0.0805% | −0.0804% | −0.0814% | −0.0806% | 100.49% |
| J | LB | −0.3483% | −0.3434% | −0.3434% | −0.3471% | 101.86% |
| J | RA | −0.1081% | −0.1081% | −0.1084% | −0.1082% | 100.83% |
| SP | LB | −0.1896% | −0.1877% | −0.1869% | −0.1890% | 99.98% |
| SP | RA | −0.1714% | −0.1720% | −0.1702% | −0.1714% | 100.69% |
| SPV | LB | −0.5207% | −0.5135% | −0.5128% | −0.5188% | 101.30% |
| SPV | RA | −0.2864% | −0.2871% | −0.2848% | −0.2863% | 101.22% |
| SPRV | LB | −0.5911% | −0.5834% | −0.5819% | −0.5890% | 102.07% |
| SPRV | RA | −0.2946% | −0.2953% | −0.2926% | −0.2944% | 100.98% |
| SPRVJ | LB | −0.6002% | −0.5920% | −0.5905% | −0.5979% | 102.19% |
| SPRVJ | RA | −0.2902% | −0.2909% | −0.2890% | −0.2902% | 101.13% |

## 2026-12-26 · MA1 三组同语法任务

[分量与 6∶1∶1](results/atg_e10_mixed/ma1_cross/README.md) · [逐点](results/atg_e10_mixed/ma1_cross/points.csv) · [逐片](results/atg_e10_mixed/ma1_cross/curves.csv) · [逐 QP](results/atg_e10_mixed/ma1_cross/qp.csv)。BQMall、Johnny，LB_HIGH 32 帧、RA_HIGH 33 帧，QP22/27/32/37。重训练 Current 与三组 A8。新增 304 个范围点为整数重放与逐事件逆解，0 补点。

| 模型 | 配置 | 候选 | 参考 | Y | U | V | 6∶1∶1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| VRM-L | LB | N | Current | −0.9101% | −0.9035% | −0.9026% | −0.9084% |
| VRM-L | LB | O | Current | −0.5064% | −0.5038% | −0.5002% | −0.5053% |
| VRM-L | LB | full | Current | −1.4245% | −1.4151% | −1.4105% | −1.4216% |
| VRM-L | LB | Merge | Current | −0.3173% | −0.3145% | −0.3122% | −0.3163% |
| VRM-L | LB | NM | Current | −1.2413% | −1.2320% | −1.2287% | −1.2385% |
| VRM-L | LB | Q | Current | −0.1680% | −0.1679% | −0.1671% | −0.1679% |
| VRM-L | RA | N | Current | −0.2768% | −0.2770% | −0.2764% | −0.2768% |
| VRM-L | RA | O | Current | −0.0984% | −0.0986% | −0.0985% | −0.0985% |
| VRM-L | RA | full | Current | −0.3813% | −0.3816% | −0.3811% | −0.3813% |
| VRM-L | RA | Merge | Current | −0.0739% | −0.0740% | −0.0740% | −0.0739% |
| VRM-L | RA | NM | Current | −0.3562% | −0.3564% | −0.3558% | −0.3562% |
| VRM-L | RA | Q | Current | −0.0137% | −0.0138% | −0.0141% | −0.0138% |
| W1 | LB | N | Current | −0.8209% | −0.8205% | −0.8146% | −0.8201% |
| W1 | LB | O | Current | −0.4819% | −0.4810% | −0.4760% | −0.4811% |
| W1 | LB | full | Current | −1.3175% | −1.3165% | −1.3052% | −1.3159% |
| W1 | LB | Merge | Current | −0.1788% | −0.1781% | −0.1765% | −0.1784% |
| W1 | LB | NM | Current | −1.0132% | −1.0119% | −1.0042% | −1.0119% |
| W1 | LB | Q | Current | −0.2947% | −0.2947% | −0.2913% | −0.2943% |
| W1 | RA | N | Current | −0.7517% | −0.7524% | −0.7472% | −0.7512% |
| W1 | RA | O | Current | −0.2019% | −0.2015% | −0.1999% | −0.2016% |
| W1 | RA | full | Current | −0.9689% | −0.9693% | −0.9624% | −0.9682% |
| W1 | RA | Merge | Current | −0.0528% | −0.0528% | −0.0532% | −0.0529% |
| W1 | RA | NM | Current | −0.8163% | −0.8171% | −0.8121% | −0.8159% |
| W1 | RA | Q | Current | −0.1423% | −0.1420% | −0.1399% | −0.1420% |
| J3-Add | LB | N | Current | −1.3890% | −1.3830% | −1.3787% | −1.3869% |
| J3-Add | LB | O | Current | −0.8182% | −0.8134% | −0.8075% | −0.8162% |
| J3-Add | LB | full | Current | −2.2173% | −2.2066% | −2.1961% | −2.2133% |
| J3-Add | LB | Merge | Current | −0.4158% | −0.4122% | −0.4088% | −0.4145% |
| J3-Add | LB | NM | Current | −1.8134% | −1.8040% | −1.7962% | −1.8101% |
| J3-Add | LB | Q | Current | −0.3923% | −0.3910% | −0.3889% | −0.3917% |
| J3-Add | RA | N | Current | −0.9476% | −0.9483% | −0.9447% | −0.9473% |
| J3-Add | RA | O | Current | −0.2890% | −0.2889% | −0.2880% | −0.2889% |
| J3-Add | RA | full | Current | −1.2403% | −1.2408% | −1.2367% | −1.2399% |
| J3-Add | RA | Merge | Current | −0.1173% | −0.1173% | −0.1165% | −0.1172% |
| J3-Add | RA | NM | Current | −1.0692% | −1.0700% | −1.0658% | −1.0689% |
| J3-Add | RA | Q | Current | −0.1637% | −0.1635% | −0.1635% | −0.1636% |

## 2026-12-26 · MA1 W1 五项与补集

[数据目录](results/atg_e10_mixed/ma1_w1_sets/README.md) · [逐点](results/atg_e10_mixed/ma1_w1_sets/points.csv) · [逐 QP 替换](results/atg_e10_mixed/ma1_w1_sets/qp.csv)。BQMall、Johnny，LB_HIGH 32 帧、RA_HIGH 33 帧，QP22/27/32/37。原始重训练 Current 与冻结 W1 对照各 16 点。80 个新组合点为固定路径整数重放与逆解，0 补点，无新增原生及全帧结果。

| 配置 | 范围 | 参考 | Y | U | V | 6∶1∶1 |
|---|---:|---:|---:|---:|---:|---:|
| LB | 五项核心 | 原始参考 | −0.8209% | −0.8205% | −0.8146% | −0.8201% |
| LB | 未纳入的全部 14 族 | 原始参考 | −0.4819% | −0.4810% | −0.4760% | −0.4811% |
| LB | 其中的 6 个扩展族 | 原始参考 | −0.2373% | −0.2368% | −0.2338% | −0.2368% |
| LB | 其中的 8 个储备族 | 原始参考 | −0.2370% | −0.2368% | −0.2348% | −0.2367% |
| LB | 核心与扩展 | 原始参考 | −1.0675% | −1.0667% | −1.0577% | −1.0662% |
| LB | 完整 W1 | 原始参考 | −1.3175% | −1.3165% | −1.3052% | −1.3159% |
| LB | 完整 W1 | 五项核心 | −0.5010% | −0.5005% | −0.4949% | −0.5002% |
| RA | 五项核心 | 原始参考 | −0.7517% | −0.7524% | −0.7472% | −0.7512% |
| RA | 未纳入的全部 14 族 | 原始参考 | −0.2019% | −0.2015% | −0.1999% | −0.2016% |
| RA | 其中的 6 个扩展族 | 原始参考 | −0.0940% | −0.0939% | −0.0930% | −0.0939% |
| RA | 其中的 8 个储备族 | 原始参考 | −0.0991% | −0.0989% | −0.0981% | −0.0989% |
| RA | 核心与扩展 | 原始参考 | −0.8572% | −0.8578% | −0.8517% | −0.8566% |
| RA | 完整 W1 | 原始参考 | −0.9689% | −0.9693% | −0.9624% | −0.9682% |
| RA | 完整 W1 | 五项核心 | −0.2190% | −0.2185% | −0.2170% | −0.2187% |

## 2026-12-26 · E10-M1-MA1　原三组消融

[结果索引](results/atg_e10_mixed/ma1/README.md) · [版本目录](results/atg_e10_mixed/ma1/protocol.csv) · [120 个逐族对照](results/atg_e10_mixed/ma1/families.csv) · [逐片](results/atg_e10_mixed/ma1/curves.csv) · [逐点](results/atg_e10_mixed/ma1/points.csv) · [逐 QP](results/atg_e10_mixed/ma1/qp.csv) · [时间](results/atg_e10_mixed/ma1/clock_summary.csv)

原始重训练 Current，LB_HIGH 32 帧、RA_HIGH 33 帧，BQMall 与 Johnny 两片等权，QP22/27/32/37。16 个参考点，177 个身份、2,832 个固定决策整数重写候选点，均经原生解码。908 组直接比较，1,816 条完整逐片曲线，未补点。表中列出 A8、A4、A6、A7 和完整重训版相对 Current 的结果。正式全帧未测。

| 配置 | 版本 | Y | U | V | 6∶1∶1 | BQMall | Johnny | 节码点 | 时间比 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| LB | G1_A8 | −1.4245% | −1.4151% | −1.4105% | −1.4216% | −1.3062% | −1.5370% | 8/8 | 103.06% |
| LB | G1_A4 | −1.1604% | −1.1495% | −1.1452% | −1.1571% | −1.0364% | −1.2779% | 8/8 | 102.82% |
| LB | G1_A6 | −1.3439% | −1.3328% | −1.3275% | −1.3405% | −1.2090% | −1.4720% | 8/8 | 102.88% |
| LB | G1_A7 | −1.4064% | −1.3971% | −1.3924% | −1.4035% | −1.2993% | −1.5076% | 8/8 | 103.17% |
| LB | G1_B5 | −1.4215% | −1.4119% | −1.4074% | −1.4185% | −1.3120% | −1.5251% | 8/8 | 104.25% |
| LB | G2_A8 | −1.3175% | −1.3165% | −1.3052% | −1.3159% | −0.9621% | −1.6696% | 8/8 | 103.41% |
| LB | G2_A4 | −0.6778% | −0.6741% | −0.6694% | −0.6762% | −0.5358% | −0.8167% | 8/8 | 102.23% |
| LB | G2_A6 | −0.9874% | −0.9836% | −0.9759% | −0.9855% | −0.7744% | −1.1966% | 8/8 | 102.38% |
| LB | G2_A7 | −1.1829% | −1.1807% | −1.1716% | −1.1813% | −0.9024% | −1.4601% | 8/8 | 102.65% |
| LB | G2_B8 | −1.2916% | −1.2906% | −1.2793% | −1.2899% | −0.9750% | −1.6048% | 8/8 | 102.80% |
| LB | G3_A8 | −2.2173% | −2.2066% | −2.1961% | −2.2133% | −1.9019% | −2.5247% | 8/8 | 105.49% |
| LB | G3_A4 | −1.4833% | −1.4700% | −1.4632% | −1.4791% | −1.3270% | −1.6313% | 8/8 | 103.66% |
| LB | G3_A6 | −1.9198% | −1.9057% | −1.8956% | −1.9150% | −1.7051% | −2.1249% | 8/8 | 104.16% |
| LB | G3_A7 | −2.1386% | −2.1270% | −2.1167% | −2.1344% | −1.8585% | −2.4103% | 8/8 | 105.23% |
| LB | G3_B5 | −2.1785% | −2.1677% | −2.1575% | −2.1745% | −1.8577% | −2.4913% | 8/8 | 105.60% |
| RA | G1_A8 | −0.3813% | −0.3816% | −0.3811% | −0.3813% | −0.2604% | −0.5023% | 8/8 | 101.73% |
| RA | G1_A4 | −0.3577% | −0.3580% | −0.3572% | −0.3577% | −0.2671% | −0.4484% | 8/8 | 101.40% |
| RA | G1_A6 | −0.3822% | −0.3825% | −0.3819% | −0.3822% | −0.2671% | −0.4973% | 8/8 | 101.84% |
| RA | G1_A7 | −0.3865% | −0.3868% | −0.3863% | −0.3865% | −0.2691% | −0.5039% | 8/8 | 101.50% |
| RA | G1_B5 | −0.3987% | −0.3990% | −0.3984% | −0.3987% | −0.3221% | −0.4753% | 8/8 | 100.75% |
| RA | G2_A8 | −0.9689% | −0.9693% | −0.9624% | −0.9682% | −0.7980% | −1.1384% | 8/8 | 102.13% |
| RA | G2_A4 | −0.3659% | −0.3666% | −0.3634% | −0.3657% | −0.3391% | −0.3923% | 8/8 | 101.70% |
| RA | G2_A6 | −0.5757% | −0.5761% | −0.5709% | −0.5751% | −0.4873% | −0.6630% | 8/8 | 101.20% |
| RA | G2_A7 | −0.8154% | −0.8159% | −0.8105% | −0.8149% | −0.6724% | −0.9573% | 8/8 | 101.79% |
| RA | G2_B8 | −1.0620% | −1.0624% | −1.0546% | −1.0611% | −0.9215% | −1.2007% | 8/8 | 102.39% |
| RA | G3_A8 | −1.2403% | −1.2408% | −1.2367% | −1.2399% | −0.9640% | −1.5158% | 8/8 | 103.04% |
| RA | G3_A4 | −0.6326% | −0.6335% | −0.6294% | −0.6324% | −0.5327% | −0.7320% | 8/8 | 102.39% |
| RA | G3_A6 | −0.8791% | −0.8800% | −0.8746% | −0.8786% | −0.6879% | −1.0694% | 8/8 | 102.80% |
| RA | G3_A7 | −1.1209% | −1.1216% | −1.1164% | −1.1204% | −0.8648% | −1.3760% | 8/8 | 103.19% |
| RA | G3_B5 | −1.2604% | −1.2611% | −1.2560% | −1.2599% | −1.0219% | −1.4979% | 8/8 | 102.58% |

## 2026-12-26 · E10-M1-ST2　四源独立与增量

[数值目录](results/atg_e10_mixed/st2/README.md) · [160 个组合](results/atg_e10_mixed/st2/families.csv) · [逐片](results/atg_e10_mixed/st2/curves.csv) · [逐点](results/atg_e10_mixed/st2/points.csv) · [逐 QP 替换](results/atg_e10_mixed/st2/qp.csv) · [耗时](results/atg_e10_mixed/st2/clock_summary.csv)

原始重训练 Current，LB_HIGH 32 帧、RA_HIGH 33 帧，BQMall 和 Johnny 两片等权，QP22/27/32/37。16 参考点，315 个身份共 5,040 个固定决策重写候选点，全部逐符号逆解。3,120 个候选另经原生解码。1,596 条逐片四点曲线，未补点。下表为全范围 4 单项、四源联合和最后加入时 4 组对照。正式全帧未测。

| 配置 | 候选 | 参考 | Y | U | V | 6∶1∶1 |
|---|---|---|---:|---:|---:|---:|
| LB | H | Current | −0.3797% | −0.3785% | −0.3747% | −0.3789% |
| LB | S | Current | −0.5520% | −0.5528% | −0.5466% | −0.5514% |
| LB | P | Current | −0.4158% | −0.4130% | −0.4085% | −0.4145% |
| LB | F | Current | −0.2126% | −0.2146% | −0.2117% | −0.2127% |
| LB | HSPF | Current | −0.8974% | −0.8942% | −0.8852% | −0.8955% |
| LB | HSPF | SPF | −0.1129% | −0.1128% | −0.1124% | −0.1128% |
| LB | HSPF | HPF | −0.1824% | −0.1819% | −0.1804% | −0.1821% |
| LB | HSPF | HSF | −0.1176% | −0.1151% | −0.1145% | −0.1169% |
| LB | HSPF | HSP | −0.0666% | −0.0669% | −0.0672% | −0.0667% |
| RA | H | Current | −0.2596% | −0.2603% | −0.2582% | −0.2595% |
| RA | S | Current | −0.4174% | −0.4184% | −0.4145% | −0.4172% |
| RA | P | Current | −0.2443% | −0.2457% | −0.2405% | −0.2440% |
| RA | F | Current | −0.2114% | −0.2116% | −0.2103% | −0.2113% |
| RA | HSPF | Current | −0.7554% | −0.7579% | −0.7499% | −0.7550% |
| RA | HSPF | SPF | −0.1592% | −0.1597% | −0.1604% | −0.1594% |
| RA | HSPF | HPF | −0.1579% | −0.1582% | −0.1566% | −0.1578% |
| RA | HSPF | HSF | −0.0616% | −0.0628% | −0.0597% | −0.0615% |
| RA | HSPF | HSP | −0.1295% | −0.1300% | −0.1294% | −0.1296% |

## 2026-12-26 · E10-M1-ST1　两片单项及定向四点

[完整数值](results/atg_e10_mixed/st1/README.md) · [36 组配置](results/atg_e10_mixed/st1/experiments.csv) · [逐片](results/atg_e10_mixed/st1/curves.csv) · [参考和候选逐点](results/atg_e10_mixed/st1/points.csv) · [逐 QP 替换](results/atg_e10_mixed/st1/qp.csv) · [语法贡献](results/atg_e10_mixed/st1/families.csv)

原始重训练 Current，LB_HIGH 32 帧、RA_HIGH 33 帧，BQMall 和 Johnny 两片等权，QP22/27/32/37。每配置 12 个单项加 6 个定向版本。16 个参考点、288 个候选点，72 条完整曲线，0 补点。固定决策整数重写与原生解码，非正式全帧。以下是 [mean.csv](results/atg_e10_mixed/st1/mean.csv) 中的 Y/U/V 与 6∶1∶1 BD-rate。

| 版本 | LB Y | LB U | LB V | LB 6∶1∶1 | RA Y | RA U | RA V | RA 6∶1∶1 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| H | −0.2267% | −0.2267% | −0.2253% | −0.2266% | −0.1554% | −0.1556% | −0.1550% | −0.1554% |
| S | −0.3212% | −0.3225% | −0.3198% | −0.3212% | −0.2595% | −0.2599% | −0.2584% | −0.2594% |
| F | −0.2165% | −0.2190% | −0.2173% | −0.2169% | −0.2222% | −0.2222% | −0.2221% | −0.2222% |
| V | −0.9610% | −0.9558% | −0.9516% | −0.9592% | 0.0039% | 0.0045% | 0.0027% | 0.0038% |
| R | −0.3993% | −0.4010% | −0.4000% | −0.3996% | −0.2565% | −0.2568% | −0.2554% | −0.2564% |
| M | −0.5179% | −0.5128% | −0.5095% | −0.5162% | −0.0311% | −0.0310% | −0.0324% | −0.0312% |
| X | −0.5909% | −0.5885% | −0.5867% | −0.5901% | −0.1186% | −0.1188% | −0.1177% | −0.1185% |
| P | −0.3588% | −0.3578% | −0.3549% | −0.3582% | −0.2226% | −0.2230% | −0.2219% | −0.2226% |
| A | −0.0255% | −0.0251% | −0.0247% | −0.0253% | 0.0058% | 0.0059% | 0.0058% | 0.0058% |
| K | −0.0550% | −0.0564% | −0.0563% | −0.0553% | −0.1080% | −0.1078% | −0.1085% | −0.1080% |
| G | −0.0275% | −0.0274% | −0.0272% | −0.0275% | 0.0059% | 0.0059% | 0.0060% | 0.0059% |
| C0 | −0.0118% | −0.0119% | −0.0121% | −0.0119% | −0.0166% | −0.0166% | −0.0169% | −0.0167% |
| V_split01 | −0.3828% | −0.3790% | −0.3775% | −0.3817% | 未测 | 未测 | 未测 | 未测 |
| M_split01 | −0.2148% | −0.2112% | −0.2101% | −0.2137% | −0.0122% | −0.0120% | −0.0135% | −0.0124% |
| R_split01 | −0.2172% | −0.2157% | −0.2161% | −0.2168% | −0.1483% | −0.1485% | −0.1478% | −0.1482% |
| S_split01 | −0.1545% | −0.1540% | −0.1533% | −0.1543% | −0.1389% | −0.1393% | −0.1381% | −0.1389% |
| X_split01 | −0.2259% | −0.2233% | −0.2227% | −0.2252% | −0.0622% | −0.0624% | −0.0617% | −0.0622% |
| V_f02 | −0.1346% | −0.1336% | −0.1335% | −0.1344% | 未测 | 未测 | 未测 | 未测 |
| P_split01 | 未测 | 未测 | 未测 | 未测 | −0.0834% | −0.0837% | −0.0830% | −0.0834% |
| K_f13 | 未测 | 未测 | 未测 | 未测 | −0.0753% | −0.0753% | −0.0755% | −0.0753% |

## 2026-12-26 · E10-A0　历史分族费用

[逐族费用与分片统计](results/atg_e10_20261217/A0/A0_family_screen.csv) · [事件汇总](results/atg_e10_20261217/A0/A0_families.csv)。LB_HIGH 七片 32 帧，四个 QP，9 个历史信息源 × 20 族，另列 9 个族 0、1 合计。区间对数价格差按参考总计费量归一。未建模格留空，未新增单族码流或独立 BD-rate。

## 2026-12-26 · E10-A0　历史单项结果复核

[各单项 Y/U/V 与 6∶1∶1](results/atg_e10_20261217/A0/A0_standalone_review.csv) · [原始点与参考](results/atg_e10_20261217/A0/A0_points.csv) · [逐片](results/atg_e10_20261217/A0/A0_curves.csv) · [逐 QP](results/atg_e10_20261217/A0/A0_qp.csv)。原重训练 Current，LB_HIGH 32 帧，QP 22、27、32、37。九项共 252 个原候选点、63 条完整曲线。C 四片、E 三片、七片等权和 BQMall、Johnny 两片等权。固定路径整数重放并原生解码，无补点。沿用原 A0 登记，本次不新增 ST1 或 RA 实测结果。

## 2026-12-20 · E10-M1 和用户原版工作簿

[外部表及来源](results/atg_e10_mixed/workbooks.md) · [原版与微调版短窗](results/atg_e10_mixed/README.md) · [逐 QP](results/atg_e10_mixed/points.md)。上报工作簿共 180 对实测 RD 点，只复核表值。M1 本地 LB_HIGH 32 帧、RA_HIGH 33 帧，四个 QP 均齐全，按对应 Current 计算。固定路径重写后原生解码，BQMall QP37 的组 1 RA 和组 3 LB 另有原生复编码。两套口径分列，不补点。M1 没有全帧结果。

| 来源 | 配置 | 集合 | Y | U | V | 6:1:1 |
| --- | --- | --- | --- | --- | --- | --- |
| 外部 v1 | LB | C/E 七片 | -1.8497% | -1.8181% | -1.8179% | -1.8418% |
| M1 组 1 | LB | BQMall、Johnny | -1.4245% | -1.4151% | -1.4105% | -1.4216% |
| 外部 v2 | LB | C/E 七片 | -1.2197% | -1.1998% | -1.1988% | -1.2146% |
| M1 组 2 | LB | BQMall、Johnny | -1.3175% | -1.3165% | -1.3052% | -1.3159% |
| 外部 v3 | LB | C/E 七片 | -2.5135% | -2.4727% | -2.4738% | -2.5034% |
| M1 组 3 | LB | BQMall、Johnny | -2.2173% | -2.2066% | -2.1961% | -2.2133% |
| 外部 v1 | RA | C/D 八片 | +0.1883% | +0.1923% | +0.1908% | +0.1891% |
| M1 组 1 | RA | BQMall、Johnny | -0.3813% | -0.3816% | -0.3811% | -0.3813% |
| 外部 v2 | RA | C/D 八片 | -0.8205% | -0.8204% | -0.8177% | -0.8201% |
| M1 组 2 | RA | BQMall、Johnny | -0.9689% | -0.9693% | -0.9624% | -0.9682% |
| 外部 v3 | RA | C/D 八片 | -0.4079% | -0.4069% | -0.4067% | -0.4076% |
| M1 组 3 | RA | BQMall、Johnny | -1.2403% | -1.2408% | -1.2367% | -1.2399% |

## 2026-12-20 · DQ8-R1 原生短窗，已暂停

[任务目录与实测点](results/atg_dq8_closed/README.md)。BasketballDrill、Johnny，各从 64 开始，LB_HIGH 32 帧、RA_HIGH 33 帧，计划 QP22、27、32、37。已核验 8/32 项共 258 帧，6 项暂停、18 项未启动。已配对 LB QP27 码率变化依次 −0.1578%、−0.4383%。未补点，Y/U/V 和 6:1:1 BD-rate 均未测。

## 2026-12-20 · DQ 路径保留诊断

[六段输入与指纹](results/atg_dq_retention/inputs.csv) · [局部度量](results/atg_dq_retention/README.md)。重训练 Current，LB_HIGH，三帧，RaceHorsesC 160 和 FourPeople 448 各 QP27、37，BQMall 137 和 Johnny 333 各 QP32。参考码流及编码重建 6/6 与存档一致。共 22776 个已选非零亮度 TU。未新增 RD 测点，不登记 Y/U/V 及 6:1:1 BD-rate。

## 2026-12-20 · TQ4　重训练 Current、LB_HIGH

[测点及对照](results/atg_tq4/points.csv) · [逐帧公式输入](results/atg_tq4/frames.csv) · [完整性](results/atg_tq4/curves.csv)。各三帧，P1 的 RaceHorsesC 160、FourPeople 448 分别在 QP27、37 测试，码率差依次为 −0.0180%、+0.9316% 和 +1.0270%、+1.0978%。附加 BQMall 137 和 Johnny 333 的 QP32 为 +0.2135%、+0.5427%。U1 仅 RaceHorsesC 160、FourPeople 448 各 QP37，分别 +0.5016%、−0.2293%。普通解码器与分析器均通过候选 24/24 帧重建核验。无完整曲线，Y/U/V 及 6:1:1 BD-rate 未测。

## 2026-12-19 · TQ3-R2　重训练 Current、LB_HIGH

[记录](results/atg_tq3/README.md) · [Current 与候选逐点](results/atg_tq3/rd_points.csv) · [逐帧](results/atg_tq3/frames.csv)。各三帧 QP27、37。RaceHorsesC 起点 160，码率变化依次为 +0.05151%、−0.37879%。FourPeople 起点 448，依次为 +0.37611%、−0.22928%。独立解码与编码重建 12/12 帧一致。22、32 未测，无 Y/U/V 及 6:1:1 BD-rate。PartyScene、KristenAndSara 各两段 32 帧仅记录旧流固定重建诊断。D3A1 全部排除。

## 2026-12-19 · TQ2-Z1　重训练 Current、LB_HIGH

[记录与逐帧数值](results/atg_tq2_search/README.md)。三帧 QP37，RaceHorsesC 起点 160 码量 +0.67568%，Y/U/V 改变 +0.01323/−0.00364/+0.16936 dB。FourPeople 起点 448 码量 −0.45856%，Y/U/V 改变 −0.04152/−0.03670/+0.12380 dB。6/6 帧编码重建等于候选独立解码，均不同于 Current。未测分量或加权 BD-rate。

## 2026-12-19 · TQ2-D1　重训练 Current，LB_HIGH

[明细](results/atg_tq2_dq/README.md)。三帧 QP37 两点，RaceHorsesC 起点 160 码量 −0.18428%，Y/U/V 变化 +0.00036/−0.03688/+0.00688 dB。FourPeople 起点 448 码量 −0.18759%，Y/U/V 变化 −0.00279/−0.01293/+0.18332 dB。D1 编码重建与独立解码 6/6 帧一致，六帧均不同于 Current。仅单点，未测 Y、U、V 及 6∶1∶1 BD-rate。

## 2026-12-19 · TQ2-H8 独立短窗

重训练 Current、LB_HIGH、七片 32 帧四点固定决策重放 28/28 点，H8 的 Y/U/V/6∶1∶1 为 −0.62483% / −0.62428% / −0.62371% / −0.62462%，U32 为 −0.86134% / −0.86063% / −0.86133% / −0.86125%。每版原生解码抽查 12 点，另有两个三帧 QP37 原生编解码点。未测全帧。[明细及其他诊断](results/atg_tq2/README.md)。

## 2026-12-19 · ATG_TQ1　数学及历史轨迹诊断

[计数与条件对数费用](results/atg_tq1_20261219/README.md)。E11 的重训练 Current、LB_HIGH，RaceHorsesC 与 FourPeople 各两个起点，QP22、37，每点三帧。存档核对 8/8 段，24 帧，五点域 11,459 个样本。仅历史统计，未测新增 Y、U、V、6∶1∶1 BD-rate 和耗时。

## 2026-12-19 · J3-Add 纯加性组 3

LB_HIGH，NumSignPred 4，步长 1，C/E 七片 32 帧，各 QP 22、27、32、37，固定路径整数重放加原生解码，均为 28 点。未补点，未做正式全帧。RA 及 Class B 核验仅作一致性检查。

| 方案 | 参考 | C 加权 | E 加权 | Y | U | V | 6∶1∶1 | 获益片数 |
|---|---|---|---|---|---|---|---|---|
| VRM-L | Current | −1.18091% | −1.33058% | −1.24664% | −1.23924% | −1.24133% | −1.24505% | 7/7 |
| W1 | Current | −1.00925% | −1.47013% | −1.20838% | −1.20351% | −1.20040% | −1.20677% | 7/7 |
| 旧组 3 | Current | −1.93245% | −2.47748% | −2.16811% | −2.15787% | −2.16169% | −2.16603% | 7/7 |
| J3-Add | Current | −1.81016% | −2.27419% | −2.01146% | −2.00060% | −2.00292% | −2.00903% | 7/7 |
| J3-Add | 旧组 3 | +0.12489% | +0.20851% | +0.16038% | +0.16101% | +0.16254% | +0.16073% | 0/7 |
| J3-Add | W1 | −0.81023% | −0.81608% | −0.81358% | −0.80749% | −0.81293% | −0.81274% | 7/7 |

[明细与指纹](results/atg_e10_additive_20261219/README.md)

## 2026-12-19 · E10 Light 三组交付

原始重训练 Current。LB_HIGH，NumSignPred 4，步长 1，C/E 七片，32 帧，QP 22、27、32、37。七片等权，固定决策整数重放加原生解码，三组各 28 点，未补点。RA_HIGH 裁剪 41 帧和 LB 两个原生短窗只作一致性核验。无全帧数据。

| 候选 | 参考 | C 加权 | E 加权 | 七片 Y | 七片 U | 七片 V | 七片加权 | 获益片数 |
|---|---|---|---|---|---|---|---|---|
| VRM-L | Current | −1.18091% | −1.33058% | −1.24664% | −1.23924% | −1.24133% | −1.24505% | 7/7 |
| W1 | Current | −1.00925% | −1.47013% | −1.20838% | −1.20351% | −1.20040% | −1.20677% | 7/7 |
| U3p deep | Current | −1.93245% | −2.47748% | −2.16811% | −2.15787% | −2.16169% | −2.16603% | 7/7 |

[来源、各分量与各 QP](results/atg_e10_light_20261219/README.md)

## 2026-12-19 · E10 A0 / RA1 兼容性核验

宏 0～3，QP 37，NumSignPred 4。RA_HIGH 的 RaceHorsesC 裁剪各 41 帧，另从 CRA 独立解码 9 帧。LB_HIGH 的 BasketballDrive 原分辨率各 2 帧，组 1、3 另测裁剪片 9 帧。重建一致，未补点。仅做一致性检查，Y/U/V 与 6∶1∶1 BD-rate 均未测，未登记为正式率失真曲线。[逐组清单及指纹](atg_e10/06_A0_RA1.md#结果)

<!-- E10 A0 -->
<!-- E10 Study -->
<!-- E10 Final -->
<!-- E101 core -->
<!-- E101 final -->
<!-- E11 begin -->
## 2026-12-18 · E11　信息表示与概率建模的协同选择

原始重训练 Current，LB_HIGH，NumSignPred 4，步长 1，QP 22、27、32、37，四点各分量独立积分，6∶1∶1。未补点，未执行正式全帧。

### 固定路径 32 帧与原生解码

各 E11 版本 28/28 点。C 四片与 E 三片，CE 为七片等权。F4、F5 分别与 B4、B5 共用码流。

| 方法 | 参考 | 范围 | 片数 | Y | U | V | 6∶1∶1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| B1 | Current | CE32 C | 4 | −1.0743 | −1.0684 | −1.0713 | −1.0732 |
| B1 | Current | CE32 E | 3 | −1.5229 | −1.5272 | −1.5231 | −1.5234 |
| B1 | Current | CE32 CE | 7 | −1.2666 | −1.2650 | −1.2649 | −1.2662 |
| B2 | Current | CE32 C | 4 | −0.9966 | −0.9845 | −0.9890 | −0.9941 |
| B2 | Current | CE32 E | 3 | −1.4138 | −1.4194 | −1.4087 | −1.4138 |
| B2 | Current | CE32 CE | 7 | −1.1754 | −1.1709 | −1.1688 | −1.1740 |
| B3 | Current | CE32 C | 4 | −1.0055 | −0.9938 | −0.9979 | −1.0031 |
| B3 | Current | CE32 E | 3 | −1.4184 | −1.4244 | −1.4134 | −1.4185 |
| B3 | Current | CE32 CE | 7 | −1.1824 | −1.1784 | −1.1760 | −1.1811 |
| B4 | Current | CE32 C | 4 | −1.0988 | −1.0923 | −1.0957 | −1.0976 |
| B4 | Current | CE32 E | 3 | −1.5742 | −1.5783 | −1.5744 | −1.5747 |
| B4 | Current | CE32 CE | 7 | −1.3025 | −1.3006 | −1.3009 | −1.3021 |
| B5 | Current | CE32 C | 4 | −1.1776 | −1.1699 | −1.1740 | −1.1762 |
| B5 | Current | CE32 E | 3 | −1.6728 | −1.6770 | −1.6729 | −1.6733 |
| B5 | Current | CE32 CE | 7 | −1.3898 | −1.3873 | −1.3878 | −1.3893 |
| F4 | Current | CE32 C | 4 | −1.0988 | −1.0923 | −1.0957 | −1.0976 |
| F4 | Current | CE32 E | 3 | −1.5742 | −1.5783 | −1.5744 | −1.5747 |
| F4 | Current | CE32 CE | 7 | −1.3025 | −1.3006 | −1.3009 | −1.3021 |
| F5 | Current | CE32 C | 4 | −1.1776 | −1.1699 | −1.1740 | −1.1762 |
| F5 | Current | CE32 E | 3 | −1.6728 | −1.6770 | −1.6729 | −1.6733 |
| F5 | Current | CE32 CE | 7 | −1.3898 | −1.3873 | −1.3878 | −1.3893 |
| H1 | Current | CE32 C | 4 | −0.0864 | −0.0863 | −0.0859 | −0.0863 |
| H1 | Current | CE32 E | 3 | −0.2062 | −0.2076 | −0.2067 | −0.2065 |
| H1 | Current | CE32 CE | 7 | −0.1377 | −0.1383 | −0.1377 | −0.1378 |
| J128 | Current | CE32 C | 4 | −1.4268 | −1.4192 | −1.4233 | −1.4254 |
| J128 | Current | CE32 E | 3 | −2.0755 | −2.0806 | −2.0747 | −2.0760 |
| J128 | Current | CE32 CE | 7 | −1.7048 | −1.7026 | −1.7024 | −1.7042 |
| J64 | Current | CE32 C | 4 | −1.2932 | −1.2869 | −1.2905 | −1.2920 |
| J64 | Current | CE32 E | 3 | −1.8728 | −1.8780 | −1.8735 | −1.8735 |
| J64 | Current | CE32 CE | 7 | −1.5416 | −1.5402 | −1.5403 | −1.5412 |
| J8 | Current | CE32 C | 4 | −0.7294 | −0.7266 | −0.7273 | −0.7288 |
| J8 | Current | CE32 E | 3 | −1.0605 | −1.0645 | −1.0631 | −1.0613 |
| J8 | Current | CE32 CE | 7 | −0.8713 | −0.8714 | −0.8712 | −0.8713 |
| P1 | Current | CE32 C | 4 | −0.5674 | −0.5647 | −0.5662 | −0.5669 |
| P1 | Current | CE32 E | 3 | −0.7882 | −0.7910 | −0.7902 | −0.7888 |
| P1 | Current | CE32 CE | 7 | −0.6620 | −0.6617 | −0.6622 | −0.6620 |
| P2 | Current | CE32 C | 4 | −1.1989 | −1.1934 | −1.1968 | −1.1980 |
| P2 | Current | CE32 E | 3 | −1.7228 | −1.7277 | −1.7241 | −1.7236 |
| P2 | Current | CE32 CE | 7 | −1.4235 | −1.4224 | −1.4228 | −1.4232 |
| T1 | Current | CE32 C | 4 | −1.4641 | −1.4561 | −1.4605 | −1.4626 |
| T1 | Current | CE32 E | 3 | −2.1255 | −2.1306 | −2.1246 | −2.1260 |
| T1 | Current | CE32 CE | 7 | −1.7475 | −1.7452 | −1.7451 | −1.7469 |
| V2 | Current | CE32 C | 4 | −0.9260 | −0.9131 | −0.9174 | −0.9233 |
| V2 | Current | CE32 E | 3 | −1.2992 | −1.3049 | −1.2928 | −1.2991 |
| V2 | Current | CE32 CE | 7 | −1.0859 | −1.0810 | −1.0783 | −1.0844 |
| V3 | Current | CE32 C | 4 | −0.9428 | −0.9288 | −0.9335 | −0.9399 |
| V3 | Current | CE32 E | 3 | −1.3362 | −1.3422 | −1.3292 | −1.3361 |
| V3 | Current | CE32 CE | 7 | −1.1114 | −1.1060 | −1.1031 | −1.1097 |
| V4 | Current | CE32 C | 4 | −1.0019 | −0.9864 | −0.9915 | −0.9987 |
| V4 | Current | CE32 E | 3 | −1.4049 | −1.4112 | −1.3964 | −1.4046 |
| V4 | Current | CE32 CE | 7 | −1.1746 | −1.1685 | −1.1650 | −1.1726 |

### 既有方法的直接对照

| 方法 | 参考 | 范围 | 片数 | Y | U | V | 6∶1∶1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| B2 | K2 | CE32 CE | 7 | −0.1194 | −0.1195 | −0.1201 | −0.1195 |
| B2 | M4 | CE32 CE | 7 | 0.0419 | 0.0446 | 0.0465 | 0.0428 |
| B2 | W1 | CE32 CE | 7 | 0.0335 | 0.0331 | 0.0321 | 0.0333 |
| F4 | K2 | CE32 CE | 7 | −0.2481 | −0.2507 | −0.2537 | −0.2491 |
| F4 | M4 | CE32 CE | 7 | −0.0870 | −0.0869 | −0.0874 | −0.0870 |
| F4 | W1 | CE32 CE | 7 | −0.0953 | −0.0983 | −0.1018 | −0.0965 |
| F5 | K2 | CE32 CE | 7 | −0.3364 | −0.3384 | −0.3416 | −0.3373 |
| F5 | M4 | CE32 CE | 7 | −0.1754 | −0.1747 | −0.1755 | −0.1754 |
| F5 | W1 | CE32 CE | 7 | −0.1838 | −0.1861 | −0.1898 | −0.1848 |
| J128 | K2 | CE32 CE | 7 | −0.6552 | −0.6575 | −0.6600 | −0.6561 |
| J128 | M4 | CE32 CE | 7 | −0.4948 | −0.4944 | −0.4945 | −0.4947 |
| J128 | W1 | CE32 CE | 7 | −0.5031 | −0.5058 | −0.5087 | −0.5041 |
| J64 | K2 | CE32 CE | 7 | −0.4900 | −0.4932 | −0.4959 | −0.4911 |
| J64 | M4 | CE32 CE | 7 | −0.3293 | −0.3298 | −0.3301 | −0.3295 |
| J64 | W1 | CE32 CE | 7 | −0.3376 | −0.3412 | −0.3444 | −0.3389 |
| T1 | K2 | CE32 CE | 7 | −0.6984 | −0.7005 | −0.7031 | −0.6992 |
| T1 | M4 | CE32 CE | 7 | −0.5381 | −0.5376 | −0.5377 | −0.5380 |
| T1 | W1 | CE32 CE | 7 | −0.5464 | −0.5489 | −0.5520 | −0.5474 |
| V2 | K2 | CE32 CE | 7 | −0.0289 | −0.0285 | −0.0285 | −0.0288 |
| V2 | M4 | CE32 CE | 7 | 0.1326 | 0.1357 | 0.1382 | 0.1337 |
| V2 | W1 | CE32 CE | 7 | 0.1242 | 0.1243 | 0.1238 | 0.1241 |
| V3 | K2 | CE32 CE | 7 | −0.0547 | −0.0538 | −0.0535 | −0.0544 |
| V3 | M4 | CE32 CE | 7 | 0.1068 | 0.1104 | 0.1131 | 0.1080 |
| V3 | W1 | CE32 CE | 7 | 0.0984 | 0.0989 | 0.0987 | 0.0985 |
| V4 | K2 | CE32 CE | 7 | −0.1186 | −0.1170 | −0.1162 | −0.1181 |
| V4 | M4 | CE32 CE | 7 | 0.0427 | 0.0470 | 0.0503 | 0.0442 |
| V4 | W1 | CE32 CE | 7 | 0.0343 | 0.0356 | 0.0359 | 0.0347 |

### 三帧开发与独立交叉位置

开发组三帧两片，八点。Q1、Q2、D1、R1、Q3、H2 为原生闭环，H1+Q3 与 H2 字节一致。其他加 Q3 条目为重写并独立解码。跨位置 C/E 两片三帧八点。B 类三帧两片八点，八帧一片四点，单列。

| 方法 | 参考 | 范围 | 片数 | Y | U | V | 6∶1∶1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| B1 | Current | CE3 CE | 2 | −1.0512 | −1.0523 | −1.0537 | −1.0516 |
| D1 | B1 | CE3 CE | 2 | 0.2536 | −1.1841 | 0.1178 | 0.0569 |
| D1 | Current | CE3 CE | 2 | −0.7998 | −2.2229 | −0.9369 | −0.9949 |
| D1 | Q2 | CE3 CE | 2 | −0.9295 | −1.5800 | −1.8062 | −1.1204 |
| Q1 | Current | CE3 CE | 2 | 0.2408 | −0.9416 | 0.7178 | 0.1527 |
| Q2 | Current | CE3 CE | 2 | 0.1318 | −0.6577 | 0.8996 | 0.1291 |
| R1 | Current | CE3 CE | 2 | 0.1449 | 0.1926 | 0.5925 | 0.2068 |
| H1 | Current | CE3 CE | 2 | −0.1832 | −0.1828 | −0.1823 | −0.1830 |
| H1+Q3 | Current | CE3 CE | 2 | −0.0964 | −1.1095 | 0.5323 | −0.1444 |
| H1+Q3 | H1 | CE3 CE | 2 | 0.0869 | −0.9288 | 0.7160 | 0.0385 |
| H1+Q3 | Q3 | CE3 CE | 2 | −0.2000 | −0.2004 | −0.2006 | −0.2001 |
| K2+Q3 | K2 | CE3 CE | 2 | 0.1090 | −0.9090 | 0.7391 | 0.0605 |
| M4+Q3 | M4 | CE3 CE | 2 | 0.1019 | −0.9131 | 0.7314 | 0.0538 |
| Q3 | Current | CE3 CE | 2 | 0.1038 | −0.9111 | 0.7347 | 0.0558 |
| W1+Q3 | W1 | CE3 CE | 2 | 0.0995 | −0.9183 | 0.7311 | 0.0512 |

| 方法 | 参考 | 范围 | 片数 | Y | U | V | 6∶1∶1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| B2 | Current | new3 CE | 2 | −0.9395 | −0.9390 | −0.9453 | −0.9401 |
| B5 | Current | new3 CE | 2 | −1.0989 | −1.1008 | −1.1011 | −1.0994 |
| J128 | Current | new3 CE | 2 | −1.3284 | −1.3306 | −1.3319 | −1.3291 |
| J64 | Current | new3 CE | 2 | −1.2312 | −1.2337 | −1.2344 | −1.2319 |
| T1 | Current | new3 CE | 2 | −1.3453 | −1.3475 | −1.3491 | −1.3461 |
| B2 | Current | B3 B | 2 | −0.8163 | −0.8458 | −0.8391 | −0.8228 |
| B5 | Current | B3 B | 2 | −1.0082 | −1.0286 | −1.0250 | −1.0128 |
| J128 | Current | B3 B | 2 | −1.2183 | −1.2446 | −1.2398 | −1.2243 |
| J64 | Current | B3 B | 2 | −1.1302 | −1.1529 | −1.1492 | −1.1354 |
| T1 | Current | B3 B | 2 | −1.2322 | −1.2590 | −1.2541 | −1.2383 |
| B2 | Current | B8 B | 1 | −0.9374 | −0.9333 | −0.9305 | −0.9360 |
| B5 | Current | B8 B | 1 | −1.1259 | −1.1277 | −1.1297 | −1.1266 |
| J128 | Current | B8 B | 1 | −1.3279 | −1.3309 | −1.3332 | −1.3289 |
| J64 | Current | B8 B | 1 | −1.2435 | −1.2467 | −1.2494 | −1.2446 |
| T1 | Current | B8 B | 1 | −1.3454 | −1.3482 | −1.3504 | −1.3464 |

[E11 点表和复核入口](results/atg_e11_20261218/README.md) · [来源摘要](results/atg_e11_20261218/catalog.json)
<!-- E11 end -->

<!-- E104 begin -->
## 2026-12-18 · E10.4　极简概率建模与编码决策一致性

原始重训练 Current，LB_HIGH，QP 22、27、32、37，步长 1，NumSignPred=4。Y、U、V 四点曲线分别积分，再按 6∶1∶1 合成。无补点，未进行正式全帧测试。

### 固定路径 32 帧与原生解码

每版主窗 28/28 点，4 条 C、3 条 E。CE 为七片等权。各版本另有开发与补充窗，详见 [Core](results/atg_e104_20261218/Core/README.md)。

| 主方法 | 参考 | 范围 | 片数 | Y | U | V | 6∶1∶1 |
|---|---|---|---|---|---|---|---|
| J1 | Current | CE32 C | 4 | −0.8358% | −0.8289% | −0.8320% | −0.8345% |
| J1 | Current | CE32 E | 3 | −1.2912% | −1.2949% | −1.2904% | −1.2915% |
| J1 | Current | CE32 CE | 7 | −1.0310% | −1.0286% | −1.0284% | −1.0304% |
| K1 | Current | CE32 C | 4 | −0.9537% | −0.9427% | −0.9466% | −0.9514% |
| K1 | Current | CE32 E | 3 | −1.3525% | −1.3577% | −1.3468% | −1.3525% |
| K1 | Current | CE32 CE | 7 | −1.1246% | −1.1206% | −1.1182% | −1.1233% |
| K2 | Current | CE32 C | 4 | −0.8900% | −0.8781% | −0.8818% | −0.8875% |
| K2 | Current | CE32 E | 3 | −1.2803% | −1.2856% | −1.2745% | −1.2803% |
| K2 | Current | CE32 CE | 7 | −1.0573% | −1.0528% | −1.0501% | −1.0558% |
| K3 | Current | CE32 C | 4 | −0.9812% | −0.9752% | −0.9780% | −0.9800% |
| K3 | Current | CE32 E | 3 | −1.4538% | −1.4581% | −1.4533% | −1.4543% |
| K3 | Current | CE32 CE | 7 | −1.1837% | −1.1822% | −1.1817% | −1.1833% |
| L1 | Current | CE32 C | 4 | −1.0062% | −0.9998% | −1.0029% | −1.0050% |
| L1 | Current | CE32 E | 3 | −1.4934% | −1.4977% | −1.4928% | −1.4939% |
| L1 | Current | CE32 CE | 7 | −1.2150% | −1.2132% | −1.2129% | −1.2145% |
| L2 | Current | CE32 C | 4 | −0.9869% | −0.9769% | −0.9805% | −0.9848% |
| L2 | Current | CE32 E | 3 | −1.3970% | −1.4020% | −1.3920% | −1.3970% |
| L2 | Current | CE32 CE | 7 | −1.1627% | −1.1591% | −1.1568% | −1.1615% |
| L3 | Current | CE32 C | 4 | −0.9546% | −0.9441% | −0.9480% | −0.9525% |
| L3 | Current | CE32 E | 3 | −1.3626% | −1.3679% | −1.3578% | −1.3627% |
| L3 | Current | CE32 CE | 7 | −1.1294% | −1.1257% | −1.1236% | −1.1283% |
| L4 | Current | CE32 C | 4 | −0.8808% | −0.8703% | −0.8743% | −0.8787% |
| L4 | Current | CE32 E | 3 | −1.2659% | −1.2707% | −1.2616% | −1.2660% |
| L4 | Current | CE32 CE | 7 | −1.0459% | −1.0419% | −1.0403% | −1.0447% |
| M1 | Current | CE32 C | 4 | −0.9856% | −0.9764% | −0.9802% | −0.9838% |
| M1 | Current | CE32 E | 3 | −1.4313% | −1.4360% | −1.4285% | −1.4315% |
| M1 | Current | CE32 CE | 7 | −1.1766% | −1.1734% | −1.1723% | −1.1757% |
| M2 | Current | CE32 C | 4 | −0.9265% | −0.9159% | −0.9199% | −0.9244% |
| M2 | Current | CE32 E | 3 | −1.3499% | −1.3549% | −1.3446% | −1.3498% |
| M2 | Current | CE32 CE | 7 | −1.1080% | −1.1040% | −1.1019% | −1.1067% |
| M3 | Current | CE32 C | 4 | −0.8119% | −0.7999% | −0.8038% | −0.8094% |
| M3 | Current | CE32 E | 3 | −1.1894% | −1.1939% | −1.1843% | −1.1893% |
| M3 | Current | CE32 CE | 7 | −0.9737% | −0.9688% | −0.9669% | −0.9722% |
| M4 | Current | CE32 C | 4 | −1.0090% | −1.0022% | −1.0055% | −1.0077% |
| M4 | Current | CE32 E | 3 | −1.4934% | −1.4981% | −1.4932% | −1.4939% |
| M4 | Current | CE32 CE | 7 | −1.2166% | −1.2147% | −1.2145% | −1.2161% |

### 冻结后复核

L1 的新位置原生双端 8/8 点，三帧。历史 B3 两片共 8 点，B8 一片 4 点，固定路径重放与原生解码，分开统计。

| 主方法 | 参考 | 范围 | 片数 | Y | U | V | 6∶1∶1 |
|---|---|---|---|---|---|---|---|
| L1 | Current | native3 C | 1 | −0.7753% | −0.7773% | −0.7786% | −0.7760% |
| L1 | Current | native3 E | 1 | −1.2467% | −1.2490% | −1.2485% | −1.2472% |
| L1 | Current | native3 CE | 2 | −1.0110% | −1.0132% | −1.0135% | −1.0116% |
| K2 | Current | B3 B | 2 | −0.7289% | −0.7581% | −0.7513% | −0.7354% |
| L1 | Current | B3 B | 2 | −0.8821% | −0.9010% | −0.8977% | −0.8864% |
| L3 | Current | B3 B | 2 | −0.7834% | −0.8104% | −0.8046% | −0.7894% |
| M1 | Current | B3 B | 2 | −0.8388% | −0.8633% | −0.8581% | −0.8442% |
| M2 | Current | B3 B | 2 | −0.7761% | −0.8034% | −0.7975% | −0.7822% |
| M4 | Current | B3 B | 2 | −0.8890% | −0.9092% | −0.9056% | −0.8936% |
| K2 | Current | B8 B | 1 | −0.8256% | −0.8205% | −0.8168% | −0.8239% |
| L1 | Current | B8 B | 1 | −0.9893% | −0.9902% | −0.9913% | −0.9896% |
| L3 | Current | B8 B | 1 | −0.8951% | −0.8919% | −0.8893% | −0.8940% |
| M1 | Current | B8 B | 1 | −0.9415% | −0.9397% | −0.9383% | −0.9409% |
| M2 | Current | B8 B | 1 | −0.8834% | −0.8800% | −0.8773% | −0.8823% |
| M4 | Current | B8 B | 1 | −0.9814% | −0.9827% | −0.9841% | −0.9819% |

### 划分价格

开发位置三帧四点，两个片名各自完整。J1 为固定路径重写，J1R2 和 J1R3 各自原生闭环。

| 主方法 | 参考 | 范围 | 片数 | Y | U | V | 6∶1∶1 |
|---|---|---|---|---|---|---|---|
| J1 | Current | main CE | 2 | −0.8849% | −0.8862% | −0.8881% | −0.8855% |
| J1R2 | Current | main CE | 2 | −0.6661% | −1.7361% | −0.3412% | −0.7592% |
| J1R3 | Current | main CE | 2 | −0.5908% | −2.1633% | −0.8993% | −0.8259% |
| J1R2 | J1 | main CE | 2 | 0.2206% | −0.8596% | 0.5517% | 0.1270% |
| J1R3 | J1 | main CE | 2 | 0.2967% | −1.2880% | −0.0116% | 0.0600% |
| J1R3 | J1R2 | main CE | 2 | 0.0795% | −0.4044% | −0.5553% | −0.0603% |

[全量点表与来源](results/atg_e104_20261218/README.md) · [RDO 明细](results/atg_e104_20261218/RDO/README.md) · [新位置与计时](results/atg_e104_20261218/Final/README.md)。
<!-- E104 end -->

<!-- E103 begin -->
## 2026-12-18 · E10.3　信息约简与低依赖概率引擎

原始重训练 Current，LB_HIGH，NumSignPred=4，QP22、27、32、37，步长 1。Y/U/V 分量先积分再按 6∶1∶1 加权。无补点，未开展正式全帧。

### C/E 32 帧固定路径整数重放及原生解码

C 四片、E 三片、CE 七片等权。下列各版 28 点完整。[全部候选与逐点数据](results/atg_e103_20261218/Core/README.md) · [开发与消融](results/atg_e103_20261218/Trails/README.md)。

| 方法 | 范围 | 片数 | Y | U | V | 6∶1∶1 |
|---|---|---|---|---|---|---|
| C1 | C | 4 | −1.0015% | −0.9944% | −0.9976% | −1.0001% |
| C1 | E | 3 | −1.4875% | −1.4918% | −1.4873% | −1.4880% |
| C1 | CE | 7 | −1.2098% | −1.2075% | −1.2075% | −1.2092% |
| D1 | C | 4 | −1.0205% | −1.0109% | −1.0145% | −1.0186% |
| D1 | E | 3 | −1.4477% | −1.4525% | −1.4441% | −1.4478% |
| D1 | CE | 7 | −1.2036% | −1.2002% | −1.1986% | −1.2025% |
| D2 | C | 4 | −0.9879% | −0.9748% | −0.9781% | −0.9850% |
| D2 | E | 3 | −1.3889% | −1.3943% | −1.3815% | −1.3887% |
| D2 | CE | 7 | −1.1598% | −1.1546% | −1.1510% | −1.1580% |
| D3 | C | 4 | −0.8521% | −0.8431% | −0.8467% | −0.8503% |
| D3 | E | 3 | −1.2168% | −1.2210% | −1.2142% | −1.2170% |
| D3 | CE | 7 | −1.0084% | −1.0050% | −1.0042% | −1.0074% |
| D4 | C | 4 | −0.9846% | −0.9762% | −0.9794% | −0.9829% |
| D4 | E | 3 | −1.4436% | −1.4484% | −1.4413% | −1.4439% |
| D4 | CE | 7 | −1.1813% | −1.1786% | −1.1773% | −1.1805% |
| E1 | C | 4 | −0.8714% | −0.8605% | −0.8637% | −0.8691% |
| E1 | E | 3 | −1.2492% | −1.2540% | −1.2436% | −1.2491% |
| E1 | CE | 7 | −1.0333% | −1.0291% | −1.0265% | −1.0319% |
| E2 | C | 4 | −0.7209% | −0.7097% | −0.7126% | −0.7185% |
| E2 | E | 3 | −1.0671% | −1.0720% | −1.0612% | −1.0670% |
| E2 | CE | 7 | −0.8693% | −0.8650% | −0.8620% | −0.8678% |

### 两片新位置原生编解码

RaceHorsesC 104 与 FourPeople 400 各三帧。每版 8 点完整。[码率与曲线](results/atg_e103_20261218/Final/README.md)。

| 方法 | 范围 | 片数 | Y | U | V | 6∶1∶1 |
|---|---|---|---|---|---|---|
| C1 | C | 1 | −0.5418% | −0.5211% | −0.5441% | −0.5395% |
| C1 | E | 1 | −1.2414% | −1.2421% | −1.2423% | −1.2416% |
| C1 | CE | 2 | −0.8916% | −0.8816% | −0.8932% | −0.8905% |
| D1 | C | 1 | −0.5331% | −0.5137% | −0.5351% | −0.5309% |
| D1 | E | 1 | −1.1648% | −1.1613% | −1.1612% | −1.1639% |
| D1 | CE | 2 | −0.8489% | −0.8375% | −0.8481% | −0.8474% |

### Class B 旧位置重放与原生解码

BasketballDrive 192 和 Cactus 96，各三帧、共八点。

| 方法 | 范围 | 片数 | Y | U | V | 6∶1∶1 |
|---|---|---|---|---|---|---|
| C1 | B | 2 | −0.8911% | −0.9113% | −0.9077% | −0.8957% |
| D1 | B | 2 | −0.8398% | −0.8681% | −0.8620% | −0.8461% |
| D2 | B | 2 | −0.7955% | −0.8301% | −0.8219% | −0.8032% |
| D3 | B | 2 | −0.7155% | −0.7388% | −0.7339% | −0.7207% |
| D4 | B | 2 | −0.8402% | −0.8655% | −0.8604% | −0.8459% |

RitualDance 256，八帧、四点。

| 方法 | 范围 | 片数 | Y | U | V | 6∶1∶1 |
|---|---|---|---|---|---|---|
| C1 | B | 1 | −0.9848% | −0.9860% | −0.9873% | −0.9853% |
| D1 | B | 1 | −0.9570% | −0.9554% | −0.9542% | −0.9564% |
| D2 | B | 1 | −0.9066% | −0.9016% | −0.8979% | −0.9049% |
| D3 | B | 1 | −0.8202% | −0.8183% | −0.8172% | −0.8196% |
| D4 | B | 1 | −0.9437% | −0.9426% | −0.9422% | −0.9434% |
<!-- E103 end -->

<!-- E102 begin -->
## 2026-12-18 · E10.2　可变计算预算与低依赖统一概率引擎

原始重训练 Current，LB_HIGH，NumSignPred=4，QP22、27、32、37，步长 1。每片分量先积分再按 6∶1∶1 加权。均无补点。正式全帧未测。

### C/E 32 帧固定路径重写及原生解码

每版 28 点全部完成。C 为四片，E 为三片，CE 七片等权。其余诊断与对照见[各阶段完整记录](results/atg_e102_20261218/Trails/README.md)。

| 方法 | 范围 | 片数 | Y | U | V | 6∶1∶1 |
|---|---|---|---|---|---|---|
| P2 | C | 4 | −1.0358% | −1.0275% | −1.0317% | −1.0343% |
| P2 | E | 3 | −1.5323% | −1.5369% | −1.5322% | −1.5329% |
| P2 | CE | 7 | −1.2486% | −1.2458% | −1.2462% | −1.2480% |
| U1 | C | 4 | −1.0228% | −1.0144% | −1.0187% | −1.0213% |
| U1 | E | 3 | −1.5215% | −1.5259% | −1.5207% | −1.5219% |
| U1 | CE | 7 | −1.2366% | −1.2336% | −1.2338% | −1.2358% |
| U2 | C | 4 | −0.8407% | −0.8330% | −0.8367% | −0.8392% |
| U2 | E | 3 | −1.2806% | −1.2848% | −1.2797% | −1.2810% |
| U2 | CE | 7 | −1.0292% | −1.0266% | −1.0266% | −1.0286% |
| V2 | C | 4 | −1.1953% | −1.1873% | −1.1917% | −1.1939% |
| V2 | E | 3 | −1.7502% | −1.7546% | −1.7495% | −1.7507% |
| V2 | CE | 7 | −1.4332% | −1.4304% | −1.4307% | −1.4325% |
| V3 | C | 4 | −1.0772% | −1.0690% | −1.0737% | −1.0757% |
| V3 | E | 3 | −1.6181% | −1.6224% | −1.6170% | −1.6185% |
| V3 | CE | 7 | −1.3090% | −1.3062% | −1.3066% | −1.3083% |
| W1 | C | 4 | −1.0119% | −0.9989% | −1.0036% | −1.0092% |
| W1 | E | 3 | −1.4703% | −1.4763% | −1.4627% | −1.4701% |
| W1 | CE | 7 | −1.2084% | −1.2035% | −1.2004% | −1.2068% |

### 新位置原生编解码

RaceHorsesC 起点 80、FourPeople 起点 224，各三帧。每版 8 点，逐样本一致。

| 方法 | 范围 | 片数 | Y | U | V | 6∶1∶1 |
|---|---|---|---|---|---|---|
| P2 | C | 1 | −0.6609% | −0.6459% | −0.6666% | −0.6597% |
| P2 | E | 1 | −1.2580% | −1.2577% | −1.2591% | −1.2581% |
| P2 | CE | 2 | −0.9594% | −0.9518% | −0.9628% | −0.9589% |
| W1 | C | 1 | −0.6504% | −0.6306% | −0.6579% | −0.6489% |
| W1 | E | 1 | −1.1611% | −1.1413% | −1.1523% | −1.1576% |
| W1 | CE | 2 | −0.9058% | −0.8860% | −0.9051% | −0.9032% |

### B 类旧窗重放及原生解码

BasketballDrive 192 和 Cactus 96，各三帧、共八点。

| 方法 | 范围 | 片数 | Y | U | V | 6∶1∶1 |
|---|---|---|---|---|---|---|
| U1 | B | 2 | −0.8776% | −0.8998% | −0.8958% | −0.8827% |
| U2 | B | 2 | −0.7162% | −0.7352% | −0.7317% | −0.7205% |
| V2 | B | 2 | −1.0161% | −1.0412% | −1.0364% | −1.0218% |
| V3 | B | 2 | −0.9417% | −0.9644% | −0.9603% | −0.9468% |
| W1 | B | 2 | −0.8256% | −0.8622% | −0.8536% | −0.8336% |

RitualDance 256，八帧、四点。

| 方法 | 范围 | 片数 | Y | U | V | 6∶1∶1 |
|---|---|---|---|---|---|---|
| U1 | B | 1 | −0.9806% | −0.9821% | −0.9833% | −0.9811% |
| U2 | B | 1 | −0.8307% | −0.8310% | −0.8316% | −0.8308% |
| V2 | B | 1 | −1.1220% | −1.1243% | −1.1259% | −1.1228% |
| V3 | B | 1 | −1.0511% | −1.0530% | −1.0546% | −1.0518% |
| W1 | B | 1 | −0.9299% | −0.9243% | −0.9205% | −0.9281% |

[主窗及分量记录](results/atg_e102_20261218/Core/README.md) · [原生点及时间](results/atg_e102_20261218/Final/README.md)
<!-- E102 end -->

## 2026-12-18 · E10.1　未参与拟合的新位置原生四点

原始重训练 Current，LB_HIGH，RaceHorsesC 272、FourPeople 336 各三帧，QP22/27/32/37，步长 1。40 点完整，未补点。

|版本|片名|Y|U|V|加权|
|---|---|---:|---:|---:|---:|
|C1|RaceHorsesC|−0.95520%|−0.95515%|−0.95614%|−0.95531%|
|C1|FourPeople|−1.39361%|−1.39617%|−1.39423%|−1.39401%|
|C1|两片等权|−1.17441%|−1.17566%|−1.17518%|−1.17466%|
|D1|RaceHorsesC|−0.90294%|−0.90250%|−0.90391%|−0.90301%|
|D1|FourPeople|−1.31402%|−1.31689%|−1.31508%|−1.31451%|
|D1|两片等权|−1.10848%|−1.10969%|−1.10949%|−1.10876%|
|E1|RaceHorsesC|−0.95956%|−0.96094%|−0.96041%|−0.95984%|
|E1|FourPeople|−1.40787%|−1.41149%|−1.40914%|−1.40848%|
|E1|两片等权|−1.18372%|−1.18621%|−1.18477%|−1.18416%|
|E2|RaceHorsesC|−0.90490%|−0.90468%|−0.90497%|−0.90488%|
|E2|FourPeople|−1.32387%|−1.32660%|−1.32415%|−1.32425%|
|E2|两片等权|−1.11439%|−1.11564%|−1.11456%|−1.11456%|

[原生点和计时](results/atg_e101_20261218/Final/README.md)。
<!-- E101 final -->

## 2026-12-18 · E10.1　非时域独立熵编码

原始重训练 Current，LB_HIGH，C/E 七片各 32 帧，QP22/27/32/37，步长 1。固定路径整数重放和原生解码。各版 28/28 点完整，无补点，B 类另列。

|版本|Y|U|V|加权|完整片名|
|---|---:|---:|---:|---:|---:|
|A1|−1.19038%|−1.18745%|−1.18708%|−1.18960%|7/7|
|C1|−1.37787%|−1.37418%|−1.37426%|−1.37696%|7/7|
|D1|−1.30912%|−1.30580%|−1.30566%|−1.30827%|7/7|
|E1|−1.43115%|−1.42802%|−1.42813%|−1.43038%|7/7|
|E2|−1.34223%|−1.33932%|−1.33940%|−1.34151%|7/7|
|F1|−1.47529%|−1.47212%|−1.47225%|−1.47451%|7/7|
|F2|−1.40008%|−1.39711%|−1.39717%|−1.39935%|7/7|
|G1|−1.50611%|−1.50294%|−1.50276%|−1.50530%|7/7|

[分量、逐 QP、来源和其他窗口](results/atg_e101_20261218/Core/README.md)。
<!-- E101 core -->

## 2026-12-17 · E10　实际编解码与等价实现

LB_HIGH，BQMall 416、Johnny 224 各 3 帧，QP22/27/32/37，原生各 8 点，原始重训练 Current 对照。24/24 通过重建核验，不补点。U3p 复用 U3 码流。

|版本|位置|Y|U|V|6∶1∶1|
|---|---|---:|---:|---:|---:|
|U2|BQMall 416|−1.08035%|−1.08504%|−1.08402%|−1.08140%|
|U2|Johnny 224|−1.35018%|−1.35299%|−1.35090%|−1.35062%|
|U2|两片平均|−1.21526%|−1.21901%|−1.21746%|−1.21601%|
|U3|BQMall 416|−1.13949%|−1.14373%|−1.14190%|−1.14032%|
|U3|Johnny 224|−1.47114%|−1.47502%|−1.47233%|−1.47177%|
|U3|两片平均|−1.30531%|−1.30938%|−1.30711%|−1.30605%|

[对应点、时间和核验表](results/atg_e10_20261217/Final/README.md)。
<!-- E10 Final -->

## 2026-12-17 · E10 U1 至 U3　统一预测状态与资源分配

LB_HIGH，重训练 Current，步长 1，QP22/27/32/37。CE32 为 4 条 C、3 条 E，每点 32 帧。分量分别积分后按 6∶1∶1 加权，片名等权。U2、U3 主组经原生解码。U1、重拟合和干预为整数重放。B3 与 B8 另列，不参与七片均值。

|方法|Y|U|V|6∶1∶1|完整片名|
|---|---:|---:|---:|---:|---:|
|flat|−2.13473%|−2.12564%|−2.12911%|−2.13289%|7|
|orbit|−2.12981%|−2.12042%|−2.12402%|−2.12792%|7|
|short|−1.60901%|−1.60248%|−1.60446%|−1.60762%|7|
|fold|−1.62854%|−1.62150%|−1.62381%|−1.62707%|7|
|wide|−2.03869%|−2.02919%|−2.03263%|−2.03675%|7|
|cap|−2.05413%|−2.04472%|−2.04789%|−2.05217%|7|
|thin|−1.78866%|−1.78009%|−1.78331%|−1.78692%|7|
|edge|−1.81854%|−1.80976%|−1.81285%|−1.81673%|7|
|deep|−2.16811%|−2.15787%|−2.16169%|−2.16603%|7|
|budget|−2.01232%|−2.00224%|−2.00586%|−2.01025%|7|
|light|−1.77980%|−1.77143%|−1.77491%|−1.77814%|7|
|syntax|−1.33446%|−1.32994%|−1.33163%|−1.33354%|7|
|tied|−2.16238%|−2.15226%|−2.15616%|−2.16034%|7|
|fixed|−2.00295%|−1.99312%|−1.99678%|−2.00095%|7|
|plain|−1.88337%|−1.87572%|−1.87844%|−1.88180%|7|
|sum|−1.88338%|−1.87574%|−1.87845%|−1.88181%|7|
|reverse|−1.89430%|−1.88642%|−1.88962%|−1.89273%|7|
|floorceil|−2.17002%|−2.15977%|−2.16366%|−2.16794%|7|

[逐片逐 QP、分组结果及来源](results/atg_e10_20261217/Study/README.md)。
<!-- E10 Study -->

## 2026-12-17 · E10 A0　分离各类预测信息

LB_HIGH，重训练 Current，步长 1，QP22/27/32/37。CE32 为 4 条 C、3 条 E，每点 32 帧。分量分别积分后按 6∶1∶1 加权，片名等权。固定决策重放，CE32 主表全经原生解码，无补点。

|方法|Y|U|V|6∶1∶1|完整片名|
|---|---:|---:|---:|---:|---:|
|E4.1|−0.52036%|−0.51864%|−0.51964%|−0.52005%|7|
|base|−0.02784%|−0.02729%|−0.02748%|−0.02772%|7|
|baseT|−0.02534%|−0.02461%|−0.02487%|−0.02519%|7|
|baseK|+0.00078%|+0.00084%|+0.00071%|+0.00078%|7|
|H|−0.52978%|−0.52805%|−0.52813%|−0.52936%|7|
|P|−0.15462%|−0.15388%|−0.15468%|−0.15453%|7|
|S|−0.70434%|−0.70238%|−0.70108%|−0.70369%|7|
|F|−0.41400%|−0.41575%|−0.41343%|−0.41415%|7|
|V|−1.01351%|−1.00939%|−1.00882%|−1.01241%|7|
|R|−0.56593%|−0.56537%|−0.56561%|−0.56582%|7|
|M|−1.09414%|−1.08789%|−1.08945%|−1.09277%|7|
|A|−0.21279%|−0.21341%|−0.21309%|−0.21291%|7|
|K|−0.16991%|−0.17101%|−0.17165%|−0.17026%|7|
|SF|−0.86449%|−0.86364%|−0.86136%|−0.86399%|7|
|PH|−0.56753%|−0.56576%|−0.56585%|−0.56710%|7|
|VRM|−1.33361%|−1.32615%|−1.32858%|−1.33205%|7|
|PHSFAK|−1.24148%|−1.23881%|−1.23909%|−1.24085%|7|
|PHSFAKVRM|−2.01795%|−2.00913%|−2.01276%|−2.01620%|7|
|PHSFKVRM|−2.00861%|−1.99960%|−2.00339%|−2.00683%|7|

[逐片逐 QP、分组结果及来源](results/atg_e10_20261217/A0/README.md)。
<!-- E10 A0 -->

## 2026-12-14 · ATG-E3 独立闭环与 HHI BO

E3V1，8 bit 4:2:0，全帧，QP 标签 22、27、32、37，主方法 fluma 对独立参考 apair。主试验 224/224 点。含开发、连续长流、固定重建重放共 420 条登记，175 条四点比较完整。700 条单 QP 替换中 697 条有效，V1 single 对 explicit 的三条非单调诊断留空。无补点。下表单位为 %，单 QP 列只替换该点。另有 HHI 的 235 帧 BO 实验，相对 E2 ac32-mid 共 662,115 → 662,103 字节，无 HHI BD-rate。

| 范围 | Y | U | V | 6:1:1 | QP22 | QP27 | QP32 | QP37 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| D 4/4 | −0.45015 | −1.16887 | −0.98936 | −0.60739 | +0.00353 | −0.00007 | −0.25224 | −0.35976 |
| C 4/4 | −1.23360 | −2.11707 | −2.30986 | −1.47857 | −0.00330 | −0.10939 | −0.66130 | −0.71486 |
| CD 8/8 | −0.84187 | −1.64297 | −1.64961 | −1.04298 | +0.00012 | −0.05473 | −0.45677 | −0.53731 |

[独立结果、程序及输入摘要](results/atg_e3_20261214/README.md) · [各点和参考](results/atg_e3_20261214/pairing.csv) · [完整曲线](results/atg_e3_20261214/sequence_bdrate.csv) · [单 QP](results/atg_e3_20261214/qp_bdrate.csv) · [配置与范围汇总](results/atg_e3_20261214/summary.csv)

## 2026-12-14 · ATG-E2 固定语法熵载荷重编

开发、修订和冻结各 11、128、96 帧，主方法完整文件字节分别为 62,741 → 62,729、431,713 → 431,627、167,779 → 167,755。10 条主方法输入共 235 帧重建哈希匹配。仅存量码流同重建核验，无新增编码 RD 点，分量、6:1:1 与逐 QP BD-rate 均未测。[逐流与逐子流记录](results/atg_entropy_20261214/README.md)

## 2026-12-14 · ATG-S1 非 RD 核验

独立符号预测研究。数学测试 8/8 和未量化亮度样本 1,137 组，来源为[核验附表](results/atg_sign_20261214/README.md)。未编码，零 RD 点。Y/U/V、6:1:1 和逐 QP BD-rate 均未测，不并入 TS 数据集。

## 2026-12-09 · RE3 首批及原 Class B 更新

配置为修复版 LB。RE3 十组 CE 280/280、三组 B 33/60；原七种 B 136/140，修复版 B Current 20/20。四个剩余旧暂估均为 QP22，新三组的 27 个缺点未补。表内单位为 %，分量先独立积分再作 6:1:1 加权，B、CE、BCE 分别按 5、7、12 条序列等权。[实测码率、PSNR 和来源](results/re3_20261209/rd_points.csv) · [参考与归档说明](results/re3_20261209/README.md)

| 方法 | B 实测 | B 补点 | B/BCE 状态 | CE 6:1:1 | B Y | B U | B V | B 6:1:1 | BCE Y | BCE U | BCE V | BCE 6:1:1 |
|---|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| R14-3 | 20/20 | 0 | 实测 | −0.107812 | +0.006986 | −0.167019 | −0.496243 | −0.077668 | −0.067805 | −0.092498 | −0.262688 | −0.095252 |
| R8-12 | 20/20 | 0 | 实测 | −0.097559 | −0.024660 | −0.008357 | −0.143460 | −0.037472 | −0.034336 | −0.070647 | −0.303521 | −0.072523 |
| R13-2 | 20/20 | 0 | 实测 | −0.095500 | −0.015121 | +0.235534 | −0.090510 | +0.006788 | −0.055631 | +0.169101 | −0.258354 | −0.052880 |
| Fixed-NoPred | 20/20 | 0 | 实测 | −0.073983 | +0.024394 | −0.218465 | +0.158146 | +0.010756 | +0.003726 | −0.109890 | −0.221868 | −0.038675 |
| R8-11 | 18/20 | 2 | 暂估 | −0.131856 | −0.032374 | +0.021839 | −0.211882 | −0.048036 | −0.066828 | −0.240887 | −0.133597 | −0.096931 |
| R8-16 | 19/20 | 1 | 暂估 | −0.120534 | +0.008818 | +0.026148 | −0.016975 | +0.007760 | −0.008506 | −0.230458 | −0.255129 | −0.067078 |
| R6-4 | 19/20 | 1 | 暂估 | −0.119325 | −0.007571 | +0.274250 | −0.020577 | +0.026031 | −0.021740 | +0.051688 | −0.391332 | −0.058760 |
| R8-3 | 10/20 | 0 | 缺点 | −0.120483 | — | — | — | — | — | — | — | — |
| R8-17 | 12/20 | 0 | 缺点 | −0.132448 | — | — | — | — | — | — | — | — |
| R6-7 | 11/20 | 0 | 缺点 | −0.115081 | — | — | — | — | — | — | — | — |

12 月 8 日至 9 日的 BCE 更新依次为 R14-3 −0.096522 → −0.095252、R8-12 −0.071189 → −0.072523、R8-11 −0.096565 → −0.096931、R8-16 −0.075627 → −0.067078、R6-4 −0.040563 → −0.058760。前两组新增为全实测，后三组为暂估。[原 18 个位置](results/re3_20261209/previous_18_points.csv) · [现用四个补点](results/re3_20261209/b_imputed_points.csv) · [各序列新旧值](results/re3_20261209/changes_since_dec8.csv)

**十种 B 方法的逐 QP 分析。** 每列仅将该 QP 实测点替换 Current，括号为有效序列数；不足五条时为实测子集均值。零条有效记为“—”。[逐序列和分量](results/re3_20261209/b_bce_bdrate.csv)

| 方法 | QP22 | QP27 | QP32 | QP37 |
|---|---:|---:|---:|---:|
| R14-3 | +0.006007 (5/5) | −0.095899 (5/5) | +0.017164 (5/5) | −0.005096 (5/5) |
| R8-12 | +0.002278 (5/5) | −0.032261 (5/5) | −0.028829 (5/5) | +0.021519 (5/5) |
| R13-2 | +0.012569 (5/5) | −0.026940 (5/5) | +0.011158 (5/5) | +0.010107 (5/5) |
| Fixed-NoPred | +0.007525 (5/5) | −0.014651 (5/5) | +0.019109 (5/5) | −0.001110 (5/5) |
| R8-11 | +0.007676 (3/5) | −0.009481 (5/5) | −0.058720 (5/5) | +0.016473 (5/5) |
| R8-16 | +0.022062 (4/5) | −0.025067 (5/5) | −0.004846 (5/5) | +0.020215 (5/5) |
| R6-4 | +0.017027 (4/5) | −0.053366 (5/5) | +0.049106 (5/5) | +0.016673 (5/5) |
| R8-3 | — (0/5) | — (0/5) | −0.004057 (5/5) | +0.009826 (5/5) |
| R8-17 | — (0/5) | +0.069040 (2/5) | −0.024389 (5/5) | +0.004276 (5/5) |
| R6-7 | — (0/5) | +0.000627 (1/5) | +0.011650 (5/5) | −0.003711 (5/5) |

**RE3 十种 CE 方法。** 每组 28 点全实测，QP 列为七条序列平均的逐 QP 6:1:1。[逐序列和分量](results/re3_20261209/ce_bdrate.csv) · [全部 70 组](results/re3_20261209/ce_ranking.csv)

| 编号 | 方法 | C | E | CE Y | CE U | CE V | CE 6:1:1 | QP22 | QP27 | QP32 | QP37 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| RE3-01 | R8-2 | −0.045243 | −0.117025 | −0.018810 | −0.106381 | −0.388812 | −0.076007 | −0.002184 | −0.005872 | −0.064565 | −0.002634 |
| RE3-02 | R8-5 | −0.034137 | −0.100208 | −0.029702 | −0.201004 | −0.120407 | −0.062453 | −0.012298 | +0.059730 | −0.120038 | +0.011289 |
| RE3-03 | R8-13 | −0.085822 | −0.095427 | −0.028446 | −0.333135 | −0.215694 | −0.089938 | +0.008372 | −0.035027 | −0.058876 | −0.004226 |
| RE3-04 | R8-14 | +0.001147 | −0.137707 | −0.064974 | −0.061737 | −0.015313 | −0.058362 | −0.011625 | +0.059493 | −0.111355 | +0.006557 |
| RE3-05 | R9-4 | −0.037901 | −0.088106 | −0.011410 | −0.137904 | −0.268976 | −0.059418 | +0.015303 | +0.002637 | −0.071935 | −0.005067 |
| RE3-06 | R9-5 | −0.165943 | −0.085401 | −0.046576 | −0.290706 | −0.481233 | −0.131425 | +0.000080 | −0.053522 | −0.063367 | −0.014083 |
| RE3-07 | R9-6 | −0.061970 | −0.053994 | −0.046295 | +0.482869 | −0.673515 | −0.058552 | −0.008521 | +0.032633 | −0.088190 | +0.005087 |
| RE3-08 | R4-1 | −0.028989 | +0.093119 | +0.018781 | +0.084652 | −0.010592 | +0.023343 | +0.001554 | +0.042697 | −0.034352 | +0.013332 |
| RE3-09 | R4-2 | +0.026864 | −0.045810 | +0.028510 | −0.100410 | −0.104905 | −0.004282 | +0.000706 | +0.001003 | −0.002079 | −0.003964 |
| RE3-10 | R12-11 | −0.142613 | +0.043762 | −0.069977 | +0.155069 | −0.237109 | −0.062738 | −0.005176 | −0.046171 | −0.003749 | −0.007706 |

## 2026-12-08 · 修复版 RE1、RE2 完整 CE 及七组 B/BCE

范围为 LB。RE1 CE 560/560、RE2 CE 280/280；七组 B 实测 122/140，独立修复版 B Current 20/20。单位为 %。单序列先算 Y/U/V BD-rate 再用 6:1:1 加权，B 五条、CE 七条、BCE 十二条序列等权。[逐点码率、PSNR、实测状态](results/re1_re2_20261208/rd_points.csv) · [参考点](results/re1_re2_20261208/current_b.csv) · [文件与来源说明](results/re1_re2_20261208/README.md)

| 方法 | B 实测 | 补点 | B Y | B U | B V | B 6:1:1 | BCE Y | BCE U | BCE V | BCE 6:1:1 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| R8-11 | 17/20 | 3 | −0.031809 | +0.025960 | −0.212370 | −0.047158 | −0.066592 | −0.239170 | −0.133800 | −0.096565 |
| R14-3 | 17/20 | 3 | +0.009346 | −0.184871 | −0.516941 | −0.080717 | −0.066822 | −0.099937 | −0.271312 | −0.096522 |
| R8-16 | 15/20 | 5 | +0.010020 | −0.081104 | −0.081084 | −0.012758 | −0.008005 | −0.275147 | −0.281841 | −0.075627 |
| R8-12 | 18/20 | 2 | −0.021677 | −0.006230 | −0.137862 | −0.034269 | −0.033093 | −0.069761 | −0.301188 | −0.071189 |
| R13-2 | 20/20 | 0 | −0.015121 | +0.235534 | −0.090510 | +0.006788 | −0.055631 | +0.169101 | −0.258354 | −0.052880 |
| R6-4 | 15/20 | 5 | +0.022894 | +0.230881 | +0.189384 | +0.069704 | −0.009046 | +0.033618 | −0.303848 | −0.040563 |
| Fixed-NoPred | 20/20 | 0 | +0.024394 | −0.218465 | +0.158146 | +0.010756 | +0.003726 | −0.109890 | −0.221868 | −0.038675 |

本期 B/BCE 的 18 个临时补点分别为 QP22 的 15 个和 QP27 的 3 个。R13-2 的前次补点 B/BCE 为 −0.003897% / −0.057332%，Fixed-NoPred 为 +0.001619% / −0.042482%，本期两组均以完整实测登记。五组暂估和各序列直接实测可分别筛选。[逐序列 B 及 BCE 分量](results/re1_re2_20261208/b_bce_bdrate.csv) · [18 个补点定位](results/re1_re2_20261208/b_imputed_points.csv)

**七组 Class B 的逐 QP 分析**。下表为 6:1:1 BD-rate，每个目标 QP 仅取实测 Test。括号给出当列覆盖的序列数，覆盖不足五条时为所列子集的均值。每条原缺点仍为空。

| 方法 | QP22 | QP27 | QP32 | QP37 |
|---|---:|---:|---:|---:|
| R8-11 | +0.013676 (2/5) | −0.009481 (5/5) | −0.058720 (5/5) | +0.016473 (5/5) |
| R14-3 | +0.007059 (2/5) | −0.095899 (5/5) | +0.017164 (5/5) | −0.005096 (5/5) |
| R8-16 | −0.004311 (1/5) | −0.034014 (4/5) | −0.004846 (5/5) | +0.020215 (5/5) |
| R8-12 | +0.009113 (3/5) | −0.032261 (5/5) | −0.028829 (5/5) | +0.021519 (5/5) |
| R13-2 | +0.012569 (5/5) | −0.026940 (5/5) | +0.011158 (5/5) | +0.010107 (5/5) |
| R6-4 | +0.008837 (2/5) | +0.000550 (3/5) | +0.049106 (5/5) | +0.016673 (5/5) |
| Fixed-NoPred | +0.007525 (5/5) | −0.014651 (5/5) | +0.019109 (5/5) | −0.001110 (5/5) |

**RE1 与 RE2 的 30 组完整 CE**。下列各组均为七序列、28 个实测点；QP22/27/32/37 列为七条序列的逐 QP 加权 BD-rate。[逐序列及逐 QP 分量](results/re1_re2_20261208/ce_bdrate.csv) · [含较早 30 组的完整排名](results/re1_re2_20261208/ce_ranking.csv)

| 编号 | 实验 | C | E | CE Y | CE U | CE V | CE 6:1:1 | QP22 | QP27 | QP32 | QP37 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| RE1-01 | R14-4 | −0.136232 | +0.000215 | −0.082137 | +0.127769 | −0.256982 | −0.077755 | +0.003866 | −0.045980 | −0.026918 | −0.009011 |
| RE1-02 | R14-1 | −0.058202 | −0.048615 | −0.041357 | +0.117618 | −0.302219 | −0.054093 | −0.000817 | −0.039594 | −0.015092 | +0.001583 |
| RE1-03 | R14-2 | −0.096939 | +0.094498 | +0.004720 | +0.050302 | −0.197778 | −0.014894 | −0.007296 | +0.041529 | −0.040361 | −0.008768 |
| RE1-04 | R8-10 | −0.063756 | −0.123073 | −0.057556 | −0.169051 | −0.199033 | −0.089178 | +0.006546 | +0.012255 | −0.104006 | −0.004129 |
| RE1-05 | R8-11 | −0.185136 | −0.060816 | −0.091437 | −0.428548 | −0.077679 | −0.131856 | −0.001564 | −0.017616 | −0.107559 | −0.004504 |
| RE1-06 | R6-4 | −0.053771 | −0.206731 | −0.031860 | −0.107284 | −0.656156 | −0.119325 | +0.005373 | −0.025184 | −0.094924 | −0.003992 |
| RE1-07 | R4-4 | −0.069820 | −0.036038 | −0.029697 | −0.206069 | −0.058489 | −0.055342 | −0.009493 | −0.027868 | −0.011933 | −0.006005 |
| RE1-08 | R8-15 | +0.006506 | −0.114911 | −0.078787 | +0.020893 | +0.087592 | −0.045529 | −0.004279 | −0.015441 | −0.043162 | +0.017332 |
| RE1-09 | R8-16 | −0.075270 | −0.180885 | −0.020880 | −0.413749 | −0.425239 | −0.120534 | −0.013600 | −0.018068 | −0.080585 | −0.007760 |
| RE1-10 | R9-13 | −0.183275 | +0.166156 | −0.037168 | +0.466842 | −0.511983 | −0.033518 | −0.007427 | +0.005152 | −0.039639 | +0.008221 |
| RE1-11 | R8-1 | −0.065294 | −0.123727 | −0.048717 | −0.215406 | −0.214989 | −0.090337 | −0.003680 | −0.018628 | −0.066153 | −0.001345 |
| RE1-12 | R6-6 | −0.025039 | −0.142286 | −0.031406 | −0.129453 | −0.284409 | −0.075288 | −0.004678 | +0.025687 | −0.108813 | +0.013962 |
| RE1-13 | R6-7 | −0.105742 | −0.127533 | −0.064311 | −0.425536 | −0.109247 | −0.115081 | −0.015301 | +0.045952 | −0.146780 | +0.002651 |
| RE1-14 | R6-1 | −0.054407 | +0.071079 | +0.003114 | +0.355613 | −0.379316 | −0.000627 | +0.005754 | +0.033786 | −0.038820 | −0.001290 |
| RE1-15 | R15-11 | −0.070572 | +0.045390 | −0.036970 | +0.188479 | −0.133649 | −0.020874 | −0.006000 | −0.029682 | +0.008717 | +0.006017 |
| RE1-16 | R15-8 | −0.061142 | −0.036737 | −0.027075 | +0.117324 | −0.360336 | −0.050682 | −0.016099 | +0.001914 | −0.034060 | −0.002244 |
| RE1-17 | R8-17 | −0.220389 | −0.015193 | −0.072971 | −0.132590 | −0.489168 | −0.132448 | −0.015096 | −0.040181 | −0.056446 | −0.020569 |
| RE1-18 | R14-7 | 0.000000 | 0.000000 | 0.000000 | 0.000000 | 0.000000 | 0.000000 | 0.000000 | 0.000000 | 0.000000 | 0.000000 |
| RE1-19 | R2-1 | −0.068713 | −0.025344 | −0.008726 | −0.048170 | −0.300484 | −0.050126 | −0.006759 | −0.012905 | −0.032199 | +0.001630 |
| RE1-20 | Fixed-Gradient | −0.008863 | +0.033796 | +0.027367 | +0.076014 | −0.164858 | +0.009420 | +0.009453 | +0.011478 | −0.048080 | +0.037169 |
| RE2-01 | R9-2 | −0.102836 | −0.017613 | −0.048867 | −0.045258 | −0.192037 | −0.066312 | +0.001742 | −0.004041 | −0.048744 | −0.015498 |
| RE2-02 | R9-1 | −0.112716 | −0.122624 | −0.020609 | −0.256449 | −0.555593 | −0.116962 | +0.004736 | −0.001277 | −0.114122 | −0.006064 |
| RE2-03 | R8-8 | −0.037530 | −0.080845 | +0.002272 | +0.002309 | −0.464692 | −0.056094 | +0.000328 | −0.016829 | −0.029915 | −0.009400 |
| RE2-04 | R8-4 | −0.003436 | −0.107203 | +0.003241 | −0.347325 | −0.055377 | −0.047907 | −0.007818 | +0.076317 | −0.132342 | +0.017197 |
| RE2-05 | R8-7 | −0.069298 | +0.040386 | −0.008497 | +0.176105 | −0.303449 | −0.022291 | −0.005364 | +0.034889 | −0.060074 | +0.008550 |
| RE2-06 | R9-7 | −0.098791 | −0.001978 | −0.052511 | −0.079505 | −0.063825 | −0.057299 | +0.004996 | +0.005295 | −0.058964 | −0.008558 |
| RE2-07 | R8-18 | −0.121799 | −0.074171 | −0.073694 | −0.021446 | −0.347489 | −0.101387 | −0.007331 | −0.002259 | −0.075965 | −0.015495 |
| RE2-08 | R8-3 | −0.125074 | −0.114361 | −0.052744 | −0.237022 | −0.410377 | −0.120483 | −0.005719 | −0.041944 | −0.067922 | −0.004576 |
| RE2-09 | R8-6 | −0.094075 | −0.111852 | −0.065292 | −0.222241 | −0.199559 | −0.101694 | −0.006071 | +0.032538 | −0.127459 | +0.000448 |
| RE2-10 | R15-4 | −0.020826 | −0.011141 | −0.052494 | +0.445539 | −0.263973 | −0.016675 | −0.003829 | +0.006056 | −0.024555 | +0.005697 |

## 2026-12-04 · TS-RE1 首批 LB CE

20 组 CE 中 9 组完整、1 组部分、10 组未回点。以下为修复版 Current 上的实测，0 补点。RE1-B1/B2 的 B 测试各 0/20，独立复用的 B_Current 为 18/20。CE 对 C 四条和 E 三条共七条序列等权。[逐点码率、PSNR 和 Current](results/ts_re1_20261204/rd_points.csv) · [逐序列、分量、QP 及单元格来源说明](results/ts_re1_20261204/README.md)

| RE1 | 方法 | 实测 / 28 | CE Y (%) | CE U (%) | CE V (%) | C 6:1:1 (%) | E 6:1:1 (%) | CE 6:1:1 (%) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 01 | R14-4 | 28 | −0.082137 | +0.127769 | −0.256982 | −0.136232 | +0.000215 | −0.077755 |
| 02 | R14-1 | 28 | −0.041357 | +0.117618 | −0.302219 | −0.058202 | −0.048615 | −0.054093 |
| 03 | R14-2 | 28 | +0.004720 | +0.050302 | −0.197778 | −0.096939 | +0.094498 | −0.014894 |
| 04 | R8-10 | 28 | −0.057556 | −0.169051 | −0.199033 | −0.063756 | −0.123073 | −0.089178 |
| 05 | R8-11 | 28 | −0.091437 | −0.428548 | −0.077679 | −0.185136 | −0.060816 | −0.131856 |
| 06 | R6-4 | 28 | −0.031860 | −0.107284 | −0.656156 | −0.053771 | −0.206731 | −0.119325 |
| 07 | R4-4 | 28 | −0.029697 | −0.206069 | −0.058489 | −0.069820 | −0.036038 | −0.055342 |
| 08 | R8-15 | 28 | −0.078787 | +0.020893 | +0.087592 | +0.006506 | −0.114911 | −0.045529 |
| 09 | R8-16 | 28 | −0.020880 | −0.413749 | −0.425239 | −0.075270 | −0.180885 | −0.120534 |
| 10 | R9-13 | 20 | — | — | — | — | +0.166156 | — |

R9-13 缺 BasketballDrill、BQMall 各四个 QP。其五条完整实测曲线的子集均值 Y/U/V/6:1:1 为 +0.059572%/+0.767075%/−0.389806%/+0.091837%。下表按列仅替换一个 QP 的实测测试点。前九组各列为 7/7，第十组另列五序列子集。[各 QP 分量与覆盖](results/ts_re1_20261204/bdrate.csv)

| 方法 / 范围，6:1:1 (%) | QP22 | QP27 | QP32 | QP37 |
|---|---:|---:|---:|---:|
| R14-4 CE | +0.00387 | −0.04598 | −0.02692 | −0.00901 |
| R14-1 CE | −0.00082 | −0.03959 | −0.01509 | +0.00158 |
| R14-2 CE | −0.00730 | +0.04153 | −0.04036 | −0.00877 |
| R8-10 CE | +0.00655 | +0.01226 | −0.10401 | −0.00413 |
| R8-11 CE | −0.00156 | −0.01762 | −0.10756 | −0.00450 |
| R6-4 CE | +0.00537 | −0.02518 | −0.09492 | −0.00399 |
| R4-4 CE | −0.00949 | −0.02787 | −0.01193 | −0.00600 |
| R8-15 CE | −0.00428 | −0.01544 | −0.04316 | +0.01733 |
| R8-16 CE | −0.01360 | −0.01807 | −0.08058 | −0.00776 |
| R9-13 子集（5/7） | −0.00552 | +0.07373 | −0.00683 | +0.03009 |

## 2026-12-04 · 修复版两组 LB B 首批回传与同批 CE 收齐

修复版 LB。B_Current、R13-2、Fixed-NoPred 各 17/20 点实测。三组均缺 MarketPlace、BasketballDrive、BQTerrace 的 QP22。登记版 Current 有 20/20 个通过点，与本轮已回传的 17 个参考点逐项匹配。下列 B 及 BCE 数值按本次授权代入三个登记版 Current 的 QP22 元组。百分数均为分量 BD-rate 及其 6:1:1 加权值。[逐点与来源](results/bugfix_b_20261204/README.md) · [逐序列、类别与 QP](results/bugfix_b_20261204/b_bce_bdrate.csv)

| 方法 | 范围 | 实测＋补点 | Y (%) | U (%) | V (%) | 6:1:1 (%) |
|---|---|---:|---:|---:|---:|---:|
| R13-2 | B 暂估 | 17＋3 | −0.009398 | +0.170407 | −0.145192 | −0.003897 |
| R13-2 | BCE 暂估 | 45＋3 | −0.053247 | +0.141965 | −0.281139 | −0.057332 |
| Fixed-NoPred | B 暂估 | 17＋3 | +0.029678 | −0.235938 | +0.070820 | +0.001619 |
| Fixed-NoPred | BCE 暂估 | 45＋3 | +0.005928 | −0.117171 | −0.258253 | −0.042482 |
| R8-9 | CE 完整 | 28＋0 | −0.032760 | −0.281149 | −0.326356 | −0.100508 |
| R14-5 | CE 完整 | 28＋0 | +0.029094 | +0.092788 | −0.514619 | −0.030908 |

| B 逐 QP 6:1:1 (%) | QP22（2/5） | QP27（5/5） | QP32（5/5） | QP37（5/5） |
|---|---:|---:|---:|---:|
| R13-2 | +0.00458 | −0.02694 | +0.01116 | +0.01011 |
| Fixed-NoPred | −0.00458 | −0.01465 | +0.01911 | −0.00111 |

QP22 的有效序列为 RitualDance、Cactus。每列只替换目标 QP 的实测测试点。12 月 3 日快照的 B 测试点为 0/40，本次为 34/40。新十组 CE 由 276/280 至 280/280。新增 QP22 为 R8-9 的 BQMall、PartyScene、KristenAndSara 和 R14-5 的 PartyScene。[补齐方法的四点与逐 QP 明细](results/bugfix_b_20261204/ce_completed_bdrate.csv)

## 修复版 Current 的 LB CE 复测

### 2026-12-03 10:20 · 原 20 组终版

修复版 Current 为 `anchor_bugfix_20261201`。累计 560/560 实测、140/140 条四点序列曲线、0 补点。相比 12 月 2 日 18:38 新增 106 点，上批 454 点的 RD 和编解码时间逐项一致。QP22/27/32/37 各有 140 个实测结果。表中单位为 %。[逐点码率、PSNR 与计时](results/bugfix_20261203/bugfix20/rd_points.csv) · [逐序列、逐 QP 及分量 BD-rate](results/bugfix_20261203/bugfix20/bdrate.csv)

| 方法 | 实测点 / 28 | CE Y | CE U | CE V | C 6:1:1 | E 6:1:1 | CE 6:1:1 |
|---|---:|---:|---:|---:|---:|---:|---:|
| R8-12 | 28 | −0.041248 | −0.115139 | −0.417850 | −0.154451 | −0.021704 | −0.097559 |
| R13-2 | 28 | −0.084568 | +0.121649 | −0.378243 | −0.083562 | −0.111417 | −0.095500 |
| R15-17 | 28 | −0.091572 | +0.049700 | −0.158687 | −0.075329 | −0.091601 | −0.082302 |
| Fixed-NoPred | 28 | −0.011037 | −0.032337 | −0.493306 | −0.127252 | −0.002957 | −0.073983 |
| R6-2 | 28 | +0.011670 | −0.189910 | −0.423315 | −0.084112 | −0.046285 | −0.067901 |
| R14-9 | 28 | −0.034457 | −0.135687 | −0.193179 | −0.100977 | −0.021582 | −0.066951 |
| R6-3 | 28 | −0.049486 | −0.152979 | −0.042896 | −0.094769 | −0.017372 | −0.061599 |
| R7-1 | 28 | +0.001873 | −0.241329 | −0.262119 | −0.010770 | −0.129201 | −0.061526 |
| R15-14 | 28 | −0.052718 | +0.179758 | −0.318829 | −0.053683 | −0.061240 | −0.056922 |
| Fixed-Directional | 28 | −0.061199 | +0.262456 | −0.340156 | −0.134764 | +0.049924 | −0.055612 |
| R2-2 | 28 | −0.027794 | −0.153558 | −0.102282 | −0.079415 | −0.017372 | −0.052825 |
| R6-5 | 28 | −0.026660 | −0.078024 | −0.170523 | +0.016451 | −0.141082 | −0.051063 |
| R15-2 | 28 | −0.007426 | +0.204966 | −0.401505 | −0.056809 | +0.005425 | −0.030137 |
| R9-3 | 28 | +0.001819 | +0.001047 | −0.236507 | −0.165255 | +0.154848 | −0.028068 |
| R13-1 | 28 | −0.012545 | +0.006448 | −0.136404 | −0.099250 | +0.072476 | −0.025653 |
| R15-3 | 28 | −0.044247 | +0.410081 | −0.336804 | −0.033690 | −0.011141 | −0.024026 |
| R14-10 | 28 | −0.010614 | +0.111705 | −0.215273 | −0.092301 | +0.074286 | −0.020907 |
| R7-2 | 28 | +0.004627 | +0.079191 | −0.091223 | +0.032511 | −0.038759 | +0.001967 |
| R3-2 | 28 | +0.008577 | +0.191674 | +0.108455 | −0.030010 | +0.142561 | +0.043949 |
| R3-1 | 28 | +0.033655 | +0.108573 | +0.058501 | −0.026202 | +0.142561 | +0.046125 |

### 2026-12-03 10:20 · 新 10 组 CE 和 2 组 B 首次收件

新 CE 为 276/280 个实测点、66/70 条完整序列曲线，8 组完整 CE，2 组部分。QP22/27/32/37 分别为 66/70/70/70 个实测点，每个 QP 计划 70 点。两轮 CE 均匹配同一修复版 Current。表内完整类别各自登记，单位为 %。[逐点码率、PSNR 与证据](results/bugfix_20261203/next10/rd_points.csv) · [逐序列、逐 QP 及分量 BD-rate](results/bugfix_20261203/next10/bdrate.csv)

| 方法 | 实测点 / 28 | CE Y | CE U | CE V | C 6:1:1 | E 6:1:1 | CE 6:1:1 |
|---|---:|---:|---:|---:|---:|---:|---:|
| R14-3 | 28 | −0.121227 | −0.039269 | −0.095863 | −0.096115 | −0.123407 | −0.107812 |
| R14-13 | 28 | −0.078794 | +0.220749 | −0.494616 | −0.093114 | −0.093616 | −0.093329 |
| R15-18 | 28 | −0.115016 | +0.211055 | −0.079774 | −0.053540 | −0.091601 | −0.069852 |
| R15-7 | 28 | −0.028593 | +0.080770 | −0.431233 | −0.086639 | −0.036737 | −0.065252 |
| R14-12 | 28 | −0.056583 | +0.104063 | −0.229134 | −0.103959 | +0.003114 | −0.058071 |
| R14-11 | 28 | −0.006949 | +0.059437 | −0.191078 | −0.092274 | +0.072476 | −0.021667 |
| R14-8 | 28 | −0.008212 | +0.230880 | −0.083408 | +0.017015 | +0.005955 | +0.012275 |
| R15-13 | 28 | +0.019292 | +0.292641 | −0.279539 | +0.045008 | −0.022428 | +0.016107 |
| R14-5 | 27 | — | — | — | — | −0.023717 | — |
| R8-9 | 25 | — | — | — | — | — | — |

R14-5 缺 PartyScene QP22。R8-9 缺 BQMall、PartyScene、KristenAndSara 的 QP22。B_R13-2 和 B_Fixed-NoPred 各为 0/20 实测，另列的 B_Current 为 0/20，与方法点分别计数。对应 B、BCE 及逐 QP B 均留空。新批分表、总表和服务器来源清单的指纹见[来源登记](results/bugfix_20261203/next10/sources.json)。

### 2026-12-02 · 前两批数值存档

2026-12-02 18:38 收件。对照为 `anchor_bugfix_20261201`。20 组共 560 点，累计 454 个有效实测点、106 个缺点、0 个补点，93/140 条序列曲线四点齐全。相对首批新增 239 点，已登记的 215 个实测点全部保留，码率、三分量 PSNR 和编解码时间均相同。本表单位为 %，CE 的七条序列等权。[第二批逐点记录与来源指纹](results/bugfix20_lb_ce_20261202_1838/README.md)

| 实验 | 实测点 | CE Y | CE U | CE V | C 6:1:1 | E 6:1:1 | CE 6:1:1 |
|---|---:|---:|---:|---:|---:|---:|---:|
| R13-2 | 28 | −0.084568 | +0.121649 | −0.378243 | −0.083562 | −0.111417 | −0.095500 |
| Fixed-NoPred | 28 | −0.011037 | −0.032337 | −0.493306 | −0.127252 | −0.002957 | −0.073983 |
| R6-2 | 28 | +0.011670 | −0.189910 | −0.423315 | −0.084112 | −0.046285 | −0.067901 |
| R6-3 | 28 | −0.049486 | −0.152979 | −0.042896 | −0.094769 | −0.017372 | −0.061599 |
| R7-1 | 28 | +0.001873 | −0.241329 | −0.262119 | −0.010770 | −0.129201 | −0.061526 |
| Fixed-Directional | 28 | −0.061199 | +0.262456 | −0.340156 | −0.134764 | +0.049924 | −0.055612 |
| R2-2 | 28 | −0.027794 | −0.153558 | −0.102282 | −0.079415 | −0.017372 | −0.052825 |
| R6-5 | 28 | −0.026660 | −0.078024 | −0.170523 | +0.016451 | −0.141082 | −0.051063 |
| R13-1 | 28 | −0.012545 | +0.006448 | −0.136404 | −0.099250 | +0.072476 | −0.025653 |
| R7-2 | 28 | +0.004627 | +0.079191 | −0.091223 | +0.032511 | −0.038759 | +0.001967 |
| R3-2 | 28 | +0.008577 | +0.191674 | +0.108455 | −0.030010 | +0.142561 | +0.043949 |
| R3-1 | 28 | +0.033655 | +0.108573 | +0.058501 | −0.026202 | +0.142561 | +0.046125 |

部分组每组计划 28 点。R8-12、R9-3、R14-9、R14-10、R15-2、R15-3 分别收到 24、24、22、20、19、9 点。R15-17 和 R15-14 各为 0 点。这八组的完整 CE 均留空。修复版 Class B、BCE 也均留空。

逐 QP 正式结果按目标点替换口径登记。QP22/27/32/37 分别有 93/115/122/124 条实测序列结果，各列分母为 140。四点及逐 QP 的 1,000 条序列和分组记录中，767 条可计算，233 条按覆盖留空。[四点、逐 QP 分量及 6:1:1 BD-rate](results/bugfix20_lb_ce_20261202_1838/bdrate.csv)

首批快照（同日 11:22）为 215/560 点、36/140 条完整曲线、5 组完整 CE、6 组部分、9 组无点。五个已完成方法的数值与上表对应行相同。Fixed-Directional、R2-2、R6-3、R6-5、R13-2、R7-1 当时分别为 20、21、17、12、4、1 点。首批的逐点、逐 QP 数值及工作簿指纹可独立查询。[首批数值存档](results/bugfix20_lb_ce/README.md)

## 记录口径

- 唯一基线为 **Current**。整体 BD-rate 使用实验曲线对 Current 计算；QP 分析每列只替换对应实验点，其余使用 Current，计算规则见第18节。单位均为 **%**，负数表示改善。
- 每序列先分别计算 Y/U/V 的四点 PCHIP BD-rate，再计算 `BD611=(6*BD_Y+BD_U+BD_V)/8`；不先加权 PSNR。
- 类别和类别组合均按序列等权。完整 CE 为 `(4*C+3*E)/7`，BCE 为 `(5*B+4*C+3*E)/12`，CD 为 `(4*C+4*D)/8`。
- QP 为 22/27/32/37；LB 沿用半帧实验口径。CE、B、BCE、CD 的完整点数分别为 28、20、48、32。
- 下列 LB CE 表中，Y/U/V 是该行所列 CE 集合的分量均值；C、E、CE 列均为 BD611。A3 的六序列子集单独标明。
- `实测`表示源结果中有该点数值；不等于本轮重新编码或完成服务器程序身份、帧范围、解码 hash 核验。具体核验范围见来源报告。
- `*`表示对应统计范围内含 Current anchor 补点；不算实测。`—`表示尚无已记录数值，不是 0%。
- `excluded_unreliable`保留用户排除的原始结果，不参与BD-rate。序列/组级CSV中的`measured_points`包含收到但排除的数值点，纳入资格以`status/scope_status`为准。
- 汇总 BD-rate 显示六位小数；逐 QP Markdown 显示四位，CSV 保留源表数值。R8 原先仅外部转录的部分已由本地源表复算。

## 1. 固定 predictor

### LB CE

| 实验 | 运行名 | Y | U | V | C | E | CE | 数据状态 |
|---|---|---:|---:|---:|---:|---:|---:|---|
| Fixed-NoPred | nopred | -0.050246 | -0.051759 | -0.100513 | -0.120237 | +0.027972 | -0.056719 | 28 实测 |
| Fixed-Gradient | gradient | +0.091349 | +0.095547 | +0.033361 | +0.009162 | +0.185242 | +0.084625 | 28 实测 |
| Fixed-Directional | directional | -0.015650 | +0.049812 | -0.248849 | -0.118621 | +0.072720 | -0.036617 | 28 实测 |

### LB B / BCE

| 实验 | 范围 | 序列数 | Y | U | V | BD611 | 数据状态 |
|---|---|---:|---:|---:|---:|---:|---|
| Fixed-NoPred | B | 5 | -0.021930 | +0.044498 | -0.078398 | -0.020685 | 20 实测 |
| Fixed-NoPred | BCE | 12 | -0.038448 | -0.011652 | -0.091298 | -0.041705 | 48 实测 |
| Fixed-Directional | B | 5 | -0.010671 | -0.094978 | -0.116428 | -0.034429 | 20 实测 |
| Fixed-Directional | BCE | 12 | -0.013576 | -0.010517 | -0.193674 | -0.035706 | 48 实测 |

Fixed-Gradient 未记录 LB B/BCE 结果。

### RA CD

此表 Y/U/V 为 CD 八序列的分量均值；C、D、CD 均为 BD611。

| 实验 | Y | U | V | C | D | CD | 数据状态 |
|---|---:|---:|---:|---:|---:|---:|---|
| Fixed-NoPred | +0.009705 | -0.126855 | +0.002114 | +0.009698 | -0.026326 | -0.008314 | 32 实测 |
| Fixed-Gradient | +0.038860 | +0.002799 | +0.089975 | +0.035531 | +0.045953 | +0.040742 | 32 实测 |
| Fixed-Directional | +0.021983 | -0.131744 | +0.025239 | +0.010504 | -0.004156 | +0.003174 | 32 实测 |

来源：[LB CE 结果](TS_Fixed_Predictor_LB_CE_Results.md)、[LB BCE / RA CD 结果](TS_Fixed_Predictor_LB_BCE_RA_CD_Results.md)。
数值汇总：`runs/ts_fixed_LB_CE_half/external_analysis_611/summary.csv`。

## 2. 条件 / 历史选择第一轮：LB CE

| 实验 | 运行名 | Y | U | V | C | E | CE / 子集 | 数据状态 |
|---|---|---:|---:|---:|---:|---:|---:|---|
| N1 | q32 | +0.015520 | +0.416710 | -0.266407 | -0.028029 | +0.108370 | +0.030428 | 28 实测，7 序列 |
| N2 | conf2 | -0.016383 | +0.434797 | +0.013885 | -0.033127 | +0.146366 | +0.043798 | 28 实测，7 序列 |
| A1* | prev | -0.040073 | +0.152680 | -0.052428 | -0.029160 | -0.002006 | -0.017523 | 27 实测 + 1 补点，7 序列 |
| A2* | ewma | -0.003105 | -0.019999 | -0.003189 | -0.022245 | +0.017463 | -0.005227 | 25 实测 + 3 补点，7 序列 |
| A3* | q32_ewma | +0.004269 | +0.107116 | +0.045031 | +0.050845 | -0.006405 | +0.022220 | 仅 6 序列，20 实测 + 4 补点 |

A1 补 PartyScene QP22。A2 补 BQMall、PartyScene、FourPeople QP22。
A3 源表有 22/28 个实测点；PartyScene 缺 QP22、QP27，整条曲线未计入。
其可计算集合为 C 三序列 + E 三序列，补 BQMall、FourPeople、Johnny、KristenAndSara QP22；
表中 C 是三序列均值，最后一列数值是六序列均值，不是完整 CE。

来源：[第一轮初步结果，2026-09-18](TS_Conditional_Predictor_Preliminary_Results_20260918.md)。
数值汇总：`runs/ts_conditional_partial_20260918/summary.csv`。本轮未记录 B/RA 结果。

## 3. R2：LB CE

| 实验 | 运行名 | Y | U | V | C | E | CE | 数据状态 |
|---|---|---:|---:|---:|---:|---:|---:|---|
| R2-1 | r2_modal | +0.045855 | +0.424485 | -0.150873 | +0.016138 | +0.138532 | +0.068593 | 28 实测 |
| R2-2 | r2_risk | -0.039750 | +0.395773 | -0.426820 | +0.022917 | -0.109174 | -0.033694 | 28 实测 |
| R2-3 | r2_cn_log | -0.025659 | +0.178304 | -0.117459 | -0.076790 | +0.075229 | -0.011639 | 28 实测 |
| R2-4 | r2_cn_frac | +0.000010 | +0.020674 | -0.066067 | -0.083209 | +0.097723 | -0.005667 | 28 实测，已补齐 |

R2-4 的 PartyScene QP22 已有实测：6338.6432 kbps，PSNR-Y/U/V 为 38.4830 / 41.0634 / 41.7512 dB。
上表使用完整四点结果；2026-09-19 旧版补点暂估 CE 为 -0.004392%，仅作变更留痕。
来源：[R2 历史结果](TS_Predictor_R2_LB_CE_Results_20260919.md)、[本次源表明细与完整结果](results/r2.md)。本轮未记录 B/RA 结果。

## 4. R3

### LB CE

| 实验 | 运行名 | Y | U | V | C | E | CE | 数据状态 |
|---|---|---:|---:|---:|---:|---:|---:|---|
| R3-1 | r3_risk_guard | -0.057117 | -0.102373 | -0.301228 | -0.142806 | -0.027263 | -0.093288 | 28 实测 |
| R3-2 | r3_risk_guard_y | -0.043128 | -0.056573 | -0.314118 | -0.117247 | -0.027263 | -0.078682 | 28 实测 |
| R3-3 | r3_cn_guard | +0.022586 | -0.020652 | -0.208170 | -0.031586 | +0.014900 | -0.011663 | 28 实测 |
| R3-4 | r3_cn_guard_y | +0.015338 | -0.021443 | -0.188623 | -0.036995 | +0.014900 | -0.014754 | 28 实测 |

### LB B / BCE

| 实验 | 范围 | 序列数 | Y | U | V | BD611 | 数据状态 |
|---|---|---:|---:|---:|---:|---:|---|
| R3-1 | B | 5 | +0.002709 | +0.034843 | -0.456268 | -0.050647 | 20 实测，2026-09-24 核对 |
| R3-1 | BCE | 12 | -0.032189 | -0.045200 | -0.365828 | -0.075521 | 48 实测，2026-09-24 核对 |
| R3-2* | B | 5 | +0.009175 | -0.029917 | -0.365384 | -0.042531 | 17 实测 + 3 补点，2026-09-21 |
| R3-2* | BCE | 12 | -0.021335 | -0.045466 | -0.335479 | -0.063619 | 45 实测 + 3 补点，2026-09-21 |

R3-2 的 B 补 MarketPlace、BasketballDrive、BQTerrace QP22。
R3-1 已使用补齐结果，旧 B/BCE 暂估值分别为 -0.050053% / -0.075273%（含 4 个 QP22 补点），仅作版本留痕，不再作为当前值。

来源：[R3 CE](TS_Predictor_R3_LB_CE_Results_20260920.md)、[R3 B 初步结果](TS_Predictor_R3B_R4_Results_20260921.md)、[R6 报告中的 R3-1 完整 BCE 核对](TS_Predictor_R6_LB_CE_Results_20260924.md)。
派生数据：`runs/ts_r3_results_20260920/base/summary.csv`、`runs/ts_r34_results_20260921/summary.csv`、`runs/ts_r6_results_20260924/summary.csv`。

### 本次补登记的 AI / RA 数值

| 实验 | 配置 / 范围 | 有效序列数 | Y | U | V | BD611 | 数据状态 |
|---|---|---:|---:|---:|---:|---:|---|
| R3-1 | AI / B | 5/5 | -0.005090 | +0.041338 | +0.001246 | +0.001506 | 20 实测 |
| R3-1 | AI / C | 4/4 | -0.001302 | +0.003758 | -0.017290 | -0.002668 | 16 实测 |
| R3-1 | AI / E | 3/3 | +0.000019 | +0.044070 | -0.110485 | -0.008288 | 12 实测 |
| R3-1 | AI / CE | 7/7 | -0.000736 | +0.021035 | -0.057231 | -0.005076 | 28 实测 |
| R3-1 | AI / BCE | 12/12 | -0.002550 | +0.029494 | -0.032865 | -0.002334 | 48 实测 |
| R3-1 | RA / C | 4/4 | +0.024440 | -0.043129 | +0.029340 | +0.016607 | 16 实测 |
| R3-1 | RA / B 可用子集 | 3/5 | -0.015743 | -0.031420 | -0.266276 | -0.049019 | 仅 BQTerrace、Cactus、RitualDance |
| R3-1 | RA / BC 可用子集 | 7/9 | +0.007219 | -0.038111 | -0.097353 | -0.011519 | 上述 B 三序列 + C 四序列 |

R3-1 RA 共 35 个 Test 实测点：MarketPlace QP22 缺失，不擅自补点；
BasketballDrive QP37 的 **Current Reference** 状态为 `fail(md5 mismatch).`，其数值保留但整条序列不计算 BD-rate。
这两条序列均不参与 RA 可用子集均值，未登记完整 RA B/BC 结果。
以上为本次源表数值核对，不等于服务器模式、配置/帧范围和解码身份已认证。详见 [R3 明细](results/r3.md)。

## 5. R4：LB CE

| 实验 | 运行名 | Y | U | V | C | E | CE | 数据状态 |
|---|---|---:|---:|---:|---:|---:|---:|---|
| R4-1 | r4_identity_only | -0.028128 | +0.194720 | -0.344473 | -0.058883 | -0.014391 | -0.039815 | 28 实测 |
| R4-2 | r4_magnitude_only | -0.034517 | +0.198074 | -0.125717 | +0.000618 | -0.040124 | -0.016843 | 28 实测 |
| R4-3 | r4_guard_rescue | -0.057117 | -0.102373 | -0.301228 | -0.142806 | -0.027263 | -0.093288 | 28 实测 |
| R4-4 | r4_directional_risk | -0.049793 | +0.211758 | -0.113633 | -0.094167 | +0.067039 | -0.025079 | 28 实测 |
| R4-5 | r4_causal_models | -0.028577 | +0.059553 | -0.410078 | -0.086370 | -0.037086 | -0.065248 | 28 实测 |
| R4-6 | r4_signed_plane | -0.032598 | +0.171234 | -0.145417 | -0.066500 | +0.039150 | -0.021221 | 28 实测 |

来源：[R4 结果，2026-09-21](TS_Predictor_R3B_R4_Results_20260921.md)。
数值汇总：`runs/ts_r34_results_20260921/summary.csv`。本轮未记录 B/RA 结果。

## 6. R5：LB CE

| 实验 | 运行名 | Y | U | V | C | E | CE | 数据状态 |
|---|---|---:|---:|---:|---:|---:|---:|---|
| R5-1 | r5_margin_first | -0.057117 | -0.102373 | -0.301228 | -0.142806 | -0.027263 | -0.093288 | 28 实测 |
| R5-2 | r5_current_veto | -0.057117 | -0.102373 | -0.301228 | -0.142806 | -0.027263 | -0.093288 | 28 实测 |

来源：[R5 结果，2026-09-23](TS_Predictor_R5_LB_CE_Results_20260923.md)。本轮未记录 B/RA 结果。

## 7. R6：LB CE

| 实验 | 运行名 | Y | U | V | C | E | CE | 数据状态 |
|---|---|---:|---:|---:|---:|---:|---:|---|
| R6-1 | r6_dense_nopred | -0.043317 | +0.156916 | +0.002303 | -0.132566 | +0.147389 | -0.012585 | 28 实测 |
| R6-2 | r6_reject_nopred | -0.053239 | -0.016591 | -0.401349 | -0.058632 | -0.136890 | -0.092172 | 28 实测 |
| R6-3 | r6_trim_cost | -0.028068 | +0.378290 | -0.418761 | +0.036189 | -0.109174 | -0.026110 | 28 实测 |
| R6-4 | r6_trim_saving | +0.012751 | +0.309312 | -0.442588 | +0.009674 | -0.029456 | -0.007096 | 28 实测 |
| R6-5 | r6_sparse_max | -0.067972 | +0.097135 | -0.077627 | -0.121880 | +0.049245 | -0.048541 | 28 实测 |
| R6-6 | r6_sparse_mean | -0.063567 | +0.165628 | -0.018705 | -0.089691 | +0.051198 | -0.029310 | 28 实测 |
| R6-7 | r6_sparse_min | -0.050971 | +0.073523 | +0.100248 | -0.087452 | +0.078087 | -0.016507 | 28 实测 |

来源：[R6 结果，2026-09-24](TS_Predictor_R6_LB_CE_Results_20260924.md)。
上述 CE 历史数值汇总：`runs/ts_r6_results_20260924/summary.csv`，仅取 `reference=Current`。

### 本次补登记的 R6-2 LB B / BCE

| 实验 | 范围 | 序列数 | Y | U | V | BD611 | 数据状态 |
|---|---|---:|---:|---:|---:|---:|---|
| R6-2 | B | 5 | -0.042044 | +0.015689 | -0.191479 | -0.053507 | 20 实测 |
| R6-2 | BCE | 12 | -0.048574 | -0.003141 | -0.313903 | -0.076061 | 48 实测 |

来源：`experiments/ts_predictor_r6/R6_2_JVET-hhi.xlsm`，本次逐点提取见 [R6 明细](results/r6.md)。
其它 R6 方法未记录 B 结果；本轮未记录 RA 结果。

## 8. R7：LB CE

| 实验 | 运行名 | Y | U | V | C | E | CE | 数据状态 |
|---|---|---:|---:|---:|---:|---:|---:|---|
| R7-1 | rate_raw | -0.073791 | -0.041468 | -0.080177 | -0.075661 | -0.063733 | -0.070549 | 28 实测 |
| R7-2 | rate_guard | -0.030904 | -0.023212 | +0.068562 | -0.016224 | -0.019223 | -0.017510 | 28 实测 |

来源：[R7 结果，2026-09-25](TS_Predictor_R7_Evidence_for_R8.md)。
数值汇总：`runs/ts_r8_design/r7_evidence/summary.csv`。本轮未记录 B/RA 结果。

## 9. R8：LB CE

编号对应 `R8_MODE`，沿用源码和原报告的编号，不重新排序。

- `核`：本次已从本地工作簿复算，并与准确配对的实验 CSV 核对 RD 数值。
- 全 24 组共 670 实测 + 2 补点；R8-23/24 各补 PartyScene QP22，其余各 28 实测。
- 上一版仅将新增 17 组记为外部报告转录；本次已有本地源表依据，状态更新为数值已核对。

| 实验 | 方法标识 | Y | U | V | C | E | CE | 数据状态 |
|---|---|---:|---:|---:|---:|---:|---:|---|
| R8-1 | Raw + Smax | -0.021926 | +0.049023 | +0.045918 | -0.101177 | +0.124224 | -0.004577 | 核，28 实测 |
| R8-2 | Raw + Smean | -0.006910 | +0.098438 | -0.082671 | -0.100716 | +0.126795 | -0.003211 | 核，28 实测 |
| R8-3 | Raw + Smin | +0.003736 | +0.314735 | +0.064537 | -0.020789 | +0.144878 | +0.050211 | 核，28 实测 |
| R8-4 | Guard + Smax | -0.094934 | +0.067042 | +0.155384 | -0.096219 | +0.027033 | -0.043397 | 核，28 实测 |
| R8-5 | Guard + Smean | -0.052862 | +0.156986 | +0.335323 | +0.015701 | +0.030147 | +0.021893 | 核，28 实测 |
| R8-6 | Guard + Smin | -0.099975 | -0.056284 | +0.219096 | -0.155907 | +0.080406 | -0.054630 | 核，28 实测 |
| R8-7 | dense 未接受候选→NoPred + S0 | +0.004572 | +0.260368 | -0.180796 | -0.060996 | +0.112537 | +0.013375 | 核，28 实测 |
| R8-8 | guard 拒绝→NoPred + S0 | -0.032101 | +0.137303 | -0.179583 | -0.040405 | -0.014635 | -0.029361 | 核，28 实测 |
| R8-9 | sum−mincost + S0 | -0.056558 | +0.078257 | -0.143129 | -0.040623 | -0.063733 | -0.050527 | 核，28 实测 |
| R8-10 | identity 参考删最大节省 + S0 | -0.086255 | +0.191991 | +0.049620 | -0.136150 | +0.101057 | -0.034490 | 核，28 实测 |
| R8-11 | guard 拒绝→NoPred + Smax | -0.066839 | +0.160536 | -0.060201 | -0.167623 | +0.135794 | -0.037587 | 核，28 实测 |
| R8-12 | identity 参考删最大节省 + Smax | -0.066697 | +0.146758 | -0.371057 | -0.227033 | +0.120570 | -0.078060 | 核，28 实测 |
| R8-13 | 1:1 混合评分 + Raw + Smax | -0.008027 | +0.252859 | +0.197929 | -0.034471 | +0.163394 | +0.050328 | 核，28 实测 |
| R8-14 | 1:1 混合评分 + Guard + Smax | -0.041268 | +0.346754 | +0.126521 | -0.034980 | +0.112459 | +0.028208 | 核，28 实测 |
| R8-15 | P1 + Raw + S0 | -0.082883 | +0.072154 | -0.006587 | -0.093011 | -0.001906 | -0.053966 | 核，28 实测 |
| R8-16 | P1 + Raw + Smax | -0.030861 | +0.073957 | -0.107584 | -0.109975 | +0.082818 | -0.027349 | 核，28 实测 |
| R8-17 | minimax regret + P0 + Smax | +0.000856 | +0.283343 | +0.162952 | -0.085563 | +0.245752 | +0.056429 | 核，28 实测 |
| R8-18 | minimax regret + P1 + Smax | -0.042933 | +0.239545 | -0.125667 | -0.151437 | +0.159997 | -0.017965 | 核，28 实测 |
| R8-19 | 三点平滑 + dense + Smax | +0.000329 | +0.435087 | +0.062760 | -0.053558 | +0.217191 | +0.062477 | 核，28 实测 |
| R8-20 | 三点平滑 + n≥1 统一 | -0.026224 | +0.527419 | -0.134955 | -0.090292 | +0.188966 | +0.029390 | 核，28 实测 |
| R8-21 | 双路径 1:1 + P1 + Smax | -0.045487 | +0.303807 | +0.121933 | -0.092305 | +0.167645 | +0.019102 | 核，28 实测 |
| R8-22 | 因果路径权重 + P1 + Smax | -0.076226 | +0.167986 | +0.429320 | -0.041896 | +0.096680 | +0.017494 | 核，28 实测 |
| R8-23* | R3 predictor + 扩展量化/TU 复核 | -0.048409 | -0.090000 | -0.033822 | -0.059863 | -0.041013 | -0.051784 | 核，27 实测 + 1 补点 |
| R8-24* | R8-1 predictor + 扩展量化/TU 复核 | -0.009666 | +0.163688 | +0.164455 | -0.032043 | +0.121517 | +0.033768 | 核，27 实测 + 1 补点 |

方法标识沿用原设计：S0 为原稀疏规则，Smax/Smean/Smin 为对应 L/U 稀疏规则，P0/P1 为原/扩展候选集。
定义见 [R8 全 24 组实现](TS_Predictor_R8_All24_Implementation.md)。

当前数值来源：[本次全 24 组逐点明细](results/r8.md)、[汇总 CSV](results/group_summary.csv)，源表位于 `experiments/ts_predictor_r8/`。
历史来源：[首七组报告](TS_Predictor_R8_First7_Results_20260926.md)、
[用户上传的全 24 组外部报告](../external_inputs/TS_Predictor_R8_All_Experiments_Analysis.md) 第 2 节。
外部原稿保留原文，不随本台账自动提交。本轮未记录 R8 B/RA 结果。

## 10. R9（仅汇总）

### LB CE

2026-09-28 登记。13 组各有 7 序列 × QP22/27/32/37，共 **364/364 实测点**；无补点、无缺失。
各工作簿 Test 数值与按编号配对的 CSV 一致，所用 Reference 数值/状态与 Current 一致；91 条序列曲线均可计算。
Y/U/V 为 CE 七序列分量 BD-rate 均值，C、E、CE 为分量 BD-rate 先计算后按 6:1:1 加权的结果，单位 %。
CE 按七序列等权，不是 `(C+E)/2`。仅记录结果，不作排序、优劣解释或后续实验建议。

| 实验 | 运行名 | Y | U | V | C | E | CE | 数据状态 |
|---|---|---:|---:|---:|---:|---:|---:|---|
| R9-1 | r9_p10 | -0.022155 | +0.200842 | -0.094674 | -0.044175 | +0.051095 | -0.003345 | 28 实测 |
| R9-2 | r9_p12 | -0.056611 | +0.209804 | -0.173184 | -0.138089 | +0.095730 | -0.037881 | 28 实测 |
| R9-3 | r9_axis_sparse | -0.117208 | +0.149646 | -0.042902 | -0.074883 | -0.074136 | -0.074563 | 28 实测 |
| R9-4 | r9_half_penalty | +0.011538 | +0.185582 | -0.123559 | -0.079582 | +0.144390 | +0.016406 | 28 实测 |
| R9-5 | r9_feature_penalty | -0.015378 | +0.327384 | +0.238193 | -0.059988 | +0.218032 | +0.059164 | 28 实测 |
| R9-6 | r9_unit_risk | -0.060531 | +0.691663 | -0.263210 | -0.116055 | +0.173777 | +0.008159 | 28 实测 |
| R9-7 | r9_protect_one | -0.070813 | +0.186791 | +0.047724 | -0.134564 | +0.123896 | -0.023795 | 28 实测 |
| R9-8 | r9_joint_mapping | -0.002539 | +0.157334 | -0.005759 | -0.078560 | +0.144513 | +0.017043 | 28 实测 |
| R9-9 | r9_expert_integer | -0.116591 | +0.189591 | -0.487719 | -0.123836 | -0.125874 | -0.124709 | 28 实测 |
| R9-10 | r9_expert_fractional | -0.044138 | +0.376303 | -0.624960 | -0.139613 | +0.036384 | -0.064186 | 28 实测 |
| R9-11 | r9_quant_down | -0.013776 | +0.041578 | +0.226006 | -0.075537 | +0.154652 | +0.023116 | 28 实测 |
| R9-12 | r9_quant_down_up | -0.055668 | +0.723320 | -0.173892 | -0.028062 | +0.100246 | +0.026927 | 28 实测 |
| R9-13 | r9_axis_feature | -0.074886 | +0.202289 | -0.182064 | -0.132319 | +0.051275 | -0.053636 | 28 实测 |

来源：`experiments/ts_predictor_r9/R9_<编号>_JVET-hhi.xlsm` 及同目录 `<编号>.csv`。
详见 [R9 逐序列 BD-rate 与逐 QP 码率/PSNR](results/r9.md)、[逐 QP CSV](results/rd_points.csv)、
[逐序列 CSV](results/sequence_bdrate.csv) 和 [来源核验记录](results/sources.json)。
与工作簿公式独立转写的最大分量 BD-rate 差为 5.15e-13 个百分点。
以上为原 LB CE 记录；2026-09-29 新增的 R9-9 B/BCE 见下节。
未记录 R9 RA 或 AI 结果；未通过表格数值认证远端宏、配置/帧范围或解码 hash。

### R9-9 LB B / BCE（2026-09-29 历史暂估，已由下节实测版替换）

Class B 收到 16/20 个实测点。按本次用户授权，MarketPlace、Cactus、BasketballDrive、BQTerrace 的 QP22
暂用各自 Current Reference 的完整 RD 元组（码率及 Y/U/V PSNR）补点；RitualDance 四点完整实测。
R9-9 原有 CE 的 28 个实测点及 BD-rate 不变。BCE 为十二序列等权，不是 `(B+C+E)/3`。

| 实验 | 范围 | 序列数 | Y | U | V | BD611 | 数据状态 |
|---|---|---:|---:|---:|---:|---:|---|
| R9-9* | B | 5 | +0.011421 | +0.242424 | +0.158173 | +0.058640 | 16 实测 + 4 QP22 补点，暂估 |
| R9-9* | BCE | 12 | -0.063253 | +0.211605 | -0.218597 | -0.048314 | 44 实测 + 4 QP22 补点，暂估 |

| B 类序列 | Y | U | V | BD611 | 数据状态 |
|---|---:|---:|---:|---:|---|
| MarketPlace* | +0.115250 | +0.087365 | +0.846816 | +0.203210 | 3 实测 + QP22 补点 |
| RitualDance | -0.074570 | +0.374810 | +0.303617 | +0.028876 | 4 实测 |
| Cactus* | -0.058725 | -0.266081 | -0.141561 | -0.094999 | 3 实测 + QP22 补点 |
| BasketballDrive* | +0.018242 | +0.527620 | -0.101704 | +0.066921 | 3 实测 + QP22 补点 |
| BQTerrace* | +0.056906 | +0.488405 | -0.116302 | +0.089192 | 3 实测 + QP22 补点 |

来源：`experiments/ts_predictor_r9/R9_9_JVET-hhi.xlsm`，新增 B 点状态均为 `pass`。
同目录 `9.csv` 仍仅包含原有 CE 的 28 个点，已与表格核对；新增 B 的 16 个点来源为工作簿，
不记作已与 CSV 交叉核对。逐 QP 码率、Y/U/V PSNR 及 Current 对照见 [R9-9 明细](results/r9.md#r9-9)。

### R9-9 LB B / BCE（2026-10-23 完整实测）

MarketPlace、Cactus、BasketballDrive、BQTerrace 的 QP22 已实测补齐，四个历史anchor补点不再用于当前曲线。
B 为20/20实测，BCE为48/48实测；原CE全部RD点及CE −0.124709%保持不变。

| 实验 | 范围 | 序列数 | Y | U | V | BD611 | 数据状态 |
|---|---|---:|---:|---:|---:|---:|---|
| R9-9 | B | 5 | +0.015183 | +0.243008 | +0.154592 | +0.061087 | 20实测，无补点 |
| R9-9 | BCE | 12 | -0.061685 | +0.211848 | -0.220089 | -0.047294 | 48实测，无补点 |

| B 类序列 | Y | U | V | BD611 | 数据状态 |
|---|---:|---:|---:|---:|---|
| MarketPlace | +0.121971 | +0.088330 | +0.883496 | +0.212956 | 4实测 |
| RitualDance | -0.074570 | +0.374810 | +0.303617 | +0.028876 | 4实测 |
| Cactus | -0.060608 | -0.226477 | -0.192799 | -0.097865 | 4实测 |
| BasketballDrive | +0.036724 | +0.532570 | -0.190178 | +0.070342 | 4实测 |
| BQTerrace | +0.052397 | +0.445805 | -0.031177 | +0.091126 | 4实测 |

历史B/BCE暂估 +0.058640% / −0.048314%保留于上节，不再作为当前结果。
来源仍为`R9_9_JVET-hhi.xlsm`；B的20点仅见于工作簿，未宣称与`9.csv`交叉核对。
逐QP实测数值、Current对照和来源位置见[R9-9明细](results/r9.md#r9-9)。

## 11. R10（仅记录）

### LB CE（2026-09-29）

登记 R10-1～6；六组共 166/168 个实测点。R10-1～5 各 28 点完整，R10-6 有 26 点实测。
R10-6 缺 PartyScene 和 RaceHorsesC 的 QP22，按用户授权仅在派生数据中用 Current 暂补，不改源表。
42 条序列曲线均可计算，其中两条含补点；表中 R10-6 的 C、CE 和 CE 分量均值为暂估，E 为完整实测。
Y/U/V 为 CE 七序列分量均值，C、E、CE 为 BD611，单位 %。

| 实验 | 运行名 | Y | U | V | C | E | CE | 数据状态 |
|---|---|---:|---:|---:|---:|---:|---:|---|
| R10-1 | r10_expert_axis_A | -0.107967 | +0.192004 | -0.073893 | -0.123700 | +0.010440 | -0.066211 | 28 实测 |
| R10-2 | r10_expert_p1_A | -0.124834 | +0.327753 | -0.272869 | -0.097561 | -0.072370 | -0.086765 | 28 实测 |
| R10-3 | r10_integer_then_fractional | -0.099903 | -0.025963 | -0.623053 | -0.182780 | -0.120421 | -0.156054 | 28 实测 |
| R10-4 | r10_matched_state_weights | -0.084273 | +0.315148 | -0.354544 | -0.042687 | -0.102052 | -0.068129 | 28 实测 |
| R10-5 | r10_delete_one_validation | -0.031022 | +0.323728 | -0.343365 | -0.129058 | +0.112062 | -0.025721 | 28 实测 |
| R10-6* | r10_protected_mapping_expert | -0.121413 | +0.379674 | -0.250920 | -0.073920 | -0.076359 | -0.074966 | 26 实测 + 2 QP22 补点，暂估 |

来源：`experiments/ts_predictor_r10/R10_<编号>_JVET-hhi.xlsm` 及准确按编号配对的 `<编号>.csv`。
166 个实测点在 Test 中均标记 `pass`，并与 CSV 一致；Reference 数值/状态与 Current 一致。
逐序列分量 BD-rate、逐 QP 码率/PSNR、补点标记见 [R10 明细](results/r10.md)。
未登记 R10-7 数值，不以此前“重跑正常”的反馈替代结果表；本次仍未扩展该组登记范围。
R10-3 当前完整 B/BCE 见下节；其它R10未登记B，未登记R10 RA或AI结果。

### R10-3 LB B / BCE 完整结果（2026-10-23 更新）

收到20/20个实测点，全部Test状态为`pass`。2026-10-02已补齐BasketballDrive QP22，
本次BQTerrace QP22亦已实测补齐，五条B序列各四点完整，无anchor补点。
原CE的28个实测点和CE −0.156054%不变。以下均相对Current，单位%。

| B 类序列 | Y | U | V | BD611 | 数据状态 |
|---|---:|---:|---:|---:|---|
| MarketPlace | +0.104709 | -0.278218 | +0.693490 | +0.130441 | 4 实测 |
| RitualDance | -0.049909 | -0.239100 | +0.255169 | -0.035423 | 4 实测 |
| Cactus | -0.141131 | -0.678634 | -0.126694 | -0.206515 | 4 实测 |
| BasketballDrive | -0.015731 | +0.528492 | -0.098556 | +0.041944 | 4 实测 |
| BQTerrace | -0.003823 | +0.557856 | -0.456847 | +0.009759 | 4 实测，本次补齐QP22 |

| 汇总范围 | 有效序列数 | Y | U | V | BD611 | 状态 |
|---|---:|---:|---:|---:|---:|---|
| B | 5/5 | -0.021177 | -0.021921 | +0.053312 | -0.011959 | 完整Class B，20实测 |
| BCE | 12/12 | -0.067101 | -0.024279 | -0.341234 | -0.096015 | 完整BCE，48实测 |

本次补齐点：BQTerrace QP22为28632.4480 kbps，Y/U/V PSNR为38.2233/42.9341/45.3815 dB。
2026-10-02补齐点BasketballDrive QP22为13113.5456 kbps，Y/U/V PSNR为39.5600/44.2593/45.5812 dB。
历史留痕：2026-10-01的B三序列子集为−0.037166%，BCE十序列子集为−0.120388%；
2026-10-02的B四序列子集为−0.017388%，BCE十一序列子集为−0.105630%。
本次加入BQTerrace完整曲线，原四条B及七条CE曲线没有改值；旧子集值不视作完整B/BCE。

来源：`experiments/ts_predictor_r10/R10_3_JVET-hhi.xlsm`。同目录`3.csv`核对原CE的28点，
更新后的`3_B.csv`核对B全部20点；此前仅见于工作簿的五点CSV核对标记已更新，新补齐点也与CSV一致。
完整逐QP码率、Y/U/V PSNR、Current对照及单元格定位见[R10-3明细](results/r10.md#r10-3)。
未用三点拟合代替缺失四点曲线，也未以零增量代替缺失值。

### 2026-09-29 六个 QP22 补点清单

以下为2026-09-29的历史Current引用，不是实验实测。2026-10-23起R9-9四点已由实测替换；
R10-6两点仍保留授权补点。本表仅用于追溯，当前逐点状态见统一CSV。

| 实验 | 序列 | QP | 码率 kbps | Y PSNR dB | U PSNR dB | V PSNR dB |
|---|---|---:|---:|---:|---:|---:|
| R9-9 | MarketPlace | 22 | 9258.3792 | 40.5867 | 44.4432 | 45.0589 |
| R9-9 | Cactus | 22 | 10163.0032 | 38.6754 | 40.1807 | 43.8575 |
| R9-9 | BasketballDrive | 22 | 13118.7216 | 39.5612 | 44.2584 | 45.5693 |
| R9-9 | BQTerrace | 22 | 28642.6160 | 38.2232 | 42.9341 | 45.3832 |
| R10-6 | PartyScene | 22 | 6341.8096 | 38.4838 | 41.0541 | 41.7555 |
| R10-6 | RaceHorsesC | 22 | 5398.0304 | 39.3018 | 40.3587 | 42.0068 |

## 12. R11（仅记录）

### LB CE（2026-10-01 登记，本次数值不变）

八组各7序列×QP22/27/32/37，共224/224实测点；无缺失、无补点，56条序列曲线均可计算。
工作簿Test状态均为`pass`，全部224个RD元组与同编号CSV一致；Reference数值/状态与Current一致。
Y/U/V是CE七序列分量BD-rate均值，C、E、CE为分量BD-rate计算后6:1:1加权的结果，单位%。
CE按七序列等权，即`(4*C+3*E)/7`，不是`(C+E)/2`。按实验编号登记，不作效果排序或分析。

| 实验 | 运行名 | Y | U | V | C | E | CE | 数据状态 |
|---|---|---:|---:|---:|---:|---:|---:|---|
| R11-1 | r11_no_evidence_r3 | -0.031882 | +0.048878 | -0.427108 | -0.046381 | -0.104269 | -0.071190 | 28 实测 |
| R11-2 | r11_query_context_tie | -0.124467 | +0.099807 | -0.585770 | -0.179351 | -0.120421 | -0.154095 | 28 实测 |
| R11-3 | r11_same_cg_local8 | -0.073185 | +0.452708 | -0.155952 | -0.094439 | +0.084398 | -0.017794 | 28 实测 |
| R11-4 | r11_same_tu_local8 | -0.055347 | +0.314395 | -0.416241 | -0.140796 | +0.061166 | -0.054241 | 28 实测 |
| R11-5 | r11_add_native_current | -0.058192 | +0.254059 | -0.487745 | -0.067740 | -0.079675 | -0.072855 | 28 实测 |
| R11-6 | r11_add_identity | -0.091903 | +0.361715 | -0.259554 | -0.066810 | -0.041954 | -0.056157 | 28 实测 |
| R11-7 | r11_no_evidence_query | -0.004020 | +0.197481 | -0.451784 | +0.016777 | -0.103577 | -0.034803 | 28 实测 |
| R11-8 | r11_no_evidence_tu8 | -0.009688 | +0.262802 | -0.079348 | -0.167867 | +0.260376 | +0.015666 | 28 实测 |

来源：`experiments/ts_predictor_r11/R11_<编号>_JVET-hhi.xlsm`及同目录`<编号>.csv`。
[R11逐序列BD-rate及逐QP码率/PSNR](results/r11.md)同时列出Current参考值；
[来源记录](results/sources.json)包含SHA256、CSV核对数量和公式复算误差。
R11-2新增部分B见下节，其它R11未登记B；本轮未登记RA/AI，不借用R10-3的B数据组成R11 BCE。
仅核验表内数值与来源，不认证服务器宏、二进制、帧范围或解码hash；未启动本地编解码。

### R11-2 LB B 部分结果（2026-10-23 更新）

19/20实测点，Test均为`pass`。MarketPlace、Cactus、BasketballDrive的QP22本次实测补齐，
连同RitualDance共四条完整曲线；BQTerrace仍缺QP22，保持缺失，不补anchor、不拟合三点曲线。
原CE 28实测点和−0.154095%不变。

| B 类序列 | Y | U | V | BD611 | 数据状态 |
|---|---:|---:|---:|---:|---|
| MarketPlace | +0.115174 | +0.054100 | +0.843560 | +0.198588 | 4实测，本次补齐QP22 |
| RitualDance | -0.058175 | +0.010550 | +0.291440 | -0.005882 | 4实测 |
| Cactus | -0.025046 | -0.261458 | -0.479224 | -0.111370 | 4实测，本次补齐QP22 |
| BasketballDrive | +0.030644 | +0.404411 | -0.138813 | +0.056182 | 4实测，本次补齐QP22 |
| BQTerrace | — | — | — | — | 3实测，缺QP22 |

| 汇总范围 | 有效序列数 | Y | U | V | BD611 | 状态 |
|---|---:|---:|---:|---:|---:|---|
| B可用子集 | 4/5 | +0.015649 | +0.051901 | +0.129241 | +0.034380 | 上述四条完整曲线，不含BQTerrace，不是完整B |
| BCE可用子集 | 11/12 | -0.073515 | +0.082387 | -0.325766 | -0.085559 | 上述B四条＋CE七条，不是完整BCE |

历史留痕：2026-10-02只有RitualDance一条完整B曲线，B 1/5子集为−0.005882%，
BCE 8/12子集为−0.135569%；该旧子集值不再作为当前可用集合的结果。

来源：`experiments/ts_predictor_r11/R11_2_JVET-hhi.xlsm`；同目录`2.csv`仍只核对CE的28点，
当前19个B点仅见于工作簿，逐点标记`csv_rd_checked=False`，不伪装成CSV交叉验证。
Reference与Current一致。[逐序列及逐QP明细](results/r11.md#r11-2)包含全部实测码率/PSNR及缺失占位。

## 13. R12：LB CE（2026-10-02，仅记录）

按R12-POS-01公开编号登记12组，各7序列×4QP=28点，共336/336实测点；无补点、无缺失，
84条曲线均可计算。工作簿Test均为`pass`，336个RD元组与同编号CSV一致；Reference与Current一致。
Y/U/V为CE七序列分量均值，C、E、CE为分量BD-rate先算后6:1:1加权，单位%。

| 实验 | 运行名 | Y | U | V | C | E | CE | 数据状态 |
|---|---|---:|---:|---:|---:|---:|---:|---|
| R12-1 | r12_ci_near1 | -0.112568 | +0.099889 | -0.609197 | -0.167267 | -0.122519 | -0.148089 | 28实测 |
| R12-2 | r12_r3_near1 | -0.101159 | +0.074763 | -0.631666 | -0.162704 | -0.122519 | -0.145482 | 28实测 |
| R12-3 | r12_current_near1 | -0.124421 | +0.107603 | -0.600160 | -0.179160 | -0.122519 | -0.154885 | 28实测 |
| R12-4 | r12_loo_unstable_cf | -0.109292 | +0.136878 | -0.693583 | -0.175245 | -0.119973 | -0.151557 | 28实测 |
| R12-5 | r12_direct_first | -0.106726 | +0.263990 | -0.538780 | -0.116162 | -0.112036 | -0.114393 | 28实测 |
| R12-6 | r12_r3_near1_loo | -0.105506 | +0.102676 | -0.684252 | -0.175713 | -0.119977 | -0.151826 | 28实测 |
| R12-7 | r12_c_distance_raw | -0.121262 | +0.389369 | -0.669182 | -0.126338 | -0.125370 | -0.125923 | 28实测 |
| R12-8 | r12_c_distance_fulltrim | -0.106957 | +0.202677 | -0.501515 | -0.133050 | -0.096936 | -0.117572 | 28实测 |
| R12-9 | r12_validation_distance | -0.116329 | +0.065508 | -0.464510 | -0.144863 | -0.126799 | -0.137122 | 28实测 |
| R12-10 | r12_validation_distance_tie | -0.094301 | +0.042948 | -0.635545 | -0.165350 | -0.117400 | -0.144800 | 28实测 |
| R12-11 | r12_c_distance_softtrim | -0.112422 | +0.029027 | -0.637814 | -0.190411 | -0.120421 | -0.160415 | 28实测 |
| R12-12 | r12_c_and_validation_distance | -0.150072 | +0.495806 | -0.577967 | -0.119034 | -0.127878 | -0.122824 | 28实测 |

来源：`experiments/ts_predictor_r12/R12_<编号>_JVET-hhi.xlsm`及同目录`<编号>.csv`。
完整[逐序列BD-rate、逐QP码率和Y/U/V PSNR](results/r12.md)及统一CSV已更新；
模式名按本地规格对应文件编号，不以文件名认证服务器实际宏或revision。部分B登记见下节，尚无R12 RA/AI登记。
本次只核验源表数值、参考和CSV；没有服务器日志/二进制的新核验，不新增本地编码或效果分析。

### R12 七组 LB B 部分结果（2026-10-23）

R12-1/2/3/4/6/10/11新增B共103个实测点、37个缺失占位。Test实测状态均为`pass`，Reference与Current一致；
未授权补点，所有缺点保持缺失，不计算三点曲线，不填零。十二组旧CE的336个实测点和各组CE结果全部不变。
下表的分量及BD611只取各组**四点完整的有效B子集**；五组仅RitualDance完整，两组没有完整B曲线。

| 实验 | B实测/缺失点 | 有效B序列 | Y | U | V | B子集BD611 | 有效集合 |
|---|---:|---:|---:|---:|---:|---:|---|
| R12-1 | 16/4 | 1/5 | -0.064565 | -0.264795 | +0.186779 | -0.058176 | 仅RitualDance |
| R12-2 | 12/8 | 0/5 | — | — | — | — | 无完整B曲线 |
| R12-3 | 15/5 | 1/5 | -0.044320 | -0.231998 | +0.182576 | -0.039418 | 仅RitualDance |
| R12-4 | 16/4 | 1/5 | -0.080623 | +0.306357 | +0.372770 | +0.024423 | 仅RitualDance |
| R12-6 | 16/4 | 1/5 | -0.058799 | +0.176920 | +0.239381 | +0.007938 | 仅RitualDance |
| R12-10 | 16/4 | 1/5 | -0.032252 | -0.120543 | +0.326260 | +0.001526 | 仅RitualDance |
| R12-11 | 12/8 | 0/5 | — | — | — | — | 无完整B曲线 |

对应BCE**可用子集**（并非完整BCE）：

| 实验 | 有效序列 | Y | U | V | 子集BD611 | 有效集合 |
|---|---:|---:|---:|---:|---:|---|
| R12-1 | 8/12 | -0.106567 | +0.054304 | -0.509700 | -0.136850 | RitualDance＋CE七条 |
| R12-2 | 7/12 | -0.101159 | +0.074763 | -0.631666 | -0.145482 | 仅CE七条；没有B曲线加入 |
| R12-3 | 8/12 | -0.114408 | +0.065153 | -0.502318 | -0.140452 | RitualDance＋CE七条 |
| R12-4 | 8/12 | -0.105708 | +0.158063 | -0.560289 | -0.129560 | RitualDance＋CE七条 |
| R12-6 | 8/12 | -0.099667 | +0.111957 | -0.568798 | -0.131856 | RitualDance＋CE七条 |
| R12-10 | 8/12 | -0.086545 | +0.022512 | -0.515319 | -0.126509 | RitualDance＋CE七条 |
| R12-11 | 7/12 | -0.112422 | +0.029027 | -0.637814 | -0.160415 | 仅CE七条；没有B曲线加入 |

缺点：R12-1/4/6/10均缺MarketPlace、Cactus、BasketballDrive、BQTerrace的QP22；R12-3另缺BQTerrace QP27。
R12-2/11均缺上述四条QP22及RitualDance QP22，并缺MarketPlace、BasketballDrive、BQTerrace的QP27。
来源为对应`R12_<编号>_JVET-hhi.xlsm`；同编号CSV仍只包含CE，新增B未宣称经过CSV交叉核对。
[R12明细](results/r12.md)及[逐QP CSV](results/rd_points.csv)逐点保存实际码率、Y/U/V PSNR和缺失状态。
其它R12组未登记B；本次不补任何R12点。

## 14. R13：LB CE（2026-10-23）

R13-1为`r13_keep_hit_uniform`，R13-2为`r13_keep_hit_spatial`，编号对应本地R13-KH-168-v1规格。
两组各7序列×QP22/27/32/37，共56/56实测点，无补点或缺失；14条序列曲线均可计算。
Test均标记`pass`，56个RD元组与严格配对的`R13_1.csv`/`R13_2.csv`一致；Reference数值/状态与Current一致。
Y/U/V为CE七序列分量BD-rate均值，C、E、CE为BD611，单位%；CE按七序列等权，不是类别各半。

2026-10-24 补充来源核验：Johnny QP27/32、KristenAndSara QP32 的 Current/R13-2 六份服务器日志
各含 300 编码帧和 10 遍解码，合计 18,000 次解码 MD5 检查通过；打印 RD 与本节对应点一致。
Johnny QP37 的逐 QP BD611 独立工作簿复算为 +0.074675%，与既有登记一致。
原始 RD、整体及逐 QP BD-rate 均未变更；[独立派生数据](results/r13_diagnosis_20261024/README.md)
另存本地短帧码率/PSNR、hash 与诊断统计，短测不计算 BD-rate、不补入正式曲线。

同日解码续查：复用10条既有码流/目标POC，90解码帧的观察开关对照共180次MD5核验通过；
300条分量stage记录中，210条共有stage与既有encoder的SSE及hash完全对应。
另有两条首帧CCP定点观察；[续查派生表](results/r13_followup_20261024/README.md)单独保存，未新增正式RD点或修改BD-rate。

| 实验 | 运行名 | Y | U | V | C | E | CE | 数据状态 |
|---|---|---:|---:|---:|---:|---:|---:|---|
| R13-1 | r13_keep_hit_uniform | -0.061662 | +0.155589 | -0.369960 | -0.081347 | -0.061971 | -0.073043 | 28实测 |
| R13-2 | r13_keep_hit_spatial | -0.053307 | +0.200810 | -0.229907 | -0.138532 | +0.082936 | -0.043617 | 28实测 |

### 逐序列分量 BD-rate（%）

| 实验 | 序列 | Class | Y | U | V | BD611 | 状态 |
|---|---|---|---:|---:|---:|---:|---|
| R13-1 | BQMall | C | +0.033700 | +0.254704 | +0.475639 | +0.116568 | 4实测 |
| R13-1 | BasketballDrill | C | -0.233412 | +0.710990 | -0.053701 | -0.092898 | 4实测 |
| R13-1 | PartyScene | C | -0.107427 | -1.054689 | -0.637802 | -0.292131 | 4实测 |
| R13-1 | RaceHorsesC | C | +0.017063 | +0.046788 | -0.604576 | -0.056926 | 4实测 |
| R13-1 | FourPeople | E | +0.182174 | +0.302562 | -0.912824 | +0.060347 | 4实测 |
| R13-1 | Johnny | E | +0.055485 | -1.026322 | +0.778548 | +0.010642 | 4实测 |
| R13-1 | KristenAndSara | E | -0.379216 | +1.855090 | -1.635006 | -0.256902 | 4实测 |
| R13-2 | BQMall | C | +0.210997 | -0.129548 | +0.361577 | +0.187251 | 4实测 |
| R13-2 | BasketballDrill | C | -0.300113 | +0.098290 | -0.617409 | -0.289975 | 4实测 |
| R13-2 | PartyScene | C | -0.092455 | -1.098629 | -0.454755 | -0.263514 | 4实测 |
| R13-2 | RaceHorsesC | C | -0.110271 | +0.187996 | -1.029496 | -0.187891 | 4实测 |
| R13-2 | FourPeople | E | -0.034076 | -1.171520 | -1.165349 | -0.317666 | 4实测 |
| R13-2 | Johnny | E | -0.054015 | +1.428338 | +2.539893 | +0.455518 | 4实测 |
| R13-2 | KristenAndSara | E | +0.006786 | +2.090743 | -1.243813 | +0.110955 | 4实测 |

来源：`experiments/ts_predictor_r13/R13_1_JVET-hhi.xlsm`和`R13_2_JVET-hhi.xlsm`及同目录准确配对CSV。
[R13逐序列/逐QP明细](results/r13.md)保存56点码率、Y/U/V PSNR、Current参考和来源单元格；
[源表核验](results/sources.json)保存SHA256及CSV配对记录。
本轮只认证所收表格的数值一致性，不认证服务器实际宏、源码/二进制身份、帧范围或解码hash。
两组的历史 CE 数值沿用至今。下节保留 2026-10-24 当时仅收到 R13-1 部分 B 的记录，并列出此次核对后的两组 B。

### R13-1：LB B 部分结果（2026-10-24，仅记录）

新增16实测点、4缺失点；缺MarketPlace、Cactus、BasketballDrive、BQTerrace的QP22，未补点。
仅RitualDance为完整四点曲线，其余四条不计算BD-rate。Test已报状态均为`pass`，Reference与Current一致。
本次B仅来自`R13_1_JVET-hhi.xlsm`，配套`R13_1.csv`仍只核对CE，不声称新增B经过CSV交叉核对。

| 实验 | 范围 | 有效序列 | Y | U | V | BD611 | 数据状态 |
|---|---|---:|---:|---:|---:|---:|---|
| R13-1 | RitualDance / B子集 | 1/5 | -0.028428 | +0.273074 | +0.351595 | +0.056763 | 仅一条完整B曲线 |
| R13-1 | BCE可用子集 | 8/12 | -0.057508 | +0.170275 | -0.279766 | -0.056817 | RitualDance＋CE七条，不是完整BCE |

上述为 10 月 24 日的快照。四个原缺点已由下表的工作簿实测值补齐。

### R13 两组的 LB B 与 BCE（2026-12-01 核对）

| 实验 | 范围 | 可计算序列 | Y (%) | U (%) | V (%) | 6:1:1 (%) | 实测点 |
|---|---|---:|---:|---:|---:|---:|---:|
| R13-1 | B | 5/5 | −0.013596 | −0.139983 | +0.055284 | −0.020785 | 20/20 |
| R13-1 | BCE | 12/12 | −0.041635 | +0.032434 | −0.192775 | −0.051269 | 48/48 |
| R13-2 | B 可用子集 | 1/5 | −0.032029 | −0.457062 | +0.054014 | −0.074402 | 16/20 |
| R13-2 | BCE 可用子集 | 8/12 | −0.050647 | +0.118576 | −0.194417 | −0.047465 | 44/48 |

R13-1 的工作簿与 CE、B 两份同号 CSV 共 48 点逐项一致。R13-2 的 B 来源为 `R13_2_B.csv`，只有 RitualDance 有完整四点曲线。MarketPlace、Cactus、BasketballDrive、BQTerrace 各缺 QP22，保留空值。来源与单元格见[逐点明细](results/r13.md)。

## 15. R14：LB CE 更新结果（2026-10-24，仅记录）

编号`compact-15-v1`，按`experiments/ts_predictor_r14/1.csv`～`15.csv`逐文件对应模式登记。
当前 **412/420个实测点、8个缺点**，无补点；除R14-2外，14组均为28/28完整，合计98条完整四点序列曲线。
**实验2当前20点按用户“现在是正确的”的确认全部纳入**。仍缺七条序列的QP22及PartyScene QP27，暂无完整序列，整体BD-rate留空；各可用QP正常计算。
Current仍为`scripts/JVET-hhi.xlsm` Reference。所有当前原始数值的CSV状态均为`pass`；未独立认证服务器源码、模式、帧范围或解码hash。
下表Y/U/V为CE七序列分量均值，C/E/CE为分量先算后6:1:1加权的BD-rate，单位%。CE按七序列等权。

| 实验 | 运行名 | 实测/缺失点 | Y | U | V | C | E | CE |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| R14-1 | r14_g2_none_equal | 28/0 | -0.008823 | +0.249915 | -0.059575 | -0.087511 | +0.156756 | +0.017175 |
| R14-2 | r14_g4_none_equal | 20/8 |  |  |  |  |  |  |
| R14-3 | r14_g2_none_half | 28/0 | -0.118587 | +0.293547 | +0.063508 | -0.107243 | +0.039605 | -0.044308 |
| R14-4 | r14_g4_none_half | 28/0 | -0.083396 | +0.448239 | -0.113905 | -0.113569 | +0.102996 | -0.020755 |
| R14-5 | r14_g2_none_zero | 28/0 | +0.005699 | -0.029758 | -0.436675 | -0.132338 | +0.050380 | -0.054030 |
| R14-6 | r14_g4_none_zero | 28/0 | +0.025741 | +0.166579 | -0.377614 | -0.056283 | +0.058539 | -0.007074 |
| R14-7 | r14_fixed_near_only | 28/0 | +0.000000 | +0.000000 | +0.000000 | +0.000000 | +0.000000 | +0.000000 |
| R14-8 | r14_fixed_quarter | 28/0 | -0.078321 | +0.211066 | -0.030693 | -0.115295 | +0.069274 | -0.036194 |
| R14-9 | r14_fixed_threequarter | 28/0 | -0.077306 | +0.273355 | -0.332677 | -0.031233 | -0.110944 | -0.065395 |
| R14-10 | r14_g2_pair2_equal | 28/0 | -0.074808 | +0.094428 | -0.396329 | -0.115464 | -0.065015 | -0.093843 |
| R14-11 | r14_g4_pair2_equal | 28/0 | -0.051654 | +0.101379 | -0.321062 | -0.067090 | -0.065015 | -0.066201 |
| R14-12 | r14_g2_pair2_half | 28/0 | -0.064217 | +0.375285 | +0.078937 | -0.100186 | +0.153683 | +0.008615 |
| R14-13 | r14_g4_pair2_half | 28/0 | -0.066833 | +0.324668 | -0.302023 | -0.147978 | +0.086951 | -0.047294 |
| R14-14 | r14_g2_pair2_zero | 28/0 | -0.017181 | +0.031650 | -0.137594 | -0.029158 | -0.022089 | -0.026128 |
| R14-15 | r14_g4_pair2_zero | 28/0 | +0.012413 | +0.040764 | -0.130446 | -0.002544 | -0.001042 | -0.001900 |

[R14逐序列/逐QP明细](results/r14.md)保存全部实际码率、Y/U/V PSNR、Current参考、逐序列整体及四个QP的分量与加权BD-rate；[QP汇总](#qp-analysis)同步更新。
本轮未收到R14的B、RA、AI新数据；上述CE数值不能标为BCE。仍没有服务器内部状态转移计数，表格不新增机制结论。

### 来源修订与旧记录

- 213个登记源文件中仅15份R14 CSV变化，其余198份指纹均不变。原始源文件只读。
- 原280个数值点中268个元组不变、12个改值（均属实验2）；新增132点，没有旧键消失。非2原262点均不变，仅新增130点。
- 实验2原18点有12点改值、6点数值相同，新增加FourPeople/KristenAndSara QP27。新文件整份经用户确认，不能因部分元组相同继续排除。
- 旧版实验2 SHA256：`5437fb0e450889be13d638c3e4ec0d1abcb3779f01438058371295ad2019a5b4`。该历史文件仍被脚本明确拒绝；不再按模式编号永久排除实验2。
- 当前实验2 SHA256：`8f33be181110a1b1065cf7ac7d4dbeb5339fd9aeea2f41ff67f3ae0995e5d18c`。未从旧文件回填任何缺点。
- 首次登记为280原始点、262可用、18排除、140缺失，当时无完整四点曲线；这些旧状态和原值可由`395f32f`版明细追溯。旧QP子集汇总保留于[实验记录](TS_Predictor_Experiment_Log.md#r14-qp-before-refresh)。
- [早期部分结果报告](TS_Predictor_R14_Partial_Analysis_20261024.md)保留原数据快照结论，当前查询以本节为准；不把旧三点诊断更新为新整体曲线。

## 16. 尚无正式 BD-rate 的项目

| 实验 | 正式 BD-rate | 记录状态 |
|---|---|---|
| TS-001 固定 q 反事实统计 | 不适用 | 条件 TSRC rate 统计，不是闭环 BD-rate |
| R7 shadow scoring | 不适用 | 保持原 R3 编码决策的评分观察，不是独立新方法 BD-rate |
| 工程 smoke / bit-exact / 活动验证 | 不适用 | 不计为正式 CTC 结果 |

对应记录：[初始统计结果](TS_Adaptive_Predictor_CE_Results.md)、[R7 shadow](TS_Predictor_Rate_Shadow_Results_20260924.md)。

## 17. 历史曲线复用记录（非独立编码实验）

| 标识 | RD 点组成 | LB B | LB C | LB E | LB CE | LB BCE |
|---|---|---:|---:|---:|---:|---:|
| directional_lowQP_policy | nominal QP22/27 取固定 directional，QP32/37 取 Current | -0.029567 | -0.118389 | -0.073903 | -0.099323 | -0.070258 |

此项复用已编码 RD 点，独立方法计数不含该项。
来源：[固定 predictor LB BCE / RA CD 报告](TS_Fixed_Predictor_LB_BCE_RA_CD_Results.md)。

<a id="qp-analysis"></a>

## 18. R3、R6、R13、R14、R15 的 QP 分析（更新于 2026-12-01）

按当前 skill 将 QP 分析纳入正式实验结果记录。每列仅将该 QP 的完整实测 RD 元组替换入四点 Current 曲线，其余三个点始终使用 Current；
例如 QP27 使用 `[Anchor22, Test27, Anchor32, Anchor37]` 对比完整 Current。每序列先计算 Y/U/V PCHIP，再按6:1:1加权；各序列等权。
四个 QP 分别计算，不相加还原整体 BD-rate。缺失、不可靠或仅有历史 anchor 补点的目标点留空；anchor 曲线无效则该序列四栏均不可计算。
QP计算不改变整体曲线的定义或原始实测状态；整体结果按本轮新增实测点单独更新，本次未新增任何补点。

当前 32 种方法、34 个方法/配置组合，共 270 条序列曲线、1,080 个 QP 位置。1,060 项可计算，4 项参考无效，13 项缺目标实测，3 项只有历史补点。10 月 24 日版含 928 个可计算位置。

下表为 **6:1:1 BD-rate（%）**。括号标明不足完整范围的有效序列数；空格不等于0。
完整CE每栏7序列；不同栏/不同实验的子集若不同，不能当作同覆盖的完整CE直接比较。

### LB CE

| 实验 | QP22 | QP27 | QP32 | QP37 |
|---|---:|---:|---:|---:|
| R13-1 | -0.018756 | -0.065907 | +0.010393 | +0.001294 |
| R13-2 | -0.002796 | -0.047234 | +0.004579 | +0.001050 |
| R14-1 | -0.006929 | -0.035280 | +0.054528 | +0.004929 |
| R14-2 |  | -0.035773（6/7） | -0.004768 | -0.000792 |
| R14-3 | +0.014112 | -0.064728 | +0.010707 | -0.005217 |
| R14-4 | +0.011302 | -0.092957 | +0.050255 | +0.009835 |
| R14-5 | +0.001367 | -0.073860 | +0.014059 | +0.004642 |
| R14-6 | +0.003511 | -0.053083 | +0.043363 | -0.000639 |
| R14-7 | +0.000000 | +0.000000 | +0.000000 | +0.000000 |
| R14-8 | -0.003630 | -0.037517 | -0.004888 | +0.009549 |
| R14-9 | -0.006746 | -0.044058 | -0.009531 | -0.004953 |
| R14-10 | -0.022789 | -0.059549 | -0.010541 | -0.000622 |
| R14-11 | -0.017802 | -0.051828 | +0.004302 | -0.000622 |
| R14-12 | -0.005431 | -0.054014 | +0.056688 | +0.010225 |
| R14-13 | +0.001493 | -0.047406 | -0.008349 | +0.006241 |
| R14-14 | -0.009942 | -0.022879 | +0.004647 | +0.002105 |
| R14-15 | +0.005180 | -0.017662 | +0.006293 | +0.004384 |
| R3-1 | -0.015305 | -0.076396 | +0.013187 | -0.014440 |
| R3-2 | -0.016587 | -0.060394 | +0.013187 | -0.014440 |
| R3-3 | -0.006562 | -0.024015 | +0.024689 | -0.005468 |
| R3-4 | -0.007902 | -0.025791 | +0.024689 | -0.005468 |
| R6-1 | -0.001337 | -0.046741 | +0.038835 | -0.003956 |
| R6-2 | -0.011328 | -0.070192 | -0.008779 | -0.001707 |
| R6-3 | -0.009838 | -0.028339 | +0.008591 | +0.003732 |
| R6-4 | +0.007035 | -0.024106 | +0.040563 | -0.030965 |
| R6-5 | -0.007652 | -0.050894 | +0.014237 | -0.004231 |
| R6-6 | -0.018576 | -0.036417 | +0.025312 | +0.000295 |
| R6-7 | -0.024787 | -0.014047 | +0.042039 | -0.020352 |

| 实验 | QP22 | QP27 | QP32 | QP37 |
|---|---:|---:|---:|---:|
| R15-2 | -0.011697 | -0.109540 | +0.027824 | -0.002750 |
| R15-3 | -0.013135 | -0.075936 | +0.012900 | -0.002750 |
| R15-14 | -0.014215 | -0.122283 | +0.012386 | -0.002750 |
| R15-17 | -0.012670 | -0.068493 | +0.014596 | +0.008570 |

### 其它已登记范围

| 实验 | 配置 / 范围 | QP22 | QP27 | QP32 | QP37 |
|---|---|---:|---:|---:|---:|
| R3-1 | LB / B | -0.001977 | -0.024560 | -0.012513 | -0.011698 |
| R3-1 | LB / BCE | -0.009752 | -0.054798 | +0.002479 | -0.013298 |
| R3-2 | LB / B | -0.003229（2/5） | -0.016006 | -0.013555 | -0.011698 |
| R3-2 | LB / BCE | -0.013619（9/12） | -0.041899 | +0.002044 | -0.013298 |
| R6-2 | LB / B | -0.011874 | -0.061063 | +0.017518 | +0.002164 |
| R6-2 | LB / BCE | -0.011556 | -0.066388 | +0.002178 | -0.000094 |
| R13-1 | LB / B | +0.006043 | -0.031750 | +0.011813 | -0.006287 |
| R13-1 | LB / BCE | -0.008423 | -0.051675 | +0.010985 | -0.001865 |
| R13-2 | LB / B | +0.003068（1/5） | +0.018332 | +0.020577 | -0.000815 |
| R13-2 | LB / BCE | -0.002063（8/12） | -0.019915 | +0.011245 | +0.000273 |
| R3-1 | AI / BCE | -0.000625 | -0.002338 | +0.001933 | -0.001295 |
| R3-1 | RA / BC | +0.004123（7/9） | -0.006768（8/9） | -0.000433（8/9） | -0.002845（8/9） |

非空且无括号的B/BCE栏分别覆盖5/12序列。R3-1 RA仅登记BC，没有E或D；不能标为BCE/CD。
R3-2 LB 的 MarketPlace、BasketballDrive、BQTerrace QP22 仅有历史 anchor 补点，逐 QP 分析留空。R13-2 B 的 QP22 仅 RitualDance 可用。
R3-1 RA BasketballDrive的QP37参考点状态为`fail(md5 mismatch)`，整条参考曲线无效，四栏全部留空；另缺MarketPlace QP22。
R14除实验2外全部QP列均为完整7序列。实验2的QP22全缺，QP27为除PartyScene以外的6序列子集，QP32/37为完整7序列。

每个序列的Y/U/V及6:1:1结果、缺失状态和所有已登记类别汇总见 [R13](results/r13.md)、[R14](results/r14.md)、[R3](results/r3.md)、[R6](results/r6.md)。
[逐序列QP分析CSV](results/qp_bdrate.csv)保存每项积分区间、目标源位置、四个参考点定位及状态；
[类别QP汇总CSV](results/qp_group_summary.csv)保存分量均值、加权均值和各QP实际序列集合。原始工作簿/CSV只读，服务器运行身份不由这些计算重新认证。

<a id="r15-lb-ce"></a>

## 19. R15 入选复测的四个方法的历史 LB CE

| 实验 | Y (%) | U (%) | V (%) | CE 6:1:1 (%) | 实测点 |
|---|---:|---:|---:|---:|---:|
| R15-2 | −0.080886 | −0.148427 | −0.134018 | −0.095970 | 28/28 |
| R15-3 | −0.097320 | +0.183129 | −0.227282 | −0.078509 | 28/28 |
| R15-14 | −0.090472 | −0.086083 | −0.386421 | −0.126917 | 28/28 |
| R15-17 | −0.080859 | +0.135242 | −0.108880 | −0.057349 | 28/28 |

四份同号 CSV 的 LB 行均为 pass。参考点取修复前 Current 工作簿。四个方法均缺 LB B，服务器二进制身份尚待独立核验。[逐序列、逐 QP 和来源](results/r15.md)

## 更新记录

2026-10-25定点诊断：Johnny LB QP32 POC16的Y(856,384)8×32 TS trial，固定q/同入口状态的
Current/EQ/SP TSRC估计rate分别为1788834/1652118/1742639 fractional units；SP−EQ=90521/32768=2.762481689453 bit。
14个非零、absSum15；本地EQ 17帧观察byte-exact、解码17帧MD5通过。
这不是新增正式编码曲线，不计算BD-rate、不改变既有逐序列/逐QP值。
来源：[定点派生记录](results/r13_pred_detail_20261025/README.md)。

| 日期 | 结果登记 |
|---|---|
| 2026-12-01 | R13-1 的四个缺失 QP22 由实测填入，BCE 由 −0.056817%（8/12 子集）更新为 −0.051269%（12/12）。R13-2 首次登记 B 的 16/20 点。新增四个 R15 的 LB CE 共 112 点。均使用修复前 Current。 |
| 2026-10-24（R14补齐及2修正） | R14现412实测/8缺失，14组完整CE；2的新20点按用户确认纳入，整体因缺点留空。相比旧版新增132原始点，2旧18点有12改值/6数值相同。整体新增98条完整曲线；四轮QP可算项由778增至928。仅R14记录变化：逐点150行、整体序列105行、整体汇总45行、QP分析158行、QP汇总95行；无键增删、无非R14行变化、无补点。旧2排除指纹及旧QP子集数值保留。 |
| 2026-10-24（QP分析） | 为R13/R14/R3/R6的28种方法补充948项QP分析，其中778可算；各QP仅替换其可靠实测点，其余用Current。4项参考无效、135项目标缺失、3项历史补点目标留空、R14-2全组28栏排除。没有新增或改动原始RD点、整体BD或历史补点；登记各分量、6:1:1与有效序列范围。 |
| 2026-10-24 | 新增R14十五组LB CE部分原始点280个，其中262可用、18个R14-2原值排除，声明范围另140点缺失；全部QP22缺失，不补点、不登记四点BD。按用户授权附带登记R13-1 B的16实测/4缺失，唯一完整RitualDance BD611为+0.056763%，BCE仅8/12子集−0.056817%。合计新增440条QP、110条序列、48条组级行；旧3224/806/357行逐字段不变，无删除。 |
| 2026-10-23 | 新增R13两组CE共56实测点及R12-1/2/3/4/6/10/11部分B共103实测＋37缺失占位；合计新增196条QP、49条序列、27条汇总。既有13条QP更新：R9-9四个QP22补点改实测，R10-3 BQTerrace QP22和R11-2三条QP22缺点改实测，另R10-3五条只更新CSV核对标记；对应8条旧曲线和9条旧汇总更新。所有旧CE和所有旧实测RD元组不变，无记录删除，无新增anchor补点。R9-9 B/BCE改为完整+0.061087%/−0.047294%；R10-3改为完整−0.011959%/−0.096015%；R11-2仍是4/5、11/12子集。旧暂估/子集数值保留于对应章节。R12新增B均非完整类别，R13未登记B。 |
| 2026-10-02 | 新增R12十二组CE共336实测点、R11-2 B的16实测点及4缺失占位；R10-3 BasketballDrive QP22由缺失改实测。新增356条QP、89条序列、39条汇总记录；旧记录仅变更R10-3的该点、该曲线及B/BC/BCE三个相关子集。R11-2 B/BCE仅1/5、8/12可用子集；R10-3 B/BCE更新为4/5、11/12子集，旧3/5、10/12数值保留。未新增补点，只汇总不分析。 |
| 2026-10-01 | 新增R11-1～8 LB CE共224实测点，以及R10-3 LB B的18实测点和2缺失占位；不新增补点。新增244条QP记录、61条序列记录、27条汇总记录；此前2,428条QP、607条序列、264条汇总记录逐字段不变。R10-3 B/BCE仅登记3/5、10/12可用子集，未登记完整平均值。本次仅汇总，不分析。 |
| 2026-09-29 | 新增R10-1～6 LB CE（166实测+2个QP22补点）和R9-9 LB B（16实测+4个QP22补点）。共新增188条QP记录、47条序列曲线；此前2,240条QP记录、560条序列记录及243条汇总记录均未改动。R10-6 CE暂估-0.074966%；R9-9 B/BCE暂估+0.058640%/-0.048314%。仅登记，不分析。 |
| 2026-09-28 | 登记R9-1～13的364个LB CE实测点、91条序列曲线及13组汇总，无补点。新增R9明细并更新统一CSV、源指纹与计数；旧57组数据不变。本轮仅汇总，不分析。 |
| 2026-09-27（明细扩展） | 从全部57组源表生成逐QP/逐序列明细及CSV；R2-4补齐后CE由暂估-0.004392%更新为实测-0.005667%；补登记R6-2 LB B/BCE及R3-1 AI/RA；R8全24组改为本地数值核对。RA失败参考与缺点不计算对应序列BD-rate。 |
| 2026-09-27 | 建立本文件；补录 57 组方法的 LB CE 结果、已有 LB B/BCE 与 RA CD 结果；单列 R8 外部转录、补点、六序列子集及待结果状态。R3-1 B/BCE 使用 2026-09-24 完整实测版。 |

后续仍更新本文件：新结果按实验编号和配置追加，补齐数据时更新对应状态并保留旧暂估值的变更记录。
缺失值不写 0；外部转录不写成本地复核；不把相同 CE 结果的另一方法的 B/RA 数据借用到本方法。
