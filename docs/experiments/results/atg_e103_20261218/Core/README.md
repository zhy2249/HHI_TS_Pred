# E10.3 逐点实验记录

[身份与模型](registry.csv) · [文件指纹](catalog.json) · [WPP 与 Tile](WPP_Tile.csv)

| 用途 | 逐点 | 曲线 | 平均 | QP 替换 |
|---|---|---|---|---|
| C/E 主窗及旧位置 | [码率及 PSNR](primary_points.csv) | [分量](primary_curves.csv) | [汇总](primary_means.csv) | [单点](primary_qp.csv) |
| 旧版直接比较 | [码率及 PSNR](compare_points.csv) | [分量](compare_curves.csv) | [汇总](compare_means.csv) | [单点](compare_qp.csv) |
| B 类单列 | [码率及 PSNR](ClassB_points.csv) | [分量](ClassB_curves.csv) | [汇总](ClassB_means.csv) | [单点](ClassB_qp.csv) |

- [语法分摊](families.csv)、[调用次数](traffic.csv)、[首帧及后续帧](segments.csv)、[实际模型和访问](rom/summary.csv)、[软件对象](rom/measure.csv)。
- [B 类原生解码](ClassB_decoded.csv)以及各版以编号命名的解码表用于核对 MD5 和重建 SHA-256。表中并发解码耗时只用于核验任务记录，性能使用 [Final](../Final/README.md) 中的同核交替实验。
- 运行宏开启时默认 profile=1，解码端通过 SPS 识别，关闭时为原始语法。候选计费包含信令，文件总比特列保留 SEI。每个主组方法七片四点，未测正式全帧。
- [W1 依赖表](maps/W1/comparisons.csv)、[仿射秩及信息量](maps/W1/rank.csv)、[影子价格](shadow.csv)、[打包容量](rom/summary.csv)。
