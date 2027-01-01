# SIR-D6-79　按当前及后续费用合并读出与写入

[方法与结论](../../../atg_e10_mixed/sir_d6_79.md)

同一批 BVI-DVC 的 10 片源拟合，4 片源开发。片内再片源间等权，按同点完整 Current 文件位数归一。正数表示新增节省的百分点。
- [观测](input.csv) · [原地址](branches.csv) · [合并映射](maps.csv) · [布局](plan.csv) · [递推验证](proof.csv)。
- [首批载荷](billed.csv) · [各点](points.csv) · [均值](summary.csv) · [各片](clips.csv) · [直接比较](direct.csv) · [逐点差](diff.csv) · [首批取舍](trade.csv)。
- [重新求解](refits.csv) · [整流价格](improved.csv) · [均值](refined.csv) · [各点](refined_points.csv) · [综合取舍](all.csv)。gain 相对 Core57，extra、orig 相对 fold_u，delta 相对每个分组原有中心。压紧布局独立报告，当前重放程序加载时会展开。
