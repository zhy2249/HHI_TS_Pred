# SIR-D6-01　选择性遗忘与跨语法状态共享

[数学、原型与结果](../../../atg_e10_mixed/sir_d6_01.md) · [SIR-D5 历史来源](../sir_d5/README.md)

所有费用均为固定真实轨迹上的名义节省。分母为对应 BVI Current 文件比特，正数有利。baseline 相对 Current，gain 以及 main、four、shift 相对冻结 567 的新增贡献，单位为百分点。total 为相对 Current 总节省。按各配置在同源内平均，再对片源等权。没有新增实际 RD 曲线、候选码流或整机时间。

- [观察清单](observation.csv) · [训练事件数](train16.csv) · [三假设与代理边界](paths_summary_train.csv) · [真实 CTU/CU 入口对照](aligned_summary.csv) · [旁路](ep_summary.csv)。span −2 为 CTU，−3 为 CU。19 片探索，4 片选型，6 片复核。之前在 23 片上观察过总体统计。部分基线权值曾使用所有 BVI 片源。
- [自适应与固定状态](S16.csv) · [变号与轮换](R16.csv)。S16 的中间编号 0 为无历史，1 为固定保留，2 为自适应保留。R16 为变号、逐事件轮换和按路径轮换。最后一位表示轮次。
- [选型对照](transfer_select.csv) · [复核对照](transfer_check.csv) · [选型逐流](transfer_points_select.csv) · [复核逐流](transfer_points_check.csv)。cross 为完整浮点模型减去仅同方向历史读出，保留全部状态衰减。other 为公开项加跨方向读出。static4、fix 为重新拟合后的对照。A4、D4 仅为旧版本的同点资料，这些点曾参与二者选型。
- [选型量化](quant_summary_select.csv) · [冻结量化](quant_summary_check.csv) · [选型点](select.csv) · [复核点](check.csv) · [接收任务](destinations.csv)。four 与 shift 分别为 Q4 与 Q8。byte、block 是另外两种量化对照。任务归因不可理解为各自独立训练的收益。
- [数值一致性](avx.csv) · [内核计时](timings.csv) · [各轮](local_clock.csv)。zero 为保留等概率处理的两类旁路事件数。计时单位 ns/输入事件，按点取三轮中位数。这些结果不含实际解码时间。
