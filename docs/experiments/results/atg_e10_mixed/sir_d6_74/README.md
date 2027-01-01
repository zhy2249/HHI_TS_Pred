# SIR-D6-74　一次映射与共享慢校准的直接检验

[方法与结论](../../../atg_e10_mixed/sir_d6_74.md)

BVI-DVC 原有 52 条拟合流和异源 20 条开发流。LB 16 帧，RA 33 帧。先在片源内等权，再在四个开发片源间等权。正值表示新省下的算术载荷占重训练 Current 完整文件的百分点。

- [初始投影](projection.csv) · [六项参数](scalars.csv) · [方案](plan.csv) · [逐点重放](replay.csv) · [逐点](points.csv) · [汇总](summary.csv) · [分片](clips.csv) · [逐点直接差](direct.csv) · [比较](compare.csv) · [范围](range.csv)。
- [策略 LB](lb_frames.csv) · [RA](ra_frames.csv) · [在线计数](activity.csv) · [帧选择](choice.csv) · [逐点](frame_points.csv) · [平均](policy.csv) · [选择次数](counts.csv) · [配对](pairs.csv) · [比较](versus.csv) · [分片](clips_policy.csv)。
- [分离重算 LB](lb_solo.csv) · [RA](ra_solo.csv) · [选择明细](ticks.csv) · [逐点](joint_points.csv) · [平均](merged.csv) · [配对](deltas.csv) · [差值](differences.csv) · [头部](paid_flags.csv)。total 和 nominal 是流内按帧累计量，counter 为当前帧归一化计数。选择信息计入 coded 和 binary。
