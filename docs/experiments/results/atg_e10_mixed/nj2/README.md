# NJ2　N1 固定 56 表预算的多任务权值训练

[技术报告](../../../atg_e10_mixed/nj2_results.md) · [关键方案](key.csv) · [350 个实际开关](catalog.csv) · [N 系列编号](register.csv)

## 读取范围

- [模式](modes.csv)、[逻辑名称与共享](links.csv)。R 是原组三 R1 的完整 N1，H 为上一轮高收益候选，Pr 为上一轮均衡方案。M30 和 M34 的完整 N1 分别为 6 与 8。minus1 只开后三项。Signed 与 M30 复用相同物理版本。实验身份以 NJ2-modes.csv 为准。宏值不能当作不同工程通用的编号。
- [48 点清单](cases.csv) · [16,800 条逐点重放](points.csv) · [逐序列曲线](curves.csv) · [直接积分比较](direct.csv) · [对原版及整体摘要](summary.csv) · [独开、末加及替换](attribution.csv)。主、补、追加窗口分别评价。LB_HIGH 32 帧，RA_HIGH 33 帧。每片 QP 22、27、32、37，分量按 ts_results_ledger.sequence_result 的 PCHIP，6∶1∶1 后在每个片组等权。没做全帧、没用外推点。源流和候选共用 Y/U/V PSNR。ref_rate 与 rate 以 kbit/s 计。signed 百分数 1 表示 1%。增量以指定参考重算。Shapley 归因为对 Current 的 BD-rate 数值差按顺序分配，单位百分点。
- [扩展复核点位](later_cases.csv) · [逐点](later_points.csv) · [分片](later_curves.csv) · [分组汇总](later_summary.csv) · [地址核对](later_proof.csv) · [普通解码](later_decodes.csv)。冻结后再复用 LB 的三片与 RA 的 BQSquare。LB7 对 C/E 七片各取一段，RAC 对 RA 四条 C 类片各取一段，newLB 和 newD 只看后验复核点。分组有重叠，不作独立重复。末尾 D 片单列。
- [R1 地址函数](fields.csv) · [BVI 来源及分组](bvi.csv) · [候选设计](design.csv) · [约束比较](budgets.csv) · [开发前沿](frontier.csv) · [首轮筛选](pilot_dev.csv) · [复核筛选](second_dev.csv)。开发名义费用单位为每百万 N1 事件的估计比特变化，不直接当作实测 BD-rate。6 个 BVI 开发源用于预算选择，最终 29 源一同重拟合。实际评价片源独立于 BVI。
- [初筛记录](dev_training.csv) · [地址候选](proposal_training.csv) · [复核](second_training.csv) · [定点重拟合](final_training.csv) · [字典与指纹](dictionaries.csv) · [系数和共享任务](trained_tables.csv) · [复现文件哈希](repeat.csv) · [采集重建](collector_check.csv)。K06 为 M30 共享字典，K10 为 M34。q、hv、bt 分别对应后三项。模型只另行交付，不提交原始权值。
- [实际物理表归属](membership.csv) · [表数和权值量](resources.csv) · [各任务读取](activity.csv) · [同单元共享](support.csv)。active 分母仅计选中语法事件，regular 分母为所有常规事件。R 原模型在回放器中使用缓存概率行，计数按同一原版 30/26 张实际路径恢复，逐点回查 NJ1。未将所有程序驻留表合算为单模型的开销。
- [固定支撑对照定义](factor_spec.csv) · [权值重估](factor_training.csv) · [分析用编号](factor_modes.csv) · [逐点](factor_points.csv) · [分片](factor_curves.csv) · [直接比较](factor_direct.csv)。固定同一开关集合，控制幅度和方向。这些编号只用于离线重放。
- [CPU 汇总](timing.csv) · [逐点](elapsed.csv) · [逐轮](rounds.csv) · [参考波动](jitter.csv) · [进程记录](cpu.csv)。main 六轮，joint、rear、single 和 integration 两轮。round 0 为预热。逐点中位数后求和作比。同一条原 R 流在 ER1、FD2 和 NJ2 的运行标识不同，数据按程序摘要分别登记。额外窗口未计时。
- [事件输入](capture.csv) · [整数逆校验](replay.csv) · [2,160 份原版身份](identity.csv) · [原生编码小样](native.csv) · [普通解码](decode.csv) · [代码变化](changes.csv) · [构建指纹](files.csv) · [宏 0 语法检查](off.csv) · [交付压缩包摘要](packages.csv)。表内均为派生记录。项目源码、输入视频、原始轨迹、程序与模型不在本目录。
