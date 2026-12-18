# E10.4　拟合样本、重放与消融

[样本清单](cases.csv) · [基准及配置指纹](identity.json) · [来源摘要](catalog.json)

各目录保留 CE32、开发窗 CE3 和旧窗 alt3、alt32 四类结果。主组不含 B。表中别名对应离线技术条目，只有在 Core 登记并逐流验证的候选可以称为原生解码核验。`qp.csv` 用单个测试 QP 替换参考点检查曲线敏感性，不是单点 BD-rate。

| 资料 | 逐点 | 分量和加权 | 平均 | 单点替换 |
|---|---|---|---|---|
| Contract | [码率及 PSNR](Contract/points.csv) | [逐片](Contract/curves.csv) | [分组](Contract/means.csv) | [QP](Contract/qp.csv) |
| Taps | [码率及 PSNR](Taps/points.csv) | [逐片](Taps/curves.csv) | [分组](Taps/means.csv) | [QP](Taps/qp.csv) |
| Poles | [码率及 PSNR](Poles/points.csv) | [逐片](Poles/curves.csv) | [分组](Poles/means.csv) | [QP](Poles/qp.csv) |
| Axis | [码率及 PSNR](Axis/points.csv) | [逐片](Axis/curves.csv) | [分组](Axis/means.csv) | [QP](Axis/qp.csv) |
| Price | [码率及 PSNR](Price/points.csv) | [逐片](Price/curves.csv) | [分组](Price/means.csv) | [QP](Price/qp.csv) |
| Deleted | [码率及 PSNR](Deleted/points.csv) | [逐片](Deleted/curves.csv) | [分组](Deleted/means.csv) | [QP](Deleted/qp.csv) |
| Whole | [码率及 PSNR](Whole/points.csv) | [逐片](Whole/curves.csv) | [分组](Whole/means.csv) | [QP](Whole/qp.csv) |


[有限预算的收益及上界](Price/bounds.csv)。每组目录还包含 `segments.csv`，记录首帧、后续帧及头部开销。
