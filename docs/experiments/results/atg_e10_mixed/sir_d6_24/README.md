# SIR-D6-24　直接概率方向与路径强度

[研究报告](../../../atg_e10_mixed/sir_d6_24.md) · [初次程序](catalog.csv) · [冻结模型](cards.csv) · [去重构建](compared.csv) · [上一轮](../sir_d6_23/README.md)

## 冻结的短窗

- [窗口与输入](panel.csv) · [实际码量及分量](ctc.csv) · [同 QP](raw_rate.csv) · [逐片](bd.csv) · [四点汇总](bd_summary.csv) · [替换单点](qp.csv) · [替换汇总](qp_summary.csv) · [删片范围](stability.csv)。四个新候选共 176 点，复用参考 616 点。负 BD-rate 表示节省。QP 替换不能相加。
- [算术读写](packets.csv) · [重建哈希](checks.csv) · [R1 拒绝错误身份](negative.csv) · [R2 再次核验](ready.csv) · [R2 拒绝错误身份](ready_negative.csv)。R1、R2 仅赔率常量复用方式不同，对应同一套码流，不重复统计 BD-rate。
- [时间](time_summary.csv) · [六点](time_points.csv) · [轮换明细](times.csv) · [删轮](drop.csv) · [单位收益](unit.csv)。每点七个程序，cycle 0 预热，正式轮次为 1 到 7。新程序时间采用 R2。Current、567、Pulse23 为同批对照。
- [模型](memory.csv) · [两版只读数据](rom.csv) · [图像贡献](frame_summary.csv) · [逐点分解](frame_points.csv)。按实际文件计费，正数为比 Pulse23 多节省的百分点。total 为相对 Current 的节省。

## 机制证据与独立数据

- [中间行干预](probe_summary.csv) · [基础分数](scores.csv)。mask 的位值 1、2、4、8、16、32 分别对应主方向差分等级、主方向分档、入口、对数几率差、终点写回、路径统计。64 表示用分数近似对数几率差。mode 0 用原始行代替，1 为一阶，2 为二阶。额外费用为正时退步。
- [方向拟合](plane_fits.csv) · [整数模型](plane_cards.csv) · [整段重放](flat_summary.csv) · [地址及写回](addr_summary.csv)。kind 0 直接生成全部方向，1 保留原始行分档，2 为保留中间行分档的对照。fields 中 0、1、2、3 是常数、总分、原始行及差分。整数重放的正数表示新增节省。
- [拟合轨迹](gram_train.csv) · [开发轨迹](gram_select.csv) · [按阈值](usage.csv) · [线性对照](linear.csv) · [共享秩](rank.csv) · [共同尺度](common.csv) · [入口选择](supply.csv)。局部二次近似按整个分区总比特归一，正数表示估计可节省的百分点。
- [消融](effects.csv) · [组合](post_summary.csv) · [压紧版](packed.csv) · [复用次数](path_counts.csv)。整数节省相对 Pulse23，add 为相对同方向但未用强度的对照。short 和 wide 分别用八和十六个输入。
- [赔率穷举](division.csv) · [成对方向穷举](arithmetic.csv) · [主映射无除法对照](exact_native_summary.csv) · [其原始计时](exact_native.csv)。无除法对照属于 Pulse23 等价试验，不与本轮最终新版本混合。
- [BVI 预检](pre.csv) · [历史复核](bvi_summary.csv) · [逐流](bvi_points.csv) · [逐源](bvi_clips.csv)。BVI 只用历史可用点，不计算正式 BD-rate。

没有使用 CTC 训练、调参或选模型。未测视频重新编码时间，未开展正式全帧、服务器测试或 RTL 综合。