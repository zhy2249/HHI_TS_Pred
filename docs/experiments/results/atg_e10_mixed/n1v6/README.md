# N1-V6　五项技术与参考标签图数据

2026-12-27　重训练 Current。N1-V5 38P 为技术参照。N1 仅编码树划分。LB_HIGH 32 帧、RA_HIGH 33 帧，QP 22、27、32、37。各片分量独立积分，6∶1∶1，两片等权。固定路径整数重放与原生解码逐帧核验。主窗 BQMall 和 Johnny，LB 从 64 起，RA 分别从 256、64 起。49 个版本 784 个实验流，另有 16 个 Current 点。补充 LB 为 BasketballDrill、FourPeople，RA 为 RaceHorsesC、BlowingBubbles（D 类），12 个模型加 5 个追加模型。无补点，无正式全帧。

[算法及交接单](../../../atg_e10_mixed/n1v6_method.md) · [分析与判断](../../../atg_e10_mixed/n1v6_results.md) · [前轮 38P](../n1v5/README.md)

## 数据索引

基准、构建及输入　[catalog](catalog.csv) · [hold_catalog](hold_catalog.csv) · [refstreams](refstreams.csv) · [models](models.csv) · [binaries](binaries.csv) · [release](release.csv) · [changes](changes.csv) · [bvi_sources](bvi_sources.csv) · [data](data.csv) · [inputs](inputs.csv)

训练与信息边界　[dictionary](dictionary.csv) · [shards](shards.csv) · [teacher](teacher.csv) · [development](development.csv) · [field_use](field_use.csv) · [banks](banks.csv)

图和计算资源　[maps](maps.csv) · [structure](structure.csv) · [work](work.csv) · [stages](stages.csv) · [hold_work](hold_work.csv) · [hold_stages](hold_stages.csv)

五项独立和消融　[display](display.csv) · [branches](branches.csv) · [margins](margins.csv) · [pairs](pairs.csv) · [effects](effects.csv) · [interaction](interaction.csv)

四种架构及位宽　[architecture](architecture.csv) · [architecture_qp](architecture_qp.csv) · [contrasts](contrasts.csv) · [combined](combined.csv) · [omit](omit.csv)

主窗各项结果　[summary](summary.csv) · [curves](curves.csv) · [points](points.csv) · [qp](qp.csv) · [qp_mean](qp_mean.csv)

补充窗与追加复核　[hold_display](hold_display.csv) · [hold_contrasts](hold_contrasts.csv) · [hold_summary](hold_summary.csv) · [hold_curves](hold_curves.csv) · [hold_points](hold_points.csv) · [hold_qp](hold_qp.csv) · [extra_summary](extra_summary.csv) · [extra_curves](extra_curves.csv) · [extra_points](extra_points.csv) · [extra_qp](extra_qp.csv)

解码计时　[timing](timing.csv) · [clock_points](clock_points.csv) · [rounds](rounds.csv) · [jitter](jitter.csv) · [nearby](nearby.csv) · [paired](paired.csv) · [sensitivity](sensitivity.csv)

重放与原生核验　[audit](audit.csv) · [hold_audit](hold_audit.csv) · [extra_audit](extra_audit.csv) · [native](native.csv) · [native_release](native_release.csv) · [recon](recon.csv) · [reject](reject.csv)

## 主窗对 Current

| 模式 | 组合 | 配置 | Y | U | V | 6∶1∶1 | 解码比 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 31 | SFRTH_8 | LB | −0.7850% | −0.7761% | −0.7731% | −0.7824% | 102.32% |
| 31 | SFRTH_8 | RA | −0.4289% | −0.4298% | −0.4267% | −0.4287% | 99.85% |
| 35 | SFRTH_4 | LB | −0.7744% | −0.7659% | −0.7631% | −0.7719% | 102.99% |
| 35 | SFRTH_4 | RA | −0.4204% | −0.4213% | −0.4183% | −0.4203% | 100.32% |
| 38 | SFRTH_2 | LB | −0.7444% | −0.7360% | −0.7334% | −0.7420% | 101.09% |
| 38 | SFRTH_2 | RA | −0.4075% | −0.4084% | −0.4052% | −0.4073% | 100.06% |
| 27 | SFTH | LB | −0.7184% | −0.7105% | −0.7079% | −0.7161% | 101.98% |
| 27 | SFTH | RA | −0.4016% | −0.4026% | −0.3994% | −0.4015% | 100.75% |
| 23 | SFRH_8 | LB | −0.4812% | −0.4771% | −0.4761% | −0.4800% | 100.96% |
| 23 | SFRH_8 | RA | −0.3712% | −0.3721% | −0.3693% | −0.3711% | 100.98% |
| 34 | SFRH_4 | LB | −0.4759% | −0.4713% | −0.4701% | −0.4746% | 100.33% |
| 34 | SFRH_4 | RA | −0.3458% | −0.3466% | −0.3442% | −0.3457% | 100.13% |
| 37 | SFRH_2 | LB | −0.4240% | −0.4205% | −0.4194% | −0.4230% | 100.52% |
| 37 | SFRH_2 | RA | −0.3301% | −0.3309% | −0.3279% | −0.3299% | 100.98% |
| 19 | SFH | LB | −0.3151% | −0.3131% | −0.3116% | −0.3144% | 101.18% |
| 19 | SFH | RA | −0.2769% | −0.2776% | −0.2749% | −0.2767% | 100.46% |
| 11 | SFT | LB | −0.7433% | −0.7349% | −0.7320% | −0.7409% | 101.45% |
| 11 | SFT | RA | −0.4104% | −0.4114% | −0.4081% | −0.4102% | 101.46% |

