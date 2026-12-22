# TQ12　离线数值结果

[研究报告](../../atg_tq12/README.md) · [登记目录](catalog.csv)。所有费用结果均以节省为正。使用历史数值观察，未产生实际候选码率、重建、分量 PSNR、分量或加权 BD-rate。

## Q　候选定价

- [6 点参考](inputs_q.csv)和[正负号核验范围](active.csv)。i=0 至 3 开发，4 和 5 追加。历史路径价格对应[路径保留](../atg_dq_retention/means.csv)。[成本预算输入](costs.csv)复用 TQ7 四个同流点。
- [汇总](summary.csv)和[逐点](test.csv)。主列 pick=first、N=4、W=12、KL=1、beam=0、window=0、trial=0。pool=B 或 D 分别为 B12 与 D12。P4、P8 取额外替代。savePct 是独立增量，oldPct 是未计入的原池搜索价值。gross、D、R、blocks 依次为毛省位、失真折价、分数位变化和启用费。role 是 charge 中的角色约束损失，不能再扣。
- [逐帧](frames.csv)的百分数分母仍为完整三帧。没有合适 TU 的帧不产生记录。首帧与余帧加总到各自的逐点结果。
- [理想传递界](fair.csv)仅对公平外部查询。free 为全部不同字，end 为按出口取最低价，last 增加 K/L 奇偶，held 限定与同池赢家相同出口，ab 为终态幸存者，low 只读低位。k1 至 k6 为理想收益，cap 为指数和界。cheap 和 content 是机会数相对总 bit 的尺度。
- [逐步示例](trace.csv)、[B12 反向验证](certified.csv)、[P4 与 D12 复核](consistency.csv)、[合成答案对照](stability.csv)。trial=-1 整批反转，1 至 8 为固定种子模拟。关闭段不计省位。
- [计价折中](budget.csv)、[重置与搜索](stress.csv)、[纠错与传播敏感性](repair.csv)、[时间限额](deadline.csv)。budget 中的旧字段 oldPct 为代理预估，savePct 为事后结算。H 系列 role 为代理目标价差，full 为原字到混合对照节省。priority 的 full 为允许事后启停的诊断值。

## L　表示与覆盖

- [26 窗清单](inputs.csv)、[符号位置](signs.csv)、[公共块对齐](aligned.csv)、[旁路字段宽度](ledger.csv)、[余量暴露量](exposure.csv)。[不同前缀费用](options.csv)和[同类余量上界](limits.csv)。
- [符号诊断](signbudget.csv)、[长窗位置](long.csv)、[分类汇总](long_summary.csv)。expected 为毛位置减启用费。LB8 与 RA1 是留出子集。LB21、RA5 各含其留出点。
- [单次价格](perbit.csv)、[迁移情景](horizon.csv)、[逐点情景](linked.csv)。正式引用 base=dev，不以这些列代替长窗重计价。
- [TQ11 重叠输入](series.csv)、[常规段位置检查](cohort.csv)。使用旧窗口常规段可见非零数，范围与 L 不同。覆盖不足时不能由此推断实际净值。

其它开发筛选与候选轨迹在本地复算包，无原始视频或码流。
