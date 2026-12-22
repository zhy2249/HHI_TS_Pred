# TQ16　原始矩阵、联合读出与有限搜索验证

[研究报告](../../atg_tq16/README.md) · [范围](catalog.csv) · [主结果逐点](comparison.csv) · [主结果均值](comparison_mean.csv)

单位为整窗参考位数的百分比，正值表示节省。使用原重训练 Current 的旧观察，无新增实际码点、分量 PSNR、分量或 6∶1∶1 BD-rate、实测时间。每个原始点可在多个分组出现，不能将这些均值叠加。

## 原始观测和拟合

- [窗口与指纹](inputs.csv) · [来源代码](origin.csv) · [提取](ingest.csv) · [17 窗位置补充](pairs.csv) · [整数核验](identity.csv)。编号 6 至 31 延续旧档。`read`、`confirm` 只记录附加字段的初步匹配。最终赢家用整数样点匹配确定。方向表不唯一。
- [边界参数](graph.csv) · [极分解迭代](training.csv) · [图基更新](graph_train.csv) · [原集合对照](baseline_mean.csv)。`withFee` 和 `withFeemin` 表示 DCT 免去 MTS 标志后的原集合优势区间。`A` 为重新优化旧字与归档原字的代理差，不能当作新收益。
- [终态分配](book.csv) · [单地址筛选](single.csv) · [独立窗口的事后界](limit_eval.csv) · [分散标记](decode_mean.csv) · [帧内成对范围](intra_mean.csv)。`new` 代表 20 对全新基，`all` 代表再加 4 对原基和 4 对从旧基重估的矩阵，`budget` 代表保留原四对。`robust` 是有限搜索找到的可实现值，`upper` 是同问题上界，`free` 忽略共同放置限制。

## 判断主表

- `Full` 即 F。`RP` 分别激活 P1 和 R2。`P4R6` 扩大替换。`lo/scenario/hi` 分别是主成对范围下界、指定情形、上界。`local/post/alt` 分别表示旧局部误差、旧最终误差、另一套幅值费用。字母 Lo 与 Hi 后缀指相应复核口径逐块最坏和最好值。`first` 为首帧贡献。
- `D` 与 `R` 是独立失真、码率部分。`tax` 是 R 内的标志和索引贡献。`added` 减 `lost` 得净收益。[跨窗口统计](robust.csv) · [重新计价](stress_mean.csv) · [实例](example.csv)。
- [算量](work.csv) · [搜索筛选](filter_mean.csv) · [矩阵](operators.csv) · [数值核验](checks.csv)。`oldMAC` 是按满候选数计算的像素处理量，非硬件乘加或时钟。`ceiling2` 为已知获益后按该代理预算事后分配的上界。`oldDec` 只用已对齐的历史 LB 参考时间，空值为无匹配记录。
- 原始数值、独立脚本、Lean、RP 整数矩阵检查及详细分支结果只随本轮本地复算包提供。
