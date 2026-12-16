# E8.4 F2 计时与一致性记录

[研究报告](../../atg_e84/README.md) · [返回结果目录](../README.md) · [程序及输入摘要](catalog.json) · [输入范围](inputs.csv)

## 纯算法计时

|组别|范围|轮次|逐次|逐点|汇总|
|---|---|---:|---|---|---|
|原主测|三帧八点|6|[time](main/time.csv)|[points](main/points.csv)|[summary](main/summary.csv)|
|原长窗|32 帧四点|4|[time](history/time.csv)|[points](history/points.csv)|[summary](history/summary.csv)|
|补充长窗|32 帧另四点|4|[time](extra/time.csv)|[points](extra/points.csv)|[summary](extra/summary.csv)|
|统一长窗复测|32 帧八点混排|4|[time](confirmation/all32/time.csv)|[points](confirmation/all32/points.csv)|[summary](confirmation/all32/summary.csv)|
|单路径对照|三帧八点另跑|5|[time](confirmation/main/time.csv)|[points](confirmation/main/points.csv)|[summary](confirmation/main/summary.csv)|

各组均关闭公共优化。每个目录另有 `cycles.csv` 和 `meta.json`。各数值均按本轮程序和原始输入登记。八个长窗与两组四点是相同的八份输入，不能把复测计成额外样本。先前一次统一复测被信号中断，残缺记录不在表内。

- Current 为 E8.2 原程序解码无标记流，J1 为原 E8.3-F 程序，F2 为本轮交付程序。两种 F 使用每点同一份 0xe831 文件。
- SelfCurrent 为 F2 程序解码无标记流。OffF 为同一 F2 程序关闭新求值器读取原 F。OldCurrent 为原 J1 程序解码无标记流。Solo 是只保留候选求值代码的诊断程序，沿用原 J1 日志，按独立摘要区分。
- `cpu_s` 是解码器报告的 CPU 秒。`external_s` 是对子进程用户与系统时间的额外检查。`peak_KiB` 为峰值居民内存。`md5` 为通过的图像数。`position` 从 0 起算。
- `pct_current`、`pct_J1` 和 `pct_self_current` 分别是相对原 Current、原 F 和本程序读 Current 的百分比。`pct_same_mode` 为相对 OffF 的比值。汇总先取各点中位数，再以绝对时间之和相除。`p05`、`p95` 为整轮配对重采样的经验分位。`ms_above105` 和 `ms_above103` 单位为毫秒，负值表示所需时间低于门槛。

## 正确性及其它记录

- [事件级等价](equivalence.csv) 覆盖 39 个窗口。`row_hash` 为按事件与行号生成的累计摘要。
- [原流重建](reconstruction.csv) 覆盖 18 组输入和五种版本。`j1_rec` 为原 J1 解码原 F 的输出 SHA256，`f2_rec` 为候选读取相应版本码流的输出 SHA256。
- [编码文件对照](encoder.csv) 只对 RaceHorsesC 224、QP37、三帧核验完整字节。[控制检查](gates.csv) 记录默认、回退、关闭、诊断和不合法请求。
- [独立采样](profile.csv) 为原 Current、J1 的 CPU 程序计数器采样，`outside` 为无法归属的采样点。[逐事件删层](probe.csv) 和 [等价重写筛查](tree_micro.csv) 使用开发事件，不计为真实解码耗时。`match=0` 是已排除的早期失配。
- [纯算法开发轮次](screening.csv) 单独登记。`pilot` 为三帧主测中两个片名各 QP22、32。`history` 为原四个长窗。`F` 在早期批次中指 J1。各原型的具体说明见[研究过程](../../atg_e84/03_research.md)。
- [公共优化开发批次](engineering/screening.csv)、[D1 独立一致性](engineering/reconstruction.csv) 与 [D1 开关](engineering/controls.csv) 单列，未进入纯算法计时。
- 未增加四点编码曲线。冻结码流的逐序列、逐 QP 码率、PSNR 与分量 BD-rate 见 [E8.3 原始登记](../atg_e83_20261216/README.md)。
