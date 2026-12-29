# SIR-D6-19　入口预测与状态传递

[理论、实现和边界](../../../atg_e10_mixed/sir_d6_19.md) · [程序身份](catalog.csv) · [窗口](panel.csv) · [重建核验](match.csv) · [错误标识](negative.csv)

## 同窗四点

- [汇总](bd_summary.csv) · [逐片](bd.csv) · [逐点码率及 PSNR](ctc.csv) · [单点比较](raw_rate.csv) · [每次剔除一片](stability.csv) · [单 QP 替换](qp_summary.csv) · [逐片替换](qp.csv)。按片名等权。负数表示节省。单点替换互不可加。
- [完整解码时间](time_summary.csv) · [逐点](time_points.csv) · [八轮及预热](times.csv) · [顺序与波动](sensitivity.csv) · [有效模型](memory.csv) · [相对 567 的效率](efficiency.csv)。
- [入口和后续状态的影响](by_phase.csv) · [逐点](phase_points.csv) · [逐任务](phase_roles.csv) · [旁路事件](ep.csv)。名义费用正数表示比 Wave18 增加，文件计费另列。select 只记录开发载荷。
- [BVI 35 条历史流](bvi_charges.csv) · [BVI 逐点](bvi_bits.csv) · [冻结前预检](precheck.csv)。BVI 实际节码正数表示节省，不等同于短窗四点。

## 开发集

[任务调用](traffic.csv) · [拟合排序](units.csv) · [入口掩码](policies.csv) · [干预汇总](diagnosis.csv)

| 范围 | 汇总 | 逐片或逐点 |
|---|---|---|
| 只替换行和删除路径 | [费用](impact_average.csv) | [按片源](impact_clips.csv) |
| 保留传递 | [费用](preserve_average.csv) | [按片源](preserve_clips.csv) |
| 预测程序 | [时间](timing_summary.csv) | [逐点](timing_points.csv) · [原值](timing.csv) |
| 接口对照 | [同码流](Shared19_points.csv) | [原值](Shared19_native.csv) |

Gate19 是 preserve 中的 13。两个干预程序对应的数字意义见报告第四节。预测程序只包含预测、更新和轨迹访问。接口对照使用不变的 Wave18 码流，未合并至 Gate19。没有重新编码视频或进行正式全帧测试。