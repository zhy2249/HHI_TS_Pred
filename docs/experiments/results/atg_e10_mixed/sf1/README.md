# SF1 · N1 SplitFlag 表级交叉

[算法报告](../../../atg_e10_mixed/sf1_results.md) · [214 模式清单](catalog.csv) · [完整开关](all_modes.csv) · [N 系列累计编号](register.csv) · [FD2 参考](../fd2/README.md)

## 范围与单位

- [点位与来源](cases.csv) 包含三个窗口各 16 个重训练 Current 参考点。LB_HIGH 32 帧、RA_HIGH 33 帧。主窗 BQMall、Johnny。补窗 LB 为 BasketballDrill、FourPeople，RA 为 RaceHorsesC、BlowingBubbles。追加窗 LB 为 BasketballDrill、Johnny 的其他位置，RA 为 BasketballDrill、PartyScene。各为四个 QP 22、27、32、37。主、补各 214 模式，追加 47 模式。没有补点。各窗分开，不作正式全帧结论。
- [全部逐点](rd.csv) 7,600 条固定决策整数重放，给出码流哈希、比特、kbit/s、同重建 Y/U/V PSNR 与 Current 参考。按 case、short 和窗口关联。计算取项目 ts_results_ledger.sequence_result 逐分量 PCHIP、逐片 6∶1∶1、配置内两片等权。百分数字段 1 表示 1%。[逐片对照](rd_curves.csv) · [3,742 个直接对比](rd_direct.csv) · [对 Current 和同范围基准的汇总](rd_summary.csv)。
- [三组原表](model_identity.csv) · [82 张表地址](inventory.csv) · [既有 BVI 地址](bvi.csv) · [45 条补齐核对](bvi_alignment.csv) · [1,560 组单表替换](swaps.csv) · [多表选型](bvi_screen.csv)。bvi 的 abc 标记最初能否直接对齐，值为 0 的已通过 bvi_alignment 补齐。swaps 的 sqrt 列是按样本数平方根加权的每百万个 SplitFlag 名义费用变化，非码流节省。bvi_screen 内的编号是内部选表序号，与编码模式不同。R1 过去在这批源上做过权值拟合，本次未重新训练。
- [来源子集映射](families_ablation.csv) · [联合与末加](rd_increments.csv)。同一组表若已经测试，复用原有模式。末加比较使用 after 对 before 的直接曲线，实际列名为 trial 与 ref。每个常规 bin 单次投影。A、B、C 为纯时域、非时域、联合来源。
- [T9 子集](diag_sets.csv) · [逐背景比较](diag_margins.csv) · [顺序平均归因](diag_attribution.csv)。shapley_pp 单位为百分点。[分块规则](factor_plan.csv) · [288 条分块点](factor_points.csv) · [分块分片曲线](factor_curves.csv) · [直接比较](factor_direct.csv)。301～306 只用于重放归因。K 为保留部分，O 为原移除部分，A 为换入部分。
- [解码 CPU 比](timing.csv) · [逐点](elapsed.csv) · [逐轮](rounds.csv) · [参考波动](variation.csv) · [计时核验](cpu.csv)。head、more、scope 为首版 149 模式构建，ext 为扩展 214 模式构建。round 0 是预热。[独立六轮顺序平衡](balance.csv) · [合并十轮](precision.csv) · [合并逐点](precision_points.csv)。FD2 为前轮解码器运行原联合 SplitFlag 码流，C 为本轮解码器运行同一条流，Current 为原始参考。计时按点取中位数后再求和计算比例。空白不代表时间为零。
- [首版原生短测](native.csv) · [扩展版互验](ext_native.csv) · [U6 原生短测](native_u6.csv) · [首版解码](decode.csv) · [扩展解码](ext_decode.csv) · [首次发现并修复的依赖遗漏](correction.csv)。编译宏 JVET_BJUT_SF1_MODE。参见 [构建文件摘要](builds.csv)、[改动文件](changes.csv)、[宏 0 语法检查](off.csv)、[交付包校验值](packages.csv)。本仓库只登记文档及派生表，源码、验证程序另行交付。
