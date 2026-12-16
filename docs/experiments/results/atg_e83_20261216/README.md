# ATG E8.3 逐点结果与来源

[研究报告](../../atg_e83/README.md) · [返回数据索引](../README.md) · [身份目录](catalog.json)

## 码率与质量

|范围|逐 QP 记录|四点分序列|两序列等权|实际来源|
|---|---|---|---|---|
|主测|[40 点](native_points.csv)|[曲线](native_curves.csv)|[均值](native_means.csv)|原生编码与解码，C 224、E 512，各三帧|
|同点重放|[40 点](replay_points.csv)|[曲线](replay_curves.csv)|[均值](replay_means.csv)|同一输入的独立写出校验，和主测重复|
|历史|[40 点](history_points.csv)|[曲线](history_curves.csv)|[均值](history_means.csv)|既有 32 帧 Current 路径，C 32、E 96，重写并原生解码|

C 指 RaceHorsesC，E 指 FourPeople，均为 LB_HIGH 的 QP 22、27、32、37。`profile` 列为 SPS 模式号，0、1、3、5、6 分别代表 Current、E4.1、E8.2、E8.3-F、E8.3-L。`source` 和 `log` 定位本轮本地输出目录内的输入与日志。`sha256` 标识完整码流，`bits` 按 HHI 计价，`file_bits` 为文件总位数，`rate_kbps` 为千比特每秒，PSNR 为 dB。`delta82` 正值为相对 E8.2 节省的位数，`vs82_pct` 负值为相对 E8.2 的码率下降。重放沿用同一重建质量，缺失的原生时间与编码端摘要留空。

[单点替换](native_qp.csv) 逐次只替换指定参考曲线上的一个 QP，各列不能相加。`vba_gap` 记录两种实现的积分差。完整曲线各分量先独立积分，再计算 6:1:1。全部记录由 `rd.py` 复用项目的 `ts_results_ledger.py` 生成和交叉核验。无补点、无失败参考曲线。主测与历史分列，未登记正式全帧数据。

[RA_HIGH](ra.csv) 为 BQMall 起点 400、QP37、三帧。[D 类开关检查](smoke.csv) 为 BasketballPass 起点 96、QP37、两帧。两者均无四点结果。[同轮编码时间检查](matched.csv) 为主测 RaceHorsesC QP37 的五种模式。`seconds` 是程序报告的 CPU 秒。

## 代价、消融与正确性

- [总费用](costs.csv) 和 [逐图像 VCL](pictures.csv) 对照名义价格、整数分区、载荷、转义和输出。相对 E8.2 的节省量以位表示，`pct` 为码率变化百分比。
- [语法组](families.csv) 的 `base` 是 E8.2 整数费用，后续方法列给节省位数。[消融](ablation.csv) 与 [逐窗载荷](ablation_cases.csv) 中 `selected` 是 E8.2，`2_cutrefit` 为重拟合的 F，`2_sparse83` 为 L。[开发路径](development.csv) 仅含筛选证据。
- [逐事件等价](parity.csv) 包括拟合、开发和验证窗口。[统计解码器检查](analyser.csv) 包括 60 个码流的输出与程序摘要。同一画面的重复解码不作为新增片名或样本。

## 计时

[主测](time_main/summary.csv) 为八点八轮，[长片段](time_history/summary.csv) 为四点四轮，[边界特化](time_edge/summary.csv) 为八点五轮。各目录的 `meta.json` 给出核号与程序摘要，`time.csv` 为原始 CPU 秒和峰值 KiB，`points.csv` 给逐点中位数、范围和绝对中位差，`cycles.csv` 给逐轮总量，`summary.csv` 按逐点中位数之和计算比值。`resampling05/95` 为整轮配对重采样分位。每组使用本轮 Current。F、L 表示分离实现，JF、JL 和 j1-F、j1-L 表示合并实现。JCurrent 为同一新程序读取 Current。早期[并发诊断](diagnostic_only.csv) 独立保留，未并入主测。
