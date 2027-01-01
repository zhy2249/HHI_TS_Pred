# SIR-D6-77　校准历史的共同更新和通道选择

[方法与结论](../../../atg_e10_mixed/sir_d6_77.md)

BVI-DVC 52 条拟合流，20 条另源开发短流。固定语义执行新概率反馈。以同点重训练 Current 完整文件为分母，片内再按四个片源等权。正号表示新增节省的百分点。

- [参考资料](sources.csv) · [公式算例](proof.csv) · [模型](design.csv) · [逐角色设计](groups.csv) · [资源及控制](spec.csv)。存储只含校准部分，now16 用零间隔训练矩。
- [原始价格](joint.csv) · [派生值](perf_points.csv) · [平均](perf.csv) · [分片](clips.csv) · [同点差](impact_points.csv) · [直接比较](impact.csv)。paid 相对 Core57，hot 与 aux 分别直接相对第 76 轮 F_hot 和 F_K。
