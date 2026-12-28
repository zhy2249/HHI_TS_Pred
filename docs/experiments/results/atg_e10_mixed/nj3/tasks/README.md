# N01～N09 既有子任务结果复核

[多方读取理论分析](../../../../atg_e10_mixed/atg_reader_note.md) · [逻辑访问与名义费用](atg_readers.csv) · [逐点计数](atg_readers_points.csv)

[低收益子任务分析](../../../../atg_e10_mixed/nj3_weak_tasks.md) · [开发集对照](weak_development.csv) · [上下文名义费用](weak_context.csv)

[新旧技术编号](names.csv) · [统一目录](../../../../atg_e10_mixed/n_experiment_numbers.md)

主表与版本表使用两位数方向号 unit 和任务号 key，old_unit、old_key 保留原编号。groups.csv 中实测对象按 old_unit 与 what 区分，N07～N09 下为各原族分项，三组各自合开的结果尚未测量。names.csv 中 ranking 为排序参照族的 LB7 与 RAC 独立 BD-rate 均值，不能当作归并后方向的实际收益。后缀按方向内保留优先级排序，和实际语法顺序分开。工程名及结果关联字段保持原样。

[分析](../../../../atg_e10_mixed/nj3_tasks.md) · [37 个子任务](review.csv) · [各版本和别名](all.csv) · [各族与整模](groups.csv) · [配置与分量](components.csv) · [逐片分量](sequence.csv) · [逐点源表指纹](sources.csv)

复核原先已经登记的短窗结果。未新增测试点或重新拟合。来源由 source、solo、parent、off 与同名工程的模式表和记录对应，单开对 Current，末加为 parent 对 off。重建、帧数、配置和参考流指纹逐项检查。Q1/N 为 Q1 的模式 457。当前组合只在不同历史程序间使用相同锚点和重建进行比对，不允许将旧的宏号直接移植至其他工程。review.csv 中的 key 为阅读索引，id 是对应工程的开关。可省表数只计算单独关闭本项后不再需要的表。表中逻辑读取未换算 CPU 时间。

- NJ2 提供 M30 及 N1 的其他比较版本，见[逐点](../../nj2/points.csv)、[后补点](../../nj2/later_points.csv)、[登记号](../../nj2/links.csv)及[查表](../../nj2/activity.csv)。
- NJ3 提供 N2～N6，见[逐点](../points.csv)、[子项](../component.csv)、[开关](../switch.csv)及[查表](../activity.csv)。
- Q1 提供原 386 的 N07～N09 合开和未继续拆分的 9 项，见[逐点](../q1/points.csv)、[开关](../q1/modes.csv)及[查表](../q1/access.csv)。
- Q2 提供 N07 内预测模式和 N08 内 LFNST 的细分，见[逐点](../q2/points.csv)、[子项](../q2/parts.csv)、[开关](../q2/links.csv)、[访问](../q2/cost_tasks.csv)和[完整窗口定义](../q2/cases.csv)。
- main、hold、extra、later 是按起点分别保存的原窗口。ext 对应 LB7 或 RAC。wins 为扩展集合中末加节码的片数。空项为相应集合缺完整曲线，不作填补。N09.5 为恒等映射。以上对照用 6∶1∶1 BD-rate，负值节码，逐片等权。
