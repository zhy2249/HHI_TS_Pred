# SIR-D6-49　Residue48 的等价计算与实现选择

[方法与结论](../../../atg_e10_mixed/sir_d6_49.md)

Exact49 使用 Inline 实现及 0xD7A4 语义。由逐字节核验，沿用[上一轮的完整四点曲线和逐 QP 记录](../sir_d6_48/README.md)。本轮新增的是等价性证明及同条件的软件计时。码流相同，实验增量节码为 0。

- [常规位覆盖](coverage.csv) · [任意精度互补检查](reflect.csv) · [真实整数边界](exact.csv)。修正量在 −96 到 96，逐行检查互补、整点和宽度。
- [第一批执行](pilot.csv) · [逐点](pilot_cells.csv) · [汇总](pilot_timing.csv) · [第二批](second.csv) · [逐点](second_cells.csv) · [汇总](second_timing.csv) · [开发选择](ranking.csv) · [软件布局](layout.csv)。BVI 四个开发工作点，每批预热一轮、正反共十轮。Base 是原始 Residue48 实现。
- [20 个开发点](verify_select.csv) · [35 个复核点](verify_check.csv) · [44 个主窗点](verify_ctc.csv)。每条均用原重训练 Current 重写，与上一版完整文件比较，并核对各帧重建。主窗[输入](source.csv) · [逐片](bd.csv) · [汇总](bd_summary.csv)。负号为节省。
- [六点原始复测](clock.csv) · [逐点](point.csv) · [汇总](aggregate.csv) · [留一轮](sensitivity.csv) · [单位收益](unit.csv)。v48 对旧实现的同一份流计时，比值小于 100 表示较快。未运行原始视频模式搜索、正式全帧或服务器实验。
