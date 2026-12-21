# SIR-A　共享信息表示分析数据

[分析和交接](../../atg_sir_shared/README.md) · [原记录目录](../atg_tq6_pd/README.md) · [输入和归档身份](catalog.csv)

本轮未重新编解码。输入为 9 条已有重训练 Current 记录，共 115 帧。六条 LB_HIGH 三帧窗和三个 QP32 较长窗口保留独立用途。普通路径仅用可对齐的已记录亮度样本。没有候选码流、正式 BD-rate、单 QP 替换、补点或新增软件计时。此前 TQ6-PD 的逐帧校验状态沿用存档。每种起点及帧数见[观察人口](roster.csv)。

| 长窗与起点 | 原码量 bit | 适用 TU | 3 位价格的换价 % | 改选 % | 联合 % |
|---|---:|---:|---:|---:|---:|
| LB KristenAndSara 448，32 帧 | 212808 | 366 | −0.001811 | 0.002620 | 0.000809 |
| LB PartyScene 320，32 帧 | 586424 | 1624 | 0.015763 | 0.001281 | 0.017044 |
| RA PartyScene 96，33 帧 | 1049336 | 2588 | 0.005458 | 0.001346 | 0.006804 |

正值为局部等效节省。主表为基准和试验均允许同样动作、动作槽价格相同的三位系数读出对照，RA 采用两个 LB 窗口拟合。原码量用于归一化。另有只用 KristenAndSara 拟合 RA 以及非默认额外 4 bit 的对照。

- [普通查询和复用数](reuse.csv) 收录六个短窗的 sigCtxIdAbs 计数，合计 138,364 次，其中 35,094 次位于每组的最后三个待处理位置。完整行缓存与三位置检查范围重叠。
- [多任务分组](compact.csv) · [活动直方图](early_hist.csv) · [不同信息来源](early_short.csv)。bi 为双列表，N 为合格 TU 观察事件，other 为 SBT 或变换类型事件，larger 为出现幅值至少 2，energy 为归一化预测误差测试。量纲为 bit/事件，未进入码流统计。
- [名义费用](bin_sum_short.csv) · [跨片统计](entropy.csv)。仅比较显著性和第一个大于标志。raw、w1、p3 为 Current、W1、J3-Add，change 相对共同校准，vs_logged 相对原概率行。
- [按类固定动作](scores_short.csv) · [统一计价](pricing_short.csv) · [按图像计价](byframe.csv) · [分阶段更新](cascades.csv)。byframe 各项为等效 bit，其余主值按总码量转为百分比。wire 为七类，mass、total 为截到 3 或 6 的邻域和，prior 为早期邻域诊断，density 为前段非零数截到 6。noParty 排除同片名，dummy 是不可部署的错位对照。
