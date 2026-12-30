# SIR-D6-29　直接使用已有读出量的在线适应

[研究报告](../../../atg_e10_mixed/sir_d6_29.md) · [程序身份](catalog.csv) · [版本参数](cards.csv) · [上轮](../sir_d6_28/README.md)

## 固定决策短窗

- [窗口](panel.csv) · [实际码量、PSNR 和重建校验](ctc.csv) · [单点码率](raw_rate.csv) · [逐片 BD-rate](bd.csv) · [等权平均](bd_summary.csv) · [单点替换](qp.csv) · [替换汇总](qp_summary.csv) · [删片敏感性](stability.csv)。直接积分，负数表示节码。单点替换不能相加。34 个参考版本沿用已核验的同窗结果。新增三版共 132 点。
- [算术轨迹](packets.csv) · [逐点摘要](checks.csv) · [标识拒绝](negative.csv)。每版 44 点，原生解码共 4,272 帧次。未重编码视频，未执行正式全帧或恢复 DQ8。
- [逐轮 CPU](times.csv) · [逐点](time_points.csv) · [汇总](time_summary.csv) · [删轮](drop.csv) · [单位收益](unit.csv) · [稳定性与直接速度比](effect.csv)。六点同核轮换，第 0 轮只预热。
- [参数、状态和操作数](layout.csv) · [程序段](sections.csv) · [同任务访问](dependency.csv) · [汇总](dependency_summary.csv)。状态另计。读表列 read 为增益及动态系数，实际还需计入衰减时的控制量。总读量为 write + control。

## 非 CTC 分析

- [逐帧传参](summary.csv) · [参数簿](book_summary.csv) · [联合表训练](coupled_summary.csv) · [整数身份](coupled_identity.csv)。传参启用与不启用均计费。正数表示额外节省，单位为原始文件百分点。
- [语法缺口](role.csv) · [单一条件](conditional.csv) · [可见信息对照](front_plan.csv) · [对照结果](front_summary.csv)。该诊断会运行旧教师，不能当作轻量候选。
- [反馈梯度](derivatives.csv) · [反馈训练](pace_summary.csv) · [取整和衰减](merge_summary.csv) · [开发流预检](pre.csv) · [实例](example.csv) · [逐维计算](lanes.csv)。V160、V161、V261 依次为 Lean29、Core29、Duo29。
- [训练规模](source_counts.csv) · [分组](split_plan.csv) · [片源归属](split_ids.csv) · [增益敏感性](sensitivity.csv) · [逐片](source_effect.csv) · [逐流](split_points.csv)。固定 Lite28，只重训 296 个部署增益，在 25 条开发流上离线评估，未据此修改冻结模型。
- [历史验证逐流](bvi_points.csv) · [按源平均](bvi_summary.csv)。6 个片源 35 条流。节省按原文件比特归一，正数为节省。不是 CTC BD-rate。
