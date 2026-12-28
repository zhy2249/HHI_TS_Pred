# NJ3 既有子任务结果复核

[分析](../../../../atg_e10_mixed/nj3_tasks.md) · [37 个子任务](review.csv) · [各版本和别名](all.csv) · [各族与整模](groups.csv) · [配置与分量](components.csv) · [逐片分量](sequence.csv) · [逐点源表指纹](sources.csv)

复核原先已经登记的短窗结果。未新增测试点或重新拟合。来源由 source、solo、parent、off 与同名工程的模式表和记录对应，单开对 Current，末加为 parent 对 off。重建、帧数、配置和参考流指纹逐项检查。Q1/N 为 Q1 的模式 457。当前组合只在不同历史程序间使用相同锚点和重建进行比对，不允许将旧的宏号直接移植至其他工程。review.csv 中的 key 为阅读索引，id 是对应工程的开关。可省表数只计算单独关闭本项后不再需要的表。表中逻辑读取未换算 CPU 时间。

- NJ2 提供 M30 及 N1 的其他比较版本，见[逐点](../../nj2/points.csv)、[后补点](../../nj2/later_points.csv)、[登记号](../../nj2/links.csv)及[查表](../../nj2/activity.csv)。
- NJ3 提供 N2～N6，见[逐点](../points.csv)、[子项](../component.csv)、[开关](../switch.csv)及[查表](../activity.csv)。
- Q1 提供原 386 的 Q 整族和未继续拆分的 9 项，见[逐点](../q1/points.csv)、[开关](../q1/modes.csv)及[查表](../q1/access.csv)。
- Q2 提供 Q06 和 Q14 细分，见[逐点](../q2/points.csv)、[子项](../q2/parts.csv)、[开关](../q2/links.csv)、[访问](../q2/cost_tasks.csv)和[完整窗口定义](../q2/cases.csv)。
- main、hold、extra、later 是按起点分别保存的原窗口。ext 对应 LB7 或 RAC。wins 为扩展集合中末加节码的片数。空项为相应集合缺完整曲线，不作填补。Q12 为恒等映射。以上对照用 6∶1∶1 BD-rate，负值节码，逐片等权。
