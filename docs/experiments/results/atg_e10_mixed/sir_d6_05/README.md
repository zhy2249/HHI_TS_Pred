# SIR-D6-05　C8 和 C4 节点共享

[算法、公式与使用边界](../../../atg_e10_mixed/sir_d6_05.md) · [上下文更新附记](../../../atg_e10_mixed/sir_d6_05_context.md) · [上一阶段](../sir_d6_04/README.md)

## CTC 冻结结果

- [实验编号及身份](catalog.csv) · [起点与参数](panel.csv) · [逐点实际码量和分量](ctc.csv) · [原始及新增哈希摘要](match.csv) · [逐点比特差](point_differences.csv) · [名义与实际](raw_rate.csv)。历史五组沿用原先的实体文件及解码记录。Current、567、P128 再次逐字节复现。新增 88 条候选流，独立解码验证通过。去除 SEI，保留信令，沿用相同重建的 Current 分量 PSNR。
- [逐片四点 BD-rate](bd.csv) · [各组等权平均](bd_summary.csv) · [逐片与 QP 替换](qp.csv) · [分 QP 汇总](qp_summary.csv) · [留一片源复算](stability.csv)。LB7 分为 LBC 和 LBE，RAC 仅为同名四片 C。CTC 负值有利。单点替换保留三点参考，不能相加还原整体。
- [解码时间](time_summary.csv) · [逐点时间](time_points.csv) · [逐轮 CPU 和墙钟](times.csv) · [敏感性](sensitivity.csv) · [存储](memory.csv) · [整数上界](bounds.csv) · [标识负例](negative.csv)。同一测试点固定逻辑核，先预热再五轮平衡轮换，逐点 CPU 时间中位数之比等权。A4 和 L128 本次仅引用历史值。
- [分支](credit_units.csv) · [37 个常规任务与旁路](credit_tasks.csv) · [逐片分支](credit_clips.csv) · [名义、区间和实际](cash.csv) · [原旁路转入数](ep.csv) · [有事件节点的访问次数](ctc_scope.csv)。本组归因以原实测 Current 比特为分母，正值有利。base 为 567 对 Current，prev 为 P128 对 567，gain、light 为 C8、C4 对 P128，initial 和 later 为 C8 首帧及后续，integer 为区间费用。归因沿用相同的完整历史，不能看作单独启用收益。

## BVI-DVC 范围

- [35 条历史复核流的整数费用](bvi_charges.csv) · [逐流](bvi_bits.csv) · [四种状态干预](ab_roll.csv) · [干预逐点](ab_points.csv) · [名义消融与归因](role_share.csv)。以原文件含 SEI 比特为分母，正值表示节省。四种干预使用冻结 C8 的相同权值，单独开关结构侧和读出侧的节点注入，joint 扣掉两种用途的单项效应。
- [选型候选](selection.csv) · [节点低维投影](projections.csv) · [符号、幅值、预测频谱诊断](diagnostic.csv) · [读取次数](traffic.csv) · [补录日志](restored.csv)。train、select、check 分别为 19、4、6 片源，复核片源有历史暴露。V 为统一入口，H 为按事件类型改变用途。H 的 mode 第一位是结构编号，后缀 3 表示节点按 3/4 使用，后缀 4 为全量。C8 和 C4 对应 H2、3/4，两种精度的正式结果以 role_share.csv 中的“完整”记录为准。power 依赖预测块，仅做时序上不可直接部署的诊断。
- [上下文反馈的 8 条输入](context_sources.csv) · [名义汇总](context_summary.csv) · [逐流](context_points.csv) · [按任务](context_by_task.csv)。仅使用四个 BVI 选型源，真实解码继续按原规则运行，在独立的影子分支中比较原行、567 和 C8 的更新。各预报位置的变化不能相加，未计入主表，也不属于 BD-rate。
