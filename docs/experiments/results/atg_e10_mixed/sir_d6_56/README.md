# SIR-D6-56　分量联合概率与隐式选择上界

[方法与结论](../../../atg_e10_mixed/sir_d6_56.md)

复用 BVI-DVC 36 对历史流，同一组 52 条拟合、20 条开发。以 Link42 为直接参照，占同点 Current 文件位数的节省百分点，正值改善，片内再片间等权。训练端目标采用另行说明的权重和自然对数。

- [样本与父码量](panel.csv) · [方向系数](axes.csv) · [比值](eigen.csv) · [强度](scanner.csv) · [按拟合区排序](chosen.csv) · [连续费用](value.csv)。
- [拟合轨迹](progress.csv) · [初步收敛](fitted.csv) · [冻结先验](priors.csv) · [分支数](complexity.csv)。拟合使用单精度中间列，最终上界用双精度原列直接核对。
- [按类切线](bound.csv) · [全部导数](slopes.csv) · [目标与上界](limit.csv)。开发优化仅作理论诊断，部署仅使用拟合区数据。
- [算术载荷](replay.csv) · [逐点](points.csv) · [汇总](summary.csv)。ideal 和 block 分别为前缀和整块连续节省。unpaid、signal 的 intra、分支更新和改行计数未分项统计，原表以零占位。unpaid 略去选择位，不能独立解码。
