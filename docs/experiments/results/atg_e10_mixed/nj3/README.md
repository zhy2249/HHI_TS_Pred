# NJ3　N2～N6 共享权值与实际开销

[N01～N09 的 37 个子任务与历次对照](tasks/README.md)

[Q2 预测模式与 LFNST 的共享权值](q2/README.md)

[Q1 冻结权值与 386 去一对照](q1/README.md)

[补测 386 号组合](s386/README.md) · [同核计时](s386/timing.csv) · [直接对照](s386/direct.csv)。原始清单的空计时栏保留，新增独立批次。

[技术报告](../../../atg_e10_mixed/nj3_results.md) · [N 系列登记](register.csv) · [454 种模式](catalog.csv) · [541 项逻辑开关](switch.csv)

### 查询入口

- [主结果](summary.csv)按模式、窗口及配置列出分量、6∶1∶1 和对原表直接增量。[直接比较](direct.csv)与[逐片分量](curves.csv)用 trial 对 ref，负 BD-rate 表示节码。窗口细分及帧内周期见[输入](cases.csv)。
- [逐 QP 明细](points.csv)共 26,496 项。固定 Current 编码决策，保持 PSNR，整数算术重放，包括 SPS 标识。ref_bits 和 ref_rate 为同一行的 Current 码量与 kbps。Y、U、V 是两端共同的 PSNR。digest 为重放流指纹，source 对应 Current。matched 标出与旧存档核对的记录。[重放核验](proof.csv)。
- [跨片扩展](extended.csv)的 LBC、LBE、LB7、RAC 是去重后的历史窗口子集。主窗与扩展包含共同工作点。[定向比较](comparisons.csv)、[单项与末加](component.csv)、[五族增量](marginal.csv)和[按所有加入次序分摊](shares.csv)。shares 是去标识的对数码率，正值为节省。
- [物理开关](modes.csv)和[逻辑名称](links.csv)随工程提供。其 n、weight_B 限 N2～N6。含原 N1 和 Q 的总表数及总权值看 catalog。原 N1 和 M30 各为 56 表、1,792 B，Q 为 150 表、5,952 B。单独使用某个子任务时各自计算涉及的表，合并不重复计费。
- [训练清单](bvi.csv)、[开发结果](develop.csv)、[冻结选择](locked.csv)、[开发参数](dev_training.csv)、[正式重拟合](final_training.csv)、[权值结构](banks.csv)、[方向](directions.csv)、[真实命中](reach.csv)、[逐表](cells.csv)、[任务对](overlap.csv)、[逐事件访存](activity.csv)及[两例](examples.csv)。bvi 中 part 为零基，component 从 1 起。程序与输入哈希随对应清单记录。
- [机制诊断](diagnostics.csv)中的 locked 固定最终地址及方向重估权值，abs 去符号，sign 去倍率，gate 固定零掩码，one 轮流独占。只用于主、补窗额外离线重放。36 个物理对照、1,152 个[诊断点](diagpoints.csv)及[直接效应](factor.csv)。与冻结版分开。
- [计时批次](schedule.csv)、[原始秒数](cpu.csv)、[时间汇总](timing.csv)、[逐点](elapsed.csv)、[轮间波动](rounds.csv)和[当前基线抖动](jitter.csv)。轮 0 为预热，old 前缀为 ER1 原程序。opt 另批[秒数](cpu_opt.csv)、[汇总](timing_opt.csv)、[逐点](elapsed_opt.csv)、[轮间](rounds_opt.csv)。[合并规则](merged_fields.csv)与[文件指纹](equivalent.csv)。
- [原生编码](native.csv)、[解码检查](decode.csv)、[宏关闭检查](off.csv)、[重复拟合](repeat.csv)、[独立采集](collector_check.csv)、[解包重新构建](rebuild.csv)、[程序大小](binary.csv)、[源码文件](files.csv)、[变化](changes.csv)及[独立包校验](packages.csv)。原始视频、码流、模型源码、训练数据及程序未写入文档仓库。
