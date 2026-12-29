# SIR-D6-03　条件写入与延迟校准

[技术报告与公式](../../../atg_e10_mixed/sir_d6_03.md) · [上一阶段](../sir_d6_02/README.md)

## CTC 冻结验证

- [目录](catalog.csv) · [输入点](panel.csv) · [实际码量和分量](ctc.csv) · [重建摘要](match.csv) · [单点码率](raw_rate.csv)。四组历史点沿用上轮冻结记录和哈希。Current、567、Flux8 原文件再次逐字节复现。R38 与 R10 各新增 44 个整数重放和独立解码结果。计入额外信令，去除 SEI。PSNR 来自哈希比对一致的参考重建，未重新编码视频。
- [逐序列](bd.csv) · [组别均值](bd_summary.csv) · [逐序列逐 QP](qp.csv) · [分 QP 汇总](qp_summary.csv)。分别积分 Y、U、V 并按 6∶1∶1 合成。负数有利。单 QP 表只替换该点，其余三点保留参考，不直接相加。配置内按片等权，LB7 含 LBC 和 LBE，RAC 仅为四片 C。
- [时间汇总](time_summary.csv) · [逐点](time_points.csv) · [逐轮 CPU 和墙钟](times.csv) · [模型开销](memory.csv) · [旁路位转入次数](ep.csv) · [错误标识验证](negative.csv)。识别旧流的负向测试使用新专用程序，不影响原 Current 的独立回退。时间包含启动、模型装载和重建哈希，预热后取五轮中位数，每点固定逻辑核，时间比再等权。未复测 A4。模型存储相对 567，宿主不在增量内。

## BVI-DVC

- [四源写入方案](J16_select_summary.csv) · [四源校准对照](block_select_summary.csv) · [六源冻结消融](holdout.csv) · [冻结版本逐流](bvi_fixed.csv) · [接收位置归因](bvi_roles.csv)。名义节省以正数表示。四源写入表的 extra 相对 567，校准及六源的 gain 相对 Flux8，均以 BVI 原文件比特为分母。写入方案改变历史状态对当前条件的保留比例。38 组与 10 组分别使用任务级与 N01～N09 加旁路的在线校准。归因由接收位置计价，不等同于独立消融。
- [六源整数重放](bvi_charges.csv) · [逐流明细](bvi_bits.csv) · [标量和 AVX2](scalar.csv) · [重训量化差别](quant0.csv)。本实验的重放计费包括终止、标识、转义。以原文件含 SEI 的总比特归一，按源等权，正数有利。Write8、Cal38 仅为离线计量。不能将正数直接解释为 CTC 或实际闭环 BD-rate。六个源有历史暴露。
