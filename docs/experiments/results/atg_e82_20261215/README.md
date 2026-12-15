# ATG-E8.2　同核解码计时记录

2026-12-15 · LB_HIGH · 上轮固定码流 · 无新 BD-rate 曲线。[研究说明](../../atg_e82/README.md) · [程序与源码身份](identity.json) · [12 组输入清单](inputs.json)

|范围|次数|汇总|逐点|逐轮|逐次|
|---|---:|---|---|---|---|
|S2 主测，三帧|400|[汇总](S2-short/summary.csv)|[点](S2-short/points.csv)|[轮](S2-short/cycles.csv)|[时间](S2-short/time.csv)|
|S2 补充，32 帧|100|[汇总](S2-long/summary.csv)|[点](S2-long/points.csv)|[轮](S2-long/cycles.csv)|[时间](S2-long/time.csv)|
|独立构建，三帧|200|[汇总](dist-short/summary.csv)|[点](dist-short/points.csv)|[轮](dist-short/cycles.csv)|[时间](dist-short/time.csv)|
|独立构建，32 帧|60|[汇总](dist-long/summary.csv)|[点](dist-long/points.csv)|[轮](dist-long/cycles.csv)|[时间](dist-long/time.csv)|
|首个集成版 S1，三帧|400|[汇总](round1/summary.csv)|[点](round1/points.csv)|[轮](round1/cycles.csv)|[时间](round1/time.csv)|
|首个集成版 S1，32 帧|100|[汇总](roundL/summary.csv)|[点](roundL/points.csv)|[轮](roundL/cycles.csv)|[时间](roundL/time.csv)|
|公共初始化，三帧|288|[汇总](init-short/summary.csv)|[点](init-short/points.csv)|[轮](init-short/cycles.csv)|[时间](init-short/time.csv)|
|公共初始化，32 帧|72|[汇总](init-long/summary.csv)|[点](init-long/points.csv)|[轮](init-long/cycles.csv)|[时间](init-long/time.csv)|

三帧为 RaceHorsesC 起点 160 和 FourPeople 起点 448，均取 QP22、27、32、37。32 帧为 RaceHorsesC 起点 32 的 QP22、27 及 FourPeople 起点 96 的 QP27、37。输入来自上轮原生主测和 32 帧固定路径归档。各方法读取相同位置和质量的对应流。MD5、帧数或 SPS 不符时不接收该次测量。没有补点。

**字段。** 每个目录的 `meta.json` 存核号、轮次、程序和输入摘要。`time.csv` 每次一行，`cpu_s` 为 HHI 内部 CPU 秒数，`process_s` 为包含进程启动及退出的 CPU 秒数。点表另列最小/中位/最大与绝对中位差 MAD。汇总先算每个点的中位数再求和。`pct_current`、`pct_same_current` 的分母均设为 100，`vs_original_pct`、`vs_same_original_pct` 用百分比变化，负数表示用时减少。原始测量未去除慢轮。

**主程序映射。** current 和 original 为原程序分别解码 v0、v3。sameCurrent 和 sameOriginal 为新程序读 v0 或显式关闭优化读 v3。candidate 为新程序开启优化读 v3。独立构建组外部参考采用上轮原程序二进制。

**公共初始化映射。** 该实验只有一份支持公共矩阵开关的程序。current、original、s2 分别为公共优化关闭时的 Current、原分支和 S2。sameCurrent、sameOriginal、candidate 分别是三者同时启用公共优化后的值。以 `pct_same_current` 进行两路均开启的同条件比较。

**筛查和正确性。** [采样](profile.csv) · [筛查汇总](ablation.csv) · [筛查逐次](screen_times.csv) · [重建文件](recon.csv) · [旧轨迹逐位对照](pathcheck.csv) · [D 类模式控制](controls.csv)。诊断试跑及中断的不完整任务不纳入汇总，主计时和补充计时分别按预定次数完整重跑。

筛选代号按各轮局部对照解释。pre 为原程序复测，first 为谓词和前缀整理，second 的 X、B、S 分别为专用概率更新、区间选择、分组求值。third 的 G、F、D 分别为高频组静态分派、扩大分派范围和几何谓词改写。fourth 的 W、A、Y、I 分别为地址打包、组切换条件选择、缓存几何和反向整数阈值。fifth 的 N、T、V 分别为归一化权重、系数专用调用和删除未读标记。layout 的 Z、K、Q 分别为拟合频率提示、极偏分支提示和末端算术选择。lt 与 common 的 T、P、B、H 为作用域时间戳、提前推进、归一化掩码和诊断冷分支；lt 的 F 额外使用无条件状态选择。不同筛选轮次基线单独实测，第三至第五轮及 layout 仅取 RaceHorsesC QP22 和 FourPeople QP32，不能与八点均值合并。
