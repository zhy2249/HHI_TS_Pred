# TQ11 历史数据离线计价记录

[阶段报告](../../atg_tq11/README.md) · [统计清单](catalog.csv) · [序列、参考流指纹及完整码量](cases.csv) · [逐点](window.csv)

编号 i 为 0 至 39。0 至 11 拟合，12 至 19 筛选，20 至 27 留出，28 至 39 为异时间位置。按 LB_HIGH、各窗 32 帧统计。未新增任何视频编解码、分量 PSNR、BD-rate 或整机计时。无补点，RA 不在本次计价内。正值表示名义节省，单位为完整窗口参考码量的百分数。

| 数据 | 定义 |
|---|---|
| [范围对照](comparison.csv) · [详细分量](summary.csv) · [原始分析点](points.csv) | gross 和 percent 未扣标识，net24 与 net48 按每窗分别预扣。comparison 的 pooled 已扣 24 bit，summary 的 pooled 未扣。R0 同价控制 |
| [片名和 QP](breakdown.csv) · [整片互换](cross.csv) | window 中 R2、R4、R6 与对应 cv 列都预扣 24 bit。cross 的 paid 已扣，gain 未扣。互换为两套权值，各点一次 |
| [来源分解](ablation.csv) · [原轴顺序](contrast_axes.csv) · [支撑读取时刻](visible.csv) | 同容量控制，正 extra 或 diff 表示新顺序有利。不可与总量相加 |
| [范围](coverage.csv) · [原位对齐](alignment.csv) · [组合计数](enum.csv) | 原位置的上层截断和价格、TQ10 可匹配子集及固定计数规则 |
| [符号数](packets.csv) · [整数质量核验](mass.csv) | packets 的 symbols 为不限制高层深度的计数。mass 的 packet 按高层最多四层重新分组，报告采用后者 |
| [表规模](model.csv) · [主表条件](checks.csv) · [操作预算](budget.csv) · [单点](cost.csv) | 表值、条件数、历史参考预算。报价用的当前行来自原始自适应状态 |
| [纯函数计时](kernels.csv) · [单点计时](kernel.csv) · [参考 CPU](history.csv) | 已预生成特征的整数查表核心。不是编解码时间比。旧计时来源为 [E11](../atg_e11_20261218/time/main/per_point.csv) |

互换只改变训练片名和得到的表格。核对的历史数据与 TQ10、E10.4 重叠。其余观测费用、完整回执摘要、原型代码、稀疏模型与各组复核记录保存在本地独立材料包。
