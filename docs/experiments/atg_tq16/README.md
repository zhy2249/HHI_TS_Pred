# TQ16　由概率分布、量化格点与可恢复性重构 MTS

**结论为保留原 MTS，局部替代 RP 留作数学原型。** 九个历史留出窗口中，完整替代 F 的主估计为损失 0.452% 至 0.734%。RP 节省 0.035% 至 0.083%，指定情形节省 0.06057%，换用旧最终误差复核仅 0.00729%。四个 FourPeople 点复核均负。未证实整体 BD-rate 节省 0.20% 或整机额外时间不超过 2%。

本轮仅分析已有数值。主比较为原始重训练 Current 实际矩阵与新矩阵在同样的价格近似和有限 DQ 搜索下重新选字。完整的原编码模式竞争、真实符号费用、滤波和闭环传播均未测量。范围是同一旧方向表下的成对差界，不能解释为统计置信区间。

## 内容

- [01 结论](01_findings.md) · [02 工程核对](02_host.md) · [03 档案](03_archive.md) · [04 共同对象](04_theory.md)
- [05 边界统计与整轴基](05_graph.md) · [06 基更新](06_fit.md) · [07 计价](07_price.md) · [08 DQ](08_trellis.md)
- [09 恢复编号](09_receipt.md) · [10 有限表上界](10_bound.md) · [11 地址竞争](11_competition.md) · [12 冻结规则](12_rules.md)
- [13 编解码设计](13_steps.md) · [14 比较](14_results.md) · [15 逐点](15_stability.md) · [16 敏感性](16_pressure.md)
- [17 失败与对照](17_failures.md) · [18 实例](18_examples.md) · [19 实现代价](19_budget.md) · [20 证明](20_lean.md) · [21 决策](21_decision.md)
- [数据与复算索引](../results/atg_tq16/README.md) · [早期理论](../atg_tq1/01_foundations.md) · [共享信息条件](../atg_tq6/02_theory.md) · [TQ10](../atg_tq10/README.md) · [TQ13](../atg_tq13/README.md) · [TQ15](../atg_tq15/README.md)

## 脚本需求交接单

1. TQ16，延续 `codex/atg-tq7` 文档分支，前序 `6ac936d`。算法和读出见第 12、13 节。
2. 依次为完整替代 F、同一组无状态分配 F0、P1 与 R2 分项、局部合并 RP、P4R6 扩大范围。全部为独立数学程序，没有新增 HHI 宏、可执行编解码程序或启动标识。
3. 唯一正式参考为原重训练 Current 源码树 `6d0082bf83a83b4e286d80cffacb7cd1a6adaa93`。本轮主比较只用其已有历史残差、矩阵及相同费用规则的有限重选。
4. 21 个 LB_HIGH 32 帧和 5 个 RA_HIGH 33 帧历史窗口，QP、序列和起点见[输入](../results/atg_tq16/inputs.csv)。无新编码作业。
5. 解压 TQ16-materials.zip 后，在 TQ16 目录执行 `sh reproduce.sh`。需要 Python、NumPy、g++ 和 Lean。独立矩阵检查使用 `sh rp/check.sh`，不需要 HHI。
6. 核对 `tables.sha` 和 `frozen.sha`。均值和逐点数据见[结果说明](../results/atg_tq16/README.md)。不生成工作簿、原生码率、PSNR、BD-rate 或计时点，不补点。
7. 只允许数值复核，无真实编解码、码流回放、全帧、服务器或 DQ8 续跑任务。
