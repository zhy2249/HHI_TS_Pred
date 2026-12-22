# TQ15　存档观测、局部等效节省和边界

[报告与交接单](../../atg_tq15/README.md) · [资料分类](catalog.csv) · [长窗各点](summary.csv) · [六点近价汇总](qmean.csv) · [六点明细](q.csv)

共用重训练 Current。这里没有新增原生码点、码流长度、分量 PSNR、BD-rate、耗时或补点。数值正号为节省，包括 `test`、`post` 等旧最终误差复核列。模型与窗口不可相加。

- Q 点号 0 至 5 见 [输入](inputs_q.csv)、[入口](ingest.csv)、[配对数](paired.csv)、[双叶预算](balance.csv)。`same` 同 DQ 出口，`cg` 附加同系数组，`sameL` 再附加同末位，`k` 改变非零数，`move` 含删除和新增。`cap` 为允许的原分数位差，1e12 表示不限制。`records` 在汇总表为每点平均改变记录数。
- W 与 J 的四点分别见 [W 身份](wide_inputs.csv)、[J 身份](orbit_inputs.csv)、[J 价格](j.csv)、[免费重建](ideal.csv)、[二元组](dual.csv)、[共同选择](policies.csv)。`train` 的 01 与 23 对应两片，`inside=0` 为未用于该次拟合的点。
- L 点号 6 至 31 见 [原窗口](inputs.csv)、[原误差](residuals.csv)、[旧符号](signs.csv)。[方向搜索](gram.csv)、[二维穷尽](plane.csv)、[权值](frozen.csv)、[G8 各点](integer.csv)、[分组均值](integer_mean.csv)、[重选对照](regret_mean.csv)。`reference` 为单中心，`paid` 为净节省，`comp` 为相对单中心的增量。`test` 用最终误差复核原选择，`postMax` 为事后重选再付费。
- [R8 各点](r8.csv)、[均值](rmean.csv)、[符号区间](flip.csv)、[区间均值](flip_mean.csv)、[放宽幅度](cap_mean.csv)、[具体例子](samples.csv)。`err` 为旧局部误差，`post` 为旧最终误差。`held` 保持原符号，`free` 放开方向，`low/upper` 限制为原符号翻转，`high` 为免费非负幅度的上界。
- [工作量](work.csv)、[原 LB 数据折算的预算](budget.csv)、[数值交叉核验](verification.csv)。预算是历史 CPU 时间的 2%，不涉及本轮程序速度的测量。

全套数值输入、Lean 证明与脚本留在本轮独立复算包，仓库只记录小型派生表与资料指纹。
