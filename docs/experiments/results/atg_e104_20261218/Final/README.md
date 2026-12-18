# E10.4　原生编码与同核计时

[输入及冻结位置](native_scope.json) · [冻结版本](native_freeze_L1.json) · [资料摘要](catalog.json)

| 资料 | 逐点 | 分量和加权 | 平均 | 单点替换 |
|---|---|---|---|---|
| Current 与 L1 新位置原生编码 | [码率及 PSNR](native_points.csv) | [逐片](native_curves.csv) | [分组](native_means.csv) | [QP](native_qp.csv) |


- [各次 CPU 秒数](clock.csv) · [逐片逐 QP](per_point.csv) · [各类别与波动](time.csv)。主计时是 main，pilot、pressure 为不同阶段的四个压力点。
- [K2 复验登记](replica_design.json) · [两轮明细](replica_clock.csv) · [逐点与合并项](replica_points.csv) · [复验](replica_totals.csv) · [四轮综合](replica.json)。
- [两帧编码微测](serial.csv) · [微测汇总](enc.csv) · [相同构建选项](compilation.json) · [结构大小](resource_abi.csv)。
- [关闭宏](off_proof.json) · [解包重建](fromzip_ready.json) · [解包复编码](reencode.json) · [包摘要](releases.csv)。
