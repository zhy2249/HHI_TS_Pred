# 实验结果明细

更新时间：2026-12-01。仅数据登记，不含实验分析。

- [TQ18　Current、B0、D0 原生四点与重建检查](atg_tq18/README.md)

- [TQ17 原编号、单 TU 隐式传递与变换基选择](atg_tq17/README.md)

- [TQ16 显式 MTS 替代、地址竞争与候选算量](atg_tq16/README.md)

- [TQ15 旧入口价格、付费双中心与符号共享](atg_tq15/README.md)

- [TQ14 旧候选、支撑联合选择和价格界](atg_tq14/README.md)

- [TQ13 单 TU 路径状态、格点选择与候选费用](atg_tq13/README.md)

- [TQ12 固定概率的量化选择与符号恢复](atg_tq12/README.md)

- [TQ11 条件费用、联合符号及互换训练](atg_tq11/README.md)

- [TQ10 变换基、联合标签及有限库上界](atg_tq10/README.md)

- [TQ9 依赖量化的离线证据与原入口候选](atg_tq9/README.md)

- [TQ8 原路径费用、共同规则和新量化集合的离线核验](atg_tq8/README.md)

- [TQ7 原始分辨率与中心裁剪、固定路径与同核计时](atg_tq7/README.md)

- [SIR-A 共享状态的查询计数、对数损失和等效价格](atg_sir_shared/README.md)

- [TQ6-PD 已有码流诊断与方向选择价格](atg_tq6_pd/README.md)

- [TQ6 共享表示、原生短窗与条件曲线](atg_tq6/README.md)

- [TQ5 独立 F3 和 F5](atg_tq5_solo/README.md)

- [TQ5 短窗、原生闭环和计时](atg_tq5/README.md)

- [CabacModelTraining Z1 两折交叉验证数据](cabac_model_cv2/README.md)

- [CabacModelTraining Z1　固定查找表从零训练](cabac_model_zero/README.md)

- [CabacModelTraining 三组导出、回编和计时数据](cabac_model_training/README.md)

- [E10-M1 四点短窗和原版三个工作簿](atg_e10_mixed/README.md)

- [DQ8-R1，已核验 8 项，暂停](atg_dq8_closed/README.md)

- [DQ 路径保留诊断，六段影子复核](atg_dq_retention/README.md)

- [TQ4　P1 和 U1 原生三帧、局部归因与验证](atg_tq4/README.md)

- [TQ3-R2　局部价格、三帧原生和固定路径复核](atg_tq3/README.md)

- [TQ2-Z1　整数搜索、局部重建及原生两点](atg_tq2_search/README.md)

- [TQ2-D1　依赖量化理论与短窗记录](atg_tq2_dq/README.md)

- [TQ2-H8 固定路径、短窗原生核验及时间](atg_tq2/README.md)

- [ATG_TQ1　系数表示的结构统计和数学枚举，无新增 RD 点](atg_tq1_20261219/README.md)

- [J3-Add　组 3 纯加性模型、逐点与计时](atg_e10_additive_20261219/README.md)

- [E10 Light　32 帧 LB 曲线、原生短码流和计时复核](atg_e10_light_20261219/README.md)

[返回总结果台账](../TS_Predictor_Results_Ledger.md)

