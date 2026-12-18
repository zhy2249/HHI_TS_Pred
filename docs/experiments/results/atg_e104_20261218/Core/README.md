# E10.4　相同输入条件下的直接比较

[十二个原生版本](registry.csv) · [来源](catalog.json) · [WPP 与 Tile](WPP_Tile.csv)

| 资料 | 逐点 | 分量和加权 | 平均 | 单点替换 |
|---|---|---|---|---|
| 候选与 Current | [码率及 PSNR](primary_points.csv) | [逐片](primary_curves.csv) | [分组](primary_means.csv) | [QP](primary_qp.csv) |
| 含 W1、E2 等直接对照 | [码率及 PSNR](compare_points.csv) | [逐片](compare_curves.csv) | [分组](compare_means.csv) | [QP](compare_qp.csv) |
| E85-H 仅两片 | [码率及 PSNR](partial_points.csv) | [逐片](partial_curves.csv) | [分组](partial_means.csv) | [QP](partial_qp.csv) |
| B 类历史窗 | [码率及 PSNR](ClassB_points.csv) | [逐片](ClassB_curves.csv) | [分组](ClassB_means.csv) | [QP](ClassB_qp.csv) |
| 预留时间位置 | [码率及 PSNR](cross_points.csv) | [逐片](cross_curves.csv) | [分组](cross_means.csv) | [QP](cross_qp.csv) |


- [语法族区间费用](families.csv)、[原有方法](prior_families.csv)、[访问流量](traffic.csv)、[实际首帧与后续位数](segments.csv)。
- [两段观测](contacts.csv)、[实际查询](rom/queries.csv)、[菜单选项](menu_options.csv)。`choices` 中保存各预算下每族的最终选项。
- [逻辑布局](rom/summary.csv)、[软件数据](rom/measure.csv)、[访问字节](rom/loads.csv)、[动态状态](rom/abi.csv)、[实际活动分布](rom/bit_counts.csv)。
- `maps` 按版本保存谓词、字段、公式和原始输入的对应关系。`rom` 同时给出 E10.2、E10.3 资料，便于交叉核对。
- 每个主程序的 `版本_decoded.csv` 包含每流输入、程序、样本和逐帧验证计数。[B 类](ClassB_decoded.csv)和[新位置](cross_decoded.csv)单列。并发解码日志的 CPU 列仅供诊断。解码速度用 Final 目录的同核计时。
