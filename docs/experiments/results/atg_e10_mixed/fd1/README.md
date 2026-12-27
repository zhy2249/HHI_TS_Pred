# FD1　原版三组查表拆分

[结果说明](../../../atg_e10_mixed/fd1_results.md) · [原版母模型](../streams.csv) · [MA1 各语法族](../ma1/families.csv) · [ER1 原权值对照](../er1/overview.csv)

- [重组汇总](main.csv) 与 [逐点身份](identity.csv) 覆盖 3 组 × 2 配置 × 2 条片 × 4 个 QP。三个差值列分别是七块对原完整、20 族对原完整、9 族对六项。每条原始轨迹均核对完整信令和计费码量。
- [状态检查](check.csv)、[独立解码](decode.csv)、[表归属](membership.csv)、[原有选组方式](modes.csv)。W1 的 slots 为 0～5 号校准槽对应语法族，−1 表示该点未触发。
- [三组横比](across.csv)、[带条件增量](matrix.csv)、[直接比较](direct.csv)、[逐序列曲线](curves.csv)、[逐点数据](points.csv)。固定决策，各条比较使用同一组 PSNR，按原有重训练 Current 参考点和四个 QP 的 PCHIP 复算。各配置两片等权。百分数按原始数值登记。
- [每族实际调用](work.csv)。单开时间沿用 [ER1 的原版程序](../er1/timing.csv)，Q 及未发布的复合关断未登记原生时间。此处按已发布 R0 身份恢复的范围有 ALL、SIX、N1～N6。Q 沿用跨组逻辑对照。noN 表示完整模型关闭 N，lessN 表示六项关闭 N，按等长标识计费，未生成新原生身份。
