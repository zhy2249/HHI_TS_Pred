# TQ2　H8 独立阶段档案

2026-12-19。保留用户确认的 [TQ2 全文](../../external_inputs/TQ2.md) 和 [后续研究调整](../../external_inputs/TQ2_focus.md)。按最新要求，H8 归档。后续聚焦变换、量化和变换系数表示。0.50% 为长期目标，当前阶段不设数值门槛，H8 效果不计入新技术。

1. [选择依据与研究边界](01_selection.md)
2. [TQ1 五位置量化的局部复核](02_dq.md)
3. [从候选替代价到概率的推导](03_theory.md)
4. [共享整数引擎、执行过程及算例](04_integer.md)
5. [有限精度表示、证明与反例](05_grid.md)
6. [码流实验、复杂度及适用边界](06_delivery.md)

[计时、直接曲线、逐点与 QP 明细](../results/atg_tq2/README.md)。只在独立工作树开发，原有源码和交付物未变更。

## 可复算工程说明

工程包在 HHI 目录执行 `make -j`，采用此前验证的 E11 构建入口，Linux 缺少 Ninja 时自动切换 GNU Make，默认 LTO 关闭。使用源码包时对照重训练 Current 原工程替换 source 目录。控制宏 `source/Lib/CommonLib/TypeDef.h` 中 `JVET_BJUT_ATG_TQ2` 默认 1，对应 H8，实验 SPS 扩展标识 `0xD398`。设为 0 后在干净副本重新构建，恢复重训练 Current。表和整数映射已内置。H8 仅覆盖已核验的 LB_HIGH、单切片、单 Tile、WPP 关闭条件。尚未覆盖 RA、并行子流、混合流、其他版本及正式全帧。每个活跃算术子流应有独立状态，不可跨线程共享可变预测状态。

代码入口为 `CommonLib/TQ2/H8.h`，特征定义在 `schema.h` 和 `observer.h`，整数常数在 `H8Data.h` 和 `maps.h`。读写端的 BinDecoder、BinEncoder 只改实际区间，搜索侧估计器保留。CABACReader、CABACWriter 收集相同查询，VLCReader、VLCWriter 和 SequenceParameterSet 处理版本。程序原有 TS_FIXED_PREDICTOR=current 只能表明 TS 选项，H8 是否激活须看 TQ2-H8 和 D398。

## 交接

1. 轮次与源码　TQ2-H8，分支 codex/atg-tq2 存文档，源码见独立工程附件。
2. 方法与顺序　原始 Current 和 H8，控制宏分别取 0、1。
3. 对照与通道　重训练 Current，LB_HIGH，NumSignPred 4。
4. 测试矩阵　七片 32 帧 QP22、27、32、37 的存档重放及本地核验，范围见第六节。
5. 程序与产物　EncoderApp、DecoderApp、DecoderAnalyserApp。逐帧重建、码流摘要和标识。
6. 写表与回传　文档分支已有汇总，无服务器回传任务。
7. 本轮验收　独立归档，不新增服务器脚本或队列。
