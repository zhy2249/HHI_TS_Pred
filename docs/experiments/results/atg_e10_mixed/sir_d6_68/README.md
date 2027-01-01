# SIR-D6-68　未选间隔的历史恢复及信息来源

[方法与结论](../../../atg_e10_mixed/sir_d6_68.md)

BVI-DVC 52 条拟合、20 条开发。各点按重训练 Current 完整文件位数归一，片内再片源间等权。正号为相对 Core57 的额外节省百分点，直接比较按指定基准。

- [拟合源](sources_train.csv) · [开发源](sources_select.csv) · [间隔计数](visits.csv) · [矩阵范围](operators.csv) · [训练误差](predicted.csv) · [检查](proof.csv)。组 0 连续，组 1 仅旁路，组 2 混合，3 至 7 依次为一个、两个、三至四、五至八和更多未选常规路径。
- [重放观察](observed.csv) · [路径入口](entry.csv) · [各点](points.csv) · [平均](summary.csv) · [各片](clips.csv)。paid 表示实际算术载荷节省，ideal 为名义费用，read 和 write 为每百个常规判断的宽分支调用与写入。err 为间隔后状态误差相对跳过的比值，bound 未记录该指标。
- [逐点直接差](direct.csv) · [平均直接差](compare.csv)。feed 和 drive 分别恢复原宽输入和原宽驱动，仅为信息诊断。
