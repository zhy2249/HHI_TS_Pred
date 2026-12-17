# 实验结果明细

更新时间为 2026-12-16。仅数据登记，不含实验分析。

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

## 2026-12-17 · E9.1–2　参考图信息与有限条件表

[口径及逐点记录](atg_e9_20261217/part1/README.md)

## 2026-12-17 · E9.3　块尺度条件与跨语法计算分配

[口径及逐点记录](atg_e9_20261217/part2/README.md)

## 2026-12-17 · E9.4–8　多源预测与原生核验

[口径及逐点记录](atg_e9_20261217/part3/README.md)

## 2026-12-17 · E9.9　预测预算和载荷价格界

[口径及逐点记录](atg_e9_20261217/part4/README.md)

## 2026-12-17 · E9.10　按前缀选择参考图观测范围

[口径及逐点记录](atg_e9_20261217/part5/README.md)

## 2026-12-17 · E9.11–12　独立片名、主动信令与等价实现

[口径及逐点记录](atg_e9_20261217/part6/README.md)

## 2026-12-17 · E9.13　末位置几何与风险集校准

[口径及逐点记录](atg_e9_20261217/part7/README.md)

## 2026-12-17 · E9.14　联合校准与中心标签

[口径及逐点记录](atg_e9_20261217/part8/README.md)

## 2026-12-17 · E9.15　旁路位与符号关系

[口径及逐点记录](atg_e9_20261217/part9/README.md)

## 2026-12-17 · E9.16　共享预测误差和分批更新

[口径及逐点记录](atg_e9_20261217/part10/README.md)

## 2026-12-17 · E9.17　高密度区域的开销与收尾

[口径及逐点记录](atg_e9_20261217/part11/README.md)

## 2026-12-17 · E9.0

[模型身份及固定路径短窗明细](atg_e9_20261217/part0/README.md)。ft2、ftC 为离线写出，未做原生验证。

## 2026-12-16 · E85-ClassB-1 短窗

[身份与来源](atg_e85_classb_20261216/README.md) · [原方法](atg_e85_classb_20261216/points.csv) · [T 和 M](atg_e85_classb_20261216/cp3_points.csv) · [BQTerrace](atg_e85_classb_20261216/bqterrace.csv) · [CP3 计时](atg_e85_classb_20261216/time3/points.csv)。Class B 两片各三帧四点，另含第三片名一个 QP。实际编码和固定路径重写分别登记。

## 2026-12-16 · ATG-E8.5 固定决策的新码流

[来源与口径](atg_e85_20261216/README.md) · [原生三帧](atg_e85_20261216/main_points.csv) · [保留位置](atg_e85_20261216/hold_points.csv) · [长窗](atg_e85_20261216/history_points.csv) · [跨位置](atg_e85_20261216/transfer_points.csv) · [补充组](atg_e85_20261216/supplement_points.csv) · [程序和数据指纹](atg_e85_20261216/catalog.json)

LB_HIGH，三帧和 32 帧分别计价。每片名四个 QP。原生、固定路径重写与不同批次的额外归档单列。CP1 三组、CP2 两组同核计时共 1,000 条。没有正式全帧数据。

## 2026-12-16 · ATG-E8.4 关闭公共优化的等价解码

[来源与字段](atg_e84_20261216/README.md) · [三帧八点](atg_e84_20261216/main/points.csv) · [统一 32 帧八点](atg_e84_20261216/confirmation/all32/points.csv) · [原流重建](atg_e84_20261216/reconstruction.csv) · [事件等价](atg_e84_20261216/equivalence.csv) · [编码文件](atg_e84_20261216/encoder.csv)

## 2026-12-16 · ATG-E8.3 接触边的频率覆盖与跨语法预测

[来源与字段](atg_e83_20261216/README.md) · [主测原生 40 点](atg_e83_20261216/native_points.csv) · [逐序列](atg_e83_20261216/native_curves.csv) · [逐 QP 替换](atg_e83_20261216/native_qp.csv) · [历史 32 帧固定路径](atg_e83_20261216/history_points.csv) · [RA 单点](atg_e83_20261216/ra.csv) · [同核解码](atg_e83_20261216/time_main/summary.csv)

## 2026-12-15 · ATG-E8.2 解码耗时

[数据清单与字段](atg_e82_20261215/README.md) · [三帧主测](atg_e82_20261215/S2-short/summary.csv) · [32 帧补充](atg_e82_20261215/S2-long/summary.csv) · [重建](atg_e82_20261215/recon.csv)。固定原流，无新增 RD 点。

## 2026-12-15 · ATG-E8.1 独立短窗

[本轮明细](atg_e81_20261215/README.md) · [32 个原生点](atg_e81_20261215/native_points.csv) · [逐序列 BD-rate](atg_e81_20261215/native_curves.csv) · [单点替换](atg_e81_20261215/native_qp.csv)。固定路径与单点另列，未并入历史正式曲线。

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
