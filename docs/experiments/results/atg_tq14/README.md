# TQ14　旧候选与同出口联合支撑量化

[分析目录](catalog.csv) · [报告及方法](../../atg_tq14/README.md)。费用节省为正，负数代表退化。使用存档而无新编码点，无候选 PSNR、分量及 6∶1∶1 BD-rate、整机耗时或补点。

## 同一入口内的旧费用

- [Q 六个历史输入](inputs_q.csv)按行编号 0 至 5。[数值记录](ingest.csv)、[W 旧尺度](wide_inputs.csv)、[L 旧窗口](inputs.csv)、[误差投影](residuals.csv)。L 的 positive 为普通 DCT 子集。Q4、Q2 是六个短窗中的开发和追加，LB8、RA1 包含在 LB21、RA5 内。
- [Q 逐点](priced.csv)和[汇总](qsum.csv)。3 代表统一的原字和终态、末列与一次中途替换，5 在此基础上放开旧强制重搜及起点。terminal 限同出口，CG 再限同组，fixedL 不动末位置。K 为数量变化。move 是同时新增并删除，含可能的数量变化。各约束重新取最优，非累加项。
- [受限预算](front.csv)、[每次选择付费](pricefee.csv)、[TQ13 对照](anchor.csv)。oracle_repricing 需要事先有真失真，rawPick 为改用滤波前误差选择再看真实代价。
- [对应位置](paired.csv)为所有旧记录，包含两个追加点独有的模式。独立分析统一限主池的 32729 条，见[价差](pairs.csv)及[后续查询](after.csv)。pairs 中 swap 只作逐边诊断，choose 对每个入口仅保留一次机会。
- [传递开销](markers.csv)、[标志理想费](allowance.csv)、[末端恢复](suffixmean.csv)。两种机会池各有独立参考，不能混读。

## 新重建和独立验证

- [主方案逐点](mainPoints.csv)、[价格拆分](primary.csv)与[覆盖](scale.csv)。width=4 每四位置汇合，16 同组，1024 同 TU。lock 0 全部，1 逐点支撑相同，2 每对非零数相同，3 每对总幅值相同，4 两者，5 幅值逐项固定。toll 每次改变一个幅值的假设价格。R 是主方案，J 是前向拟合的成对重建，N 是禁止零标签合成的对照。大写 R、D 列是价格和失真贡献。
- [实例](illustration.csv)、[路径余量](margin_mean.csv)、[八点重排](ringmean.csv)。margin 中 supportNet 是原价能因改变支撑直接改善的上界，supportRegret 是允许异支撑对锁支撑的条件增量上界，两者基线不同。N 与 R 的 own 采用各自的位移幅度。
- [旧字完整投影](actual.csv)、[换片名检查](cross.csv)、[普通 DCT 子集](project_mean.csv)及[逐窗检查](rescore.csv)。actual 路径固定存档出口，solver 使用代理赢家的出口。before、final 为两个观察点的投影，可含原有滤波影响，未对新字重算滤波。固定实际支撑的投影没有为零标签恢复新坐标时不可用的误差补值。
- [历史 CPU](costs.csv)、[工作量限额](work.csv)、[独立穷举](check.csv)。其余程序、候选诊断和数据字典在本地复算包。
