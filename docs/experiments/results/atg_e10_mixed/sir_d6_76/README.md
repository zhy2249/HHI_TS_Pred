# SIR-D6-76　分歧分解及单次映射的独立状态反馈

[方法与结论](../../../atg_e10_mixed/sir_d6_76.md)

BVI-DVC 开发流，LB 16 帧、RA 33 帧。按同点 Current 文件位数归一化，片内各点等权，再按四片源等权。正号表示额外节省的百分点。
- [观察器身份和重建](inputs.csv) · [固定前缀价格](blend.csv) · [位移](arms.csv) · [语法](head.csv) · [价格汇总](prices.csv) · [逐项分解](decomp.csv) · [二阶交互](cross.csv) · [名义分项](terms.csv)。k=0～63 为按六位掩码选取相应阶段位移的 3/4 融合，64～69 为各阶段直接输出。
- [动态分支](plans.csv) · [原始载荷](joint.csv) · [增量](result.csv) · [直接比较](difference.csv) · [按片源](clips.csv)。第一轮按原来两套前缀读出。第二轮每条支路使用其独立的状态。各 _points 表存逐点对照。