下列轮次和 CSV 使用修复前 Current。修复版 Current 的 20 组 LB CE 复测有[独立数值明细](bugfix20_lb_ce/README.md)，后续 CE/B/BCE 的逐点归档按日期列在[实验文档索引](../README.md#常用入口)。

每个实验按配置、序列列出 QP22/27/32/37 的总码率（kbps）、Y/U/V PSNR（dB），
并并列 Current 参考点；每条序列单独列出 Y/U/V BD-rate 及 6:1:1 加权 BD-rate（%）。
整体 BD-rate 使用完整实验四点曲线。QP分析每列只替换对应实验点，其余三个点使用Current。两者分开登记，QP列不可相加还原整体BD-rate；负数为节省，不先加权PSNR。

CSV 的空字段和 Markdown 的“—”均为缺失/不可计算，不是零。补点逐点标记且保留原工作簿定位。
各组的 incomplete 整体实验曲线不计算整体 BD-rate；组级可用子集均值明确标记，不冒充完整 CE/BCE。
若参考点状态不是 pass，保留其原始数值和状态，但对应序列不计算 BD-rate。
用户明确排除的结果标记 excluded_unreliable，原数值留存但不参与任何 BD-rate 或效果均值。
逐序列/类别 CSV 的 measured_points 为收到的数值点数，包含该类排除点；是否纳入以 status/scope_status 为准。
CSV 主来源按 catalog 精确指定文件，行号保留为 CSV!B行:E行；不会据此声称存在独立的工作簿 Reference 核对。
这里只核验表内数值、指定 Current Reference 和可用配套 CSV；不认证服务器宏、帧范围或解码 hash。

<!-- E10 index -->
<!-- E101 main -->
<!-- E11 begin -->
## 2026-12-18 · E11　信息表示与概率建模的协同选择

[E11 试验索引](atg_e11_20261218/README.md) · [直接增量与计时](atg_e11_20261218/time/marginal.csv) · [程序身份](atg_e11_20261218/verification/programs.csv)
<!-- E11 end -->

<!-- E104 begin -->
## E10.4　极简概率建模与编码决策一致性

[实验记录与核验资料](atg_e104_20261218/README.md)
<!-- E104 end -->

<!-- E103 begin -->
## E10.3　基础信息与低依赖 CABAC

[实验查询](atg_e103_20261218/README.md)
<!-- E103 end -->

<!-- E102 begin -->
## E10.2　统一概率引擎

[实验查询](atg_e102_20261218/README.md)
<!-- E102 end -->

## E10.1　非时域统一熵编码

[E10.1 实验查询](atg_e101_20261218/README.md)
<!-- E101 main -->

## ATG E10 · 统一视频熵编码

[E10 逐点、分量、曲线与计时](atg_e10_20261217/README.md)
<!-- E10 index -->

## 查询文件

- [逐 QP 数据 CSV](rd_points.csv)：含实验、配置、序列、QP、两组 RD 值、来源单元格和补点状态。
- [逐序列 BD-rate CSV](sequence_bdrate.csv)：含分量、加权 BD、实测/补点/缺失数量及积分区间。
- [类别汇总 CSV](group_summary.csv)：按序列等权，含有效序列数及完整/子集标记。
- [QP 分析 CSV](qp_bdrate.csv)：逐实验/配置/序列/QP的分量及6:1:1 BD-rate、状态、积分区间与来源。
- [QP 类别汇总 CSV](qp_group_summary.csv)：每个QP单独统计有效序列、集合与均值；缺点不补零。
- [来源与核验记录](sources.json)：源文件 SHA256、配套 CSV 核对及 VBA 数值交叉检查。

## 按实验轮次

| 轮次 | 方法数 | 实测点 | anchor 补点 | 缺失点 |
| --- | --- | --- | --- | --- |
| [FIXED](fixed.md) | 3 | 220 | 0 | 0 |
| [CONDITIONAL](conditional.md) | 5 | 130 | 9 | 1 |
| [R2](r2.md) | 4 | 112 | 0 | 0 |
| [R3](r3.md) | 4 | 232 | 3 | 1 |
| [R4](r4.md) | 6 | 168 | 0 | 0 |
| [R5](r5.md) | 2 | 56 | 0 | 0 |
| [R6](r6.md) | 7 | 216 | 0 | 0 |
| [R7](r7.md) | 2 | 56 | 0 | 0 |
| [R8](r8.md) | 24 | 670 | 2 | 0 |
| [R9](r9.md) | 13 | 384 | 0 | 0 |
| [R10](r10.md) | 6 | 186 | 2 | 0 |
| [R11](r11.md) | 8 | 243 | 0 | 1 |
| [R12](r12.md) | 12 | 439 | 0 | 37 |
| [R13](r13.md) | 2 | 92 | 0 | 4 |
| [R14](r14.md) | 15 | 412 | 0 | 8 |
| [R15](r15.md) | 4 | 112 | 0 | 0 |

QP分析当前登记：R3、R6、R13、R14、R15。其目标必须为可靠实测；历史anchor补点目标留空，原整体曲线的补点与完整性状态不变。
QP分析Markdown的空白数值栏与CSV空字段均表示不可计算，原因列保留；不代表0%。

## 维护与复现

在仓库根目录运行（只读源表，生成本目录派生文件）：

```bash
python3 scripts/ts_results_ledger.py
python3 scripts/ts_results_ledger.py --date 2026-12-01 --check
```

新增实验在脚本 catalog 中登记身份和源表路径；历史补点白名单不自动扩展。
实际数值出现后优先使用实际值。`--check` 只比对当前输入生成的内容与已登记文件，不写文件。
旧汇总的补点替换等变更保留在总结果台账中；源工作簿、CSV 和外部原稿不改写。
