# N1 与 N4 近五轮消融查询

[编号对照表](numbers.csv) · [N 系列标注及后续编号规则](../../../atg_e10_mixed/n_experiment_numbers.md)

编号按“任务－用途＋序号”登记。14 条完全实验，239 条子实验，74 条对照。versions 的 number 为清单号，id 为原版本键，full_number 为对应完全版，reference_number 为选定的直接比较对象。原有 parent 字段保留研究阶段的关联项。各表新增的 *_number 与同名原字段配对。未加入早期版本的独立编号。

本目录仅索引已登记的 N4-V2 与 N1-V3、V4、V5、V6 主窗记录。文件名中的原始模式号需要与轮次联合使用。[清单与解释](../../../atg_e10_mixed/recent_ablations.md) · [上级索引](../README.md)

| 数据 | 条目 | 单位和参考 |
|---|---:|---|
| [版本](versions.csv) | 327 | 每轮每个模式一行。LB、RA 各两片对 Current。解码时间为 Current 百分比 |
| [直接比较](key_pairs.csv) | 51 | id 对 ref。LB 和 RA 分列，附原记录路径和行号 |
| [独立与去一](branches.csv) | 30 | 单开对 Current，删除后对全开，均为直接比较 |
| [是否划分](splitflag.csv) | 24 | 单加对同背景基点，删除后对该背景的 FHA 全开 |
| [版本沿用](aliases.csv) | 8 | 复用关系及两配置逐点计费位数对照，不能据此混用解码器 |
| [构建](builds.csv) | 20 | 按轮次、发布方式和配置分列，时间口径见各轮原表 |
| [补充窗](supplement.csv) | 54 | 按版本、片段和配置去重，不混入主窗 |

源表定位均相对本目录的上级目录。bd、LB、RA 和分量值以百分数登记，负值表示节码。wins 为 8 个主窗 QP 点中计费位数严格降低的点数。bytes 为原表模型口径，标签图、对象和可执行代码另计。原始逐点依据分别见 [N1-V6](../n1v6/points.csv)、[N4-V2](../n4v2/points.csv)、[N1-V5](../n1v5/points.csv)、[N1-V4](../n1v4/points.csv)、[N1-V3](../n1v3/points.csv)。

原始研究版程序、单模型部署程序的计时分开保存。2026-12-27 核对，主窗 654 个配置均有两条完整四点曲线。未新增试验或补点。