## 独立教师单开与删项对 Current

| 模式 | 组合 | 配置 | Y | U | V | 6∶1∶1 | 解码比 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 101 | I-S | LB | −0.2947% | −0.2925% | −0.2915% | −0.2940% | 100.31% |
| 101 | I-S | RA | −0.2398% | −0.2405% | −0.2378% | −0.2396% | 100.06% |
| 102 | I-F | LB | −0.1143% | −0.1142% | −0.1136% | −0.1142% | 99.99% |
| 102 | I-F | RA | −0.1090% | −0.1093% | −0.1084% | −0.1090% | 99.65% |
| 104 | I-R_8 | LB | −0.2843% | −0.2816% | −0.2819% | −0.2837% | 101.33% |
| 104 | I-R_8 | RA | −0.1579% | −0.1581% | −0.1574% | −0.1578% | 99.21% |
| 108 | I-T | LB | −0.5733% | −0.5659% | −0.5637% | −0.5712% | 100.74% |
| 108 | I-T | RA | −0.1864% | −0.1866% | −0.1865% | −0.1865% | 100.56% |
| 116 | I-H | LB | −0.0844% | −0.0832% | −0.0831% | −0.0841% | 99.18% |
| 116 | I-H | RA | −0.0527% | −0.0530% | −0.0524% | −0.0527% | 99.89% |
| 130 | I-FRTH_8 | LB | −0.7141% | −0.7058% | −0.7037% | −0.7118% | 101.95% |
| 130 | I-FRTH_8 | RA | −0.3304% | −0.3311% | −0.3291% | −0.3303% | 101.29% |
| 129 | I-SRTH_8 | LB | −0.7629% | −0.7535% | −0.7511% | −0.7603% | 101.50% |
| 129 | I-SRTH_8 | RA | −0.4040% | −0.4049% | −0.4021% | −0.4039% | 99.94% |
| 127 | I-SFTH | LB | −0.7462% | −0.7373% | −0.7343% | −0.7436% | 102.28% |
| 127 | I-SFTH | RA | −0.4035% | −0.4043% | −0.4014% | −0.4033% | 100.73% |
| 123 | I-SFRH_8 | LB | −0.4982% | −0.4931% | −0.4924% | −0.4969% | 101.34% |
| 123 | I-SFRH_8 | RA | −0.3792% | −0.3800% | −0.3772% | −0.3790% | 100.05% |
| 115 | I-SFRT_8 | LB | −0.7707% | −0.7619% | −0.7591% | −0.7682% | 100.97% |
| 115 | I-SFRT_8 | RA | −0.4291% | −0.4299% | −0.4267% | −0.4289% | 100.51% |
| 119 | I-SFH | LB | −0.3212% | −0.3186% | −0.3171% | −0.3204% | 100.74% |
| 119 | I-SFH | RA | −0.2744% | −0.2751% | −0.2725% | −0.2743% | 99.98% |

## 字段说明

S 为空间结构与划分路径，F 为邻残差及频带，R 为参考结构，T 为参考纹理与运动，H 为历史与原概率扩展。公共基点 B 表示只用当前上下文和原概率行。模型名中的数字后缀表示每格标签的位数，所有权值始终四位。I 前缀为独立教师。详见 models、dictionary、banks。

主窗 display 列出各版本对 Current 和指定背景的变化。summary 收录主窗全部直接比较。points 为主窗真实计费点和质量信息。curves、qp、qp_mean 在此保留所有对 Current、31、19、23、27 的直接比较与 contrasts、margins 所列步骤，其余配对明细在复算包。逐 QP 的 delta_pct 为原点码率变化，分量列及加权列只替换目标 QP，其余点使用所选参考。

branches 记录单开、删项与重新加入。margins 每个分支在另外四项各子集的增量，effects 为分摊。interaction 为两项联合后的百分点差分。architecture 单列 8、4、2 位四角对照，combined 和 omit 为拟合外四片及留一片敏感度。主窗和补充窗口具有不同序列构成。

hold 开头的表是补充窗。extra 复用相同窗口，并追加 11、115、119、123、127 五个版本，不能把其中重复的参考点当成新增内容。补充及追加不计时，不混入主窗统计。

timing 以独立 Current 为 100%，vs_v5 为相对 V5 普通版 38P。31 号使用相同权值并重新构建，同一标识成本。程序按每点固定核交替执行，先取点中位数，再按配置合计求比。clock_points、rounds、nearby、paired 分别列出逐点、逐轮、相邻参考和共同轮等口径。

maps 是实际存储布局与单元测试，payload 不含 40 B 的对象头。structure 为编译器核验的实际类型大小。stages、work 中正 bit 代表局部区间费用下降。固定模型、程序和图载荷分开。原始媒体、码流、训练权值、可执行文件、完整日志和工作簿未上传。
