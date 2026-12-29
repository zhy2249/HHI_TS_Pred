# SIR-D6-06　条件均值与系数路径

[推导、模型、手算例及测量边界](../../../atg_e10_mixed/sir_d6_06.md) · [版本目录](catalog.csv) · [矩阵和输入](panel.csv) · [逐帧核验记录摘要](match.csv) · [身份不匹配检查](negative.csv)

## 短窗四点

- [逐点码量与 PSNR](ctc.csv) · [逐片直接比较](bd.csv) · [等权汇总](bd_summary.csv) · [逐 QP 单点替换](qp.csv) · [替换汇总](qp_summary.csv) · [原始单点比率](raw_rate.csv) · [实际码量差](point_differences.csv) · [每次去掉一个片源](stability.csv)。原 Current 固定决策。LB7 包含 LBC 和 LBE，RAC 只有同名四片 C。SEI 不计，身份信令计入。BD-rate 负值有利。每项替换保留另三点，结果不能相加。
- [解码汇总](time_summary.csv) · [逐点中位数](time_points.csv) · [逐轮计时](times.csv) · [相对 C8 的波动](sensitivity.csv) · [模型与动态状态](memory.csv) · [整数界限](bounds.csv) · [实际事件和更新次数](ctc_scope.csv) · [旁路转入](ep.csv)。计时含进程启动和模型加载。cycle 0 仅预热。存储按字节，net 不含 567，wideBytes 为未压紧的核验对象。
- [费用分解](fee_summary.csv) · [逐片对应值](cash.csv) · [分支](credit_units.csv) · [语法任务](credit_tasks.csv) · [逐片分支](credit_clips.csv)。分母为 Current 计费比特，正值有利。base 和 prev 为 567 对 Current 及 C8 对 567。gain、fold_only、light、joint 为相对 C8 的漂移、路径含重训、合用和交互名义费用。initial、later 为漂移首帧和后续。integer、fold_integer 为区间费用，actual、fold_actual 为最终码量。

## BVI-DVC

- [冻结后 35 流实际文件重放](bvi_charges.csv) · [逐流](bvi_bits.csv)。以原始文件含 SEI 比特为分母，正值有利。未计算此集合的 BD-rate。复核片源曾在历史实验中出现。
- [独立名义费用与交互](ab_roll.csv) · [明细](ab_points.csv) · [不同状态宽度与写回方式](variants.csv) · [延迟队列](queue_roll.csv) · [不同反馈目的地](feedback.csv) · [二阶估算](flat_summary.csv) · [分角色二阶估算](split_summary.csv)。train、select、check 分别指 19 个拟合、4 个选型、6 个历史复核片源。漂移状态在最终概率行生成后更新，原 CABAC 窗口和旧评分历史保持原更新路径。旧慢窗试验见[上期附记](../../../atg_e10_mixed/sir_d6_05_context.md)，不计入两项结果。
