# TQ2-D1　变换量化结果记录

2026-12-19。与重训练 Current 直接对照，LB_HIGH、DepQuant 1、NumSignPred 4、10 位内部精度、采样步长 1。[证明与应用](../../atg_tq2_dq/README.md)。

| 材料 | 覆盖范围与分母 |
|---|---|
| [初态规则](all_rules.csv) · [距离计算](distance.csv) | 归一化索引平方距离，不能视为码量 |
| [固定支撑](fixed.csv) · [开放支撑](freed.csv) · [开放支撑汇总](freed_summary.csv) | mode 1 活动时钟，2 全时钟扭转，3 活动时钟扭转，4 和 5 分别为全时钟与活动时钟免费任选初态。激活和延续费用是归一化诊断价格 |
| [四相位代价](opportunities.csv) · [所有选择器](policies.csv) | 6,405 个历史块的局部估价，正数表示节省。按各自原段码量归一化 |
| [局部原始总数](sse_points.csv) · [分帧汇总](sse_detail.csv) · [平均值](sse_summary.csv) | 拟合 4 个工作点，留出 8 个工作点。亮度预滤波局部 SSE，负数为改善 |
| [原生两点](native.csv) · [逐帧](frames.csv) · [解码核对](dec_check.csv) | RaceHorsesC 起点 160 和 FourPeople 起点 448，各 3 帧 QP37，量化和重建允许改变。每点有 Current、D1 码量和 Y/U/V PSNR，未测 BD-rate |
| [源码身份](source.csv) | 相对重训练 Current 的七个变动文件，含一个新头文件。未包含 H8 |

实际工程包 SHA-256 为 e111ce5bf65c3a069365947b8c5ff136be53fd151967c92ed527da409f4f2639，source 包为 e484a7257d0fc14d5a4bb4d2ee47644fa001318a082732cc4c4182c7594a3042。原生点均参与过历史研究。没有将局部验证点补为正式 BD-rate。
