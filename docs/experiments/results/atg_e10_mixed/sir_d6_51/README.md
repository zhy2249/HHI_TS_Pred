# SIR-D6-51　宽模型联合读出和系数路径条件替换

**分组列名更正**　real51 的整数重放中，旧列 intra 记录质量标记高位为 1 的代价或其差值。按[第 55 轮逐图核验](../sir_d6_55/mark.csv)，该组系数事件属于 B 图像。其它语法有少量未标记事件，逐图归因须对照日志。原始列与复算结果保留，合计载荷和总名义费用不变。

[方法与结论](../../../atg_e10_mixed/sir_d6_51.md)

沿用[第 37 轮 BVI 配对](../sir_d6_37/panel.csv)。每个旧输入先以 Current 整文件位数归一，再在片源内和片源间等权。正号表示相对相应控制的节省或移除损失，单位为百分点。诊断读出包含额外的高容量模型计算，不能并入低成本模型的收益。

- [父模型与教师核对](checks.csv) · [1,024 个组合](subset.csv) · [单项、移除和平均边际](attribution.csv)。按位从低到高为基础、输入、历史、舍入、幅值、路径、边界、均值、在线和节点。
- [读出](plans.csv) · [任务分解](roles.csv) · [全流载荷](price.csv) · [逐流](points.csv) · [汇总](scores.csv) · [移除损失](omission.csv)。载荷差相对 Link42，最新主版本未改动。
- [路径方向核对](paths.csv) · [写回来源](writes.csv) · [条件组合](subsets.csv) · [二阶逐点](previews.csv) · [二阶汇总](contrast.csv) · [整数载荷](replaced.csv) · [直接干预](interventions.csv) · [汇总](changes.csv)。net 和 fee 均相对各自 off，分别为整数与名义费用。payload 对 Link42。
