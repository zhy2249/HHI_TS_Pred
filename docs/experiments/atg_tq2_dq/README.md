# TQ2-D1　依赖量化中的可恢复选择

2026-12-19。执行[原研究目标](../../external_inputs/TQ2.md)及[后续优先级调整](../../external_inputs/TQ2_focus.md)。H8 已[独立归档](../atg_tq2/README.md)。本阶段聚焦变换系数的量化、表示与重建，0.50% 为长期方向，无短期数值门槛。

| 研究内容 | 文档 |
|---|---|
| 研究问题、理论继承和既有工作 | [共同答案与恢复条件](01_problem.md) |
| 四状态 DQ 与隐式初态 | [唯一可恢复的扭转边界](02_twist.md) |
| 信息选择的严格化简 | [任意函数到线性函数的三角归约](03_distance.md) |
| 支撑大小与距离 | [精确极限与等号构造](04_limit.md) |
| 源样本及反例 | [几何、候选和真实局部代价](05_cost.md) |
| D1 规范性算法 | [共同幅值和相对相位](06_projection.md) · [整数算法与实例](07_allocation.md) |
| 后续搜索理论 | [未定总量下的保留判据](08_trellis.md) |
| 实验边界 | [局部误差与开销](09_validation.md) · [原生闭环与复现](10_outcome.md) |

[数值记录](../results/atg_tq2_dq/README.md)。D1 两个单点均保持双端一致。未测四点 BD-rate。两位校验的闭合量化属于独立分析，不与 D1 混算。后续应先验证候选保留和块级重建的一致性。

## 脚本交接

1. 轮次与源码　TQ2-D1，本地独立工程附件。文档分支 codex/atg-tq2。
2. 方法与顺序　原始重训练 Current 及 TQ2-D1，`JVET_BJUT_TQ2_D1` 取 1，SPS 标识 0xD2A1。宏 0 为关闭设计。
3. 对照与通道　重训练 Current，LB_HIGH、DepQuant 1、NumSignPred 4，原始步长。
4. 测试矩阵　已完成 RaceHorsesC 从 160 起、FourPeople 从 448 起，各三帧 QP37。两点仅作原生核验。
5. 程序与产物　EncoderApp、DecoderApp、DecoderAnalyserApp。码量、PSNR、逐帧 MD5、10 位重建 SHA-256 和版本记录均已保留。
6. 写表与回传　仅本地记录，不进入正式四点表。
7. 本轮验收　无新增服务器提交或脚本需求。
