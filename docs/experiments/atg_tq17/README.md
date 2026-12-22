# TQ17　单个 TU 内隐式传递变换基选择信息

**结果建议保留原始重训练 Current，保留 B0、D0 数学原型继续研究。** 在 9 个历史留出窗口，完整 D0 的主等效节省为 0.20337%，其中相对相同条件换基的隐式传递净增量为 0.15001 个百分点。D0 旧最终误差复核为 0.11750%。26 个窗口等权 0.16910%，复核为 0.09761%。没有证实真实 BD-rate 节省 0.20% 或整机额外复杂度不超过 2%。

## 研究报告

- [01 结论](01_summary.md) · [02 样本](02_evidence.md) · [03 统一对象](03_unify.md) · [04 互补标签](04_parity.md)
- [05 唯一恢复](05_syntax.md) · [06 合成基](06_basis.md) · [07 代价判据](07_gap.md) · [08 独立分歧](08_pool.md)
- [09 搜索](09_search.md) · [10 前驱替换](10_repair.md) · [11 全排列](11_tables.md) · [12 增量归因](12_controls.md)
- [13 分组结果](13_data.md) · [14 逐点](14_points.md) · [15 帧型与 AI](15_intra.md) · [16 历史真价](16_price.md)
- [17 方向范围](17_uncertainty.md) · [18 换价复核](18_prices.md) · [19 复杂度](19_cost.md) · [20 编解码实例](20_examples.md)
- [21 形式与数值核验](21_checks.md) · [22 推荐](22_decision.md) · [逐点与复算表](../results/atg_tq17/README.md)
- [早期理论及适用条件](../atg_tq1/01_foundations.md) · [共享表示](../atg_tq6/02_theory.md) · [TQ12 传递](../atg_tq12/README.md) · [TQ16 变换](../atg_tq16/README.md)

## 脚本需求交接单

1. TQ17，延续 `codex/atg-tq7` 文档分支，前序 `185d6da`。第 5、6、20 节规定解码读出、矩阵和实例。
2. A 原规则、B0 仅隐式传递、Cg 仅条件换基、D0 统一选择。另列四态、单前驱及十六态比较。没有 HHI 运行宏、新码流或程序身份。
3. 原重训练 Current 源码树 `6d0082bf83a83b4e286d80cffacb7cd1a6adaa93`。旧档 L 用同一候选生成器成对计算。Q 固定原变换的真实旧入口价格单列，严禁与 L 相加。
4. 六个 LB 三帧旧点、21 个 LB_HIGH 32 帧和 5 个 RA_HIGH 33 帧旧窗口。输入、起点及 QP 见[数据索引](../results/atg_tq17/README.md)。AI_HIGH 仅静态配置与 I 帧诊断。
5. TQ17-materials.zip 解压后执行 `sh reproduce.sh`。需要 Lean、g++、Python、NumPy。独立原型用 `sh prototype/check.sh`。
6. 核对 44 张表、冻结指纹及形式证明。数值核计时单独留存，不作为整机增量，不更新任何实际码率、PSNR 或 BD-rate 点。
7. 只做上述数学复核。无新编码、解码、码流重放、服务器、全帧或 DQ8 续跑任务。
