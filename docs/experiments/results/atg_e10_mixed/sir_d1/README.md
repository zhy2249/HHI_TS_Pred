# SIR-D1　共享历史的离线数值分析

[完整推导与结论](../../../atg_e10_mixed/sir_d1.md) · [主要结果](main.csv) · [逐点](individual.csv) · [逐片](perseq.csv) · [逐 QP](perqp.csv)

本目录为概率费用与逻辑资源分析。未运行视频编解码器或算术写出，未产生新的码流和四点 RD 曲线。新增节省取正，分母为对应 Current 实际计费比特，配置分列。不要将本表按 BD-rate 汇总。

- [64 个工作点](cases.csv)继承 NJ3-Q2 的实际 Current 输入，四组位置由 window 定义。pools 中 LB7、LBC、LBE、RAC 与原位置有重合。outside 去掉主窗的两条片源，重复位置先在片内平均。[输入摘要](inputs.csv)、[参数指纹](files.csv)和[宿主](routes.csv)提供定位。N 系列分项按[旧新号映射](../nj3/tasks/review.csv)。[完整打分记录](availability.csv)在 36 点可读，其余 28 点的[中间刻度](scales.csv)部分有歧义。D4-P 的实际修改范围全可精确计价。
- [主表](main.csv)中的 gain508、gain567 为 D4-P 对两个宿主的名义节省。baseline 为对应宿主对原始行，total 为 D4-P 对原始行，均为相同分母的名义概率费用。sig 为 N09.5 贡献，其余分支按不同目标分列。adv_lo 和 adv_hi 为大字典延迟自适应的范围。[拟合重合标记](overlap.csv)和[去重合后的对照](separation.csv)基于 E4.1 旧片源及区段。
- [分区](quotients.csv)、[条件读取](conditional.csv)、[年龄分配](lifetimes.csv)、[位宽转换](state_layout.csv)、[连续区间](boundaries.csv)和[状态取舍](trade.csv)。分槽宽度不含其它概率状态、权值及转码表。slot 的含义按论文中的接口固定。
- [全历史与宿主](values.csv)和[方向校准](decouple.csv)含原始行叠加诊断与连续近似。naive 为全强度直接追加，quarter 为四分之一，Active 排除 N09.5。[后验](evidence.csv)中的 best 开头的量使用事后信息。[整数近似](states.csv)的 gain 为二次映射，lo、hi 为一次映射的两界。
- [结构清单](models.csv)、[两次查行](costs.csv)、[一次查行](unified.csv)。空的 gain 表示无法确定唯一值，须使用相应 low、high。小字典路径的[开关](designs.csv)、[各任务保留量](members.csv)、[逐配置](replacement.csv)、[逐序列](replacement_seq.csv)、[逐 QP](replacement_qp.csv)和[逐点](replacement_points.csv)记录分开。D4 对应首龄中点，D4y 是原始两值参照。
- [查表布局](packing.csv)、[配对布局](pair_hardware.csv)、[两值选择](pair_summary.csv)、[逐点两值](pair_points.csv)、[实际紧凑布局复查](packed_check.csv)、[各段数值](rom.csv)。pairFilter 即 D4-P，pairAll 即 D4-Y。lookups、net、select 按全部常规 bin 归一。rom 的 gain 为未归一的节省 bit，未计码流传播。
- [BVI 来源](bvi_sources.csv)、[两级历史检查](bvi.csv)。reader 2 为预测模式，3 为 LFNST。数据按原任务分层抽取，只有两个历史位置可见，bvi_check 为历史选型集。per_million 以每百万本族事件的预测 bit 计。
- 原始视频、码流、轨迹、模型数值与推导程序不随文档分支上传。独立分析材料包另附校验清单。