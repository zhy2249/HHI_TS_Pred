# SIR-D6-45　基础上下文的状态位移和有限秩读出

[方法与结论](../../../atg_e10_mixed/sir_d6_45.md)

仅使用[第 37 轮的历史配对](../sir_d6_37/panel.csv)。72 条 BVI-DVC 旧 Current，52 训练、20 开发，分片源。gain 为相对 Link42 的整数载荷节省，用各点 Current 文件总位数归一再片内和片间等权，正号表示节省，单位为百分点。extra 是相对同一目标截距或四个基础量的节省。无新 BD-rate。

- [旧流和观察程序](streams.csv) · [常规更新假设](transitions.csv) · [补齐行边界](rebuild.csv)。initial 为每帧每上下文首次访问。
- [单列选择](selections.csv) · [原始载荷](trials.csv) · [逐点](points.csv) · [汇总](results.csv)。neutral 为父版直通。
- [归一化谱](basis.csv) · [拟合分区核验](proof_train.csv) · [开发分区核验](proof_select.csv) · [联合读出载荷](projection.csv) · [逐点](probe_points.csv) · [汇总](aggregate.csv)。未进行实际候选解码计时。
