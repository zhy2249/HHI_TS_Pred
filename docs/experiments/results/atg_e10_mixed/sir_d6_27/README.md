# SIR-D6-27　成对状态更新与条件读出

[研究报告](../../../atg_e10_mixed/sir_d6_27.md) · [版本和程序](catalog.csv) · [四版紧凑文件](cards.csv) · [上轮](../sir_d6_26/README.md)

## 短窗

- [窗口](panel.csv) · [总码率和分量](ctc.csv) · [同 QP](raw_rate.csv) · [逐序列](bd.csv) · [等权平均](bd_summary.csv) · [替换单点](qp.csv) · [单点汇总](qp_summary.csv) · [删片](stability.csv)。固定编码决策的整数算术重写、独立解码及四点曲线，负值更优。
- [码量与摘要](packets.csv) · [逐流凭据](checks.csv) · [信令错配](negative.csv) · [按编码顺序分解](frame_points.csv) · [图像汇总](frame_summary.csv)。四个新增模型各 44 点，5,696 帧次。分图像的同 QP 节省为相对 Wide26 的增量，分母是 Current 计费比特。
- [计时记录](times.csv) · [分点](time_points.csv) · [配置均值](time_summary.csv) · [留一轮](drop.csv) · [相对 567 单位效率](unit.csv) · [中断样本，未纳入](interrupted.csv)。同核交替计时以 Wide26 作父版本对照。
- [模型总量](memory.csv) · [实际布局](layout.csv) · [程序段](sections.csv) · [还原检查](agreement.csv) · [实例](example.csv)。

## 推导与开发

- [单分支覆盖](coverage.csv) · [各任务调用](roles.csv) · [未来影响](lag.csv) · [分解后交叉影响](coherence.csv) · [状态干预](factor_summary.csv)。
- [完全共享对照](trial_summary.csv) · [读出精度](refine_summary.csv) · [自由校正](correct_summary.csv) · [强校正](tune_summary.csv) · [受限校正](trust_summary.csv) · [整流联合方程](reduced_summary.csv) · [输入联合](compose.csv)。开发列的正值为相对 Joint24 的额外载荷百分点。原型参数字节不替代程序实测依赖。
- [开发预检](pre.csv) · [开发逐事件摘要](audit.csv) · [历史复核](bvi_points.csv) · [历史片源等权](bvi_summary.csv)。留出列的正值是节省。按 BVI-DVC 片名分区。本轮 CTC 未用于调参或选结构，未重跑编码搜索、正式全帧或服务器作业。
