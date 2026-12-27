# FD2 · R1 冻结权值拆分结果

[报告与交接](../../../atg_e10_mixed/fd2_results.md) · [211 个模式](all_catalog.csv) · [编码选择及身份](all_modes.csv) · [累计 859 个族内版本](register.csv)

## 数据范围

- [主窗](main_cases.csv) 与 [补窗](hold_cases.csv) 分别 16 条重训练 Current。LB_HIGH 32 帧，RA_HIGH 33 帧，QP22、27、32、37。主窗 BQMall、Johnny。补窗 LB 为 BasketballDrill、FourPeople，RA 为 RaceHorsesC、BlowingBubbles。主、补各配置两片分别等权。均为既有片段。没有补点。
- [三套冻结权值](frozen.csv) 及 [既有 ER1 参考点](../er1/points.csv)。首批 210 个版本，主窗 3,360 点，补窗 3,360 点。[首批配置](versions.csv) 和 [跨来源别名](routes.csv) 中 route 按文本解释，前 20 位按 N1～N6 的 4、3、3、3、4、3 项排列，最后一位是 Q。0 对应 Current，其余 1、2、3 对应 A、B、C。选路不按片或配置切换。
- [主窗逐点](points.csv) · [逐片](curves.csv) · [直接比较](direct.csv) · [补窗逐点](hold_detail.csv) · [逐片](hold_curves.csv) · [直接比较](hold_direct.csv)。以 id 或 trial、ref、cfg、seq 和 case 关联。bits 是计费比特，rate 是 kbit/s，ref_ 为重训练 Current。固定决策重放，候选和 Current 共用 Y/U/V PSNR。source、digest 是原始及候选流 SHA-256。按项目的 ts_results_ledger.sequence_result 先分量 PCHIP，再按 6∶1∶1 加权。wins 按比特更少的 QP 个数计。no_signal 为剔除实验身份信令的诊断值。百分数字段 1 表示 1%。
- [追加版本](x7_mode.csv) 在观察主窗和补窗后提出，单独登记 32 个点。参见 [逐点](x7_points.csv)、[逐片](x7_curves.csv)、[直接比较](x7_direct.csv)。window 中 main 与 hold 分别标记两套窗口。parent 对应 C 六项的码流指纹。所有性能结果均为短窗。
- [整族 18 项](tasks.csv) · [细项 60 个单开](subgroups.csv) · [单开和去一](parts.csv) · [672 个条件增量](margins.csv) · [来源选择](choices.csv) · [整族与细项跨片](fold.csv) · [交叉方案](mix.csv) · [X5 的六项去一](x5_effect.csv)。末加为开启版本直接对缺失该项的参考，drop 反向。fold 中 F、S 分别表示整族、细项，选型片和评价片互换。
- [事件对齐](aligned.csv) · [逐点逻辑读数](usage.csv) · [主窗查表](cost.csv) · [X7 查表](x7_cost.csv)。usage 的 atom 为 0 至 19，20 为 Q。权重按实际命中的表号去重，未包含索引、阈值、侧信息和代码。usage 的 changed 与 feedback 为原始来源记录，评估混合路由时按实际事件重新推进 W1。
- [主窗计时索引](cpu.csv) · [原分组 ER1 计时](../er1/clock_points.csv) · [统一构建联合版](time_clean.csv) · [逐点](elapsed_clean.csv) · [单开](time1.csv) · [逐点](elapsed1.csv) · [参考离散](variation.csv)。联合版第 1 轮包含 QP32 写出重建，主比较统一保留第 2～4 轮。[四轮原数](time0.csv) · [四轮逐点](elapsed0.csv) · [逐次联合版](cpu0.csv) · [逐次细项](cpu1.csv)。预热 round 为 0。扩展构建另列 [同程序复测](x7_time.csv)、[逐点](x7_elapsed.csv)、[逐次](x7_cpu.csv)。没有计时的版本留空。
- [首批前缀解码](prefix.csv) · [补窗解码](hold_check.csv) · [原生短验](native.csv) · [X7 补窗解码](x7_check.csv) · [X7 原生短验](x7_native.csv) · [基版宏 0 编译单元检查](off.csv)。原生编码仅 RaceHorsesC 128×128 QP37 的 LB 5 帧和 RA 41 帧。程序与码流用哈希标识。完整默认构建通过。无正式全帧测试。
- [首版变更](changes.csv) · [首版源码指纹](code.csv) · [新增模式变更](x7_changes.csv) · [扩展源码指纹](x7_code.csv) · [交付文件核验值](archives.csv)。仓库仅保存说明和派生数据。可独立构建代码和本地复算程序单独交付。
