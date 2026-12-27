# N1-V5　56 张划分表的训练与实现对照数据

2026-12-27　重训练 Current。N1 仅编码树划分。LB_HIGH 32 帧、RA_HIGH 33 帧，QP 22、27、32、37。每片各分量独立积分，6∶1∶1，两片等权。固定路径整数重放与原生解码逐帧核验。主窗 BQMall、Johnny，LB 从 64 起，RA 分别从 256、64 起。50 个实验标识，21 和 30 参数相同。补充窗 LB 为 BasketballDrill、FourPeople，RA 为 RaceHorsesC、BlowingBubbles（D 类）。另列 16 个与原 M1 拟合重叠的对照点。无补点，无正式全帧。

[方法与脚本交接](../../../atg_e10_mixed/n1v5_method.md) · [结果与选择](../../../atg_e10_mixed/n1v5_results.md) · [历史清单](../partition.csv) · [N1-V4](../n1v4/README.md)

## 数据索引

输入与工程　[catalog](catalog.csv) · [models](models.csv) · [binaries](binaries.csv) · [release](release.csv) · [changes](changes.csv) · [bvi_sources](bvi_sources.csv) · [data](data.csv) · [capture](capture.csv) · [integrity](integrity.csv)

训练与寻址　[banks](banks.csv) · [steps](steps.csv) · [fields](fields.csv) · [uses](uses.csv) · [development](development.csv) · [development2](development2.csv) · [development3](development3.csv) · [weight_share](weight_share.csv) · [layout](layout.csv)

局部费用和共享　[stages](stages.csv) · [operations](operations.csv) · [shared](shared.csv) · [shared_detail](shared_detail.csv)

主窗　[display](display.csv) · [contrasts](contrasts.csv) · [summary](summary.csv) · [curves](curves.csv) · [points](points.csv) · [qp](qp.csv) · [qp_mean](qp_mean.csv) · [prior](prior.csv)

补充窗　[hold_catalog](hold_catalog.csv) · [hold_summary](hold_summary.csv) · [hold_curves](hold_curves.csv) · [hold_points](hold_points.csv) · [hold_qp](hold_qp.csv)

原 M1 拟合内　[extra_summary](extra_summary.csv) · [extra_curves](extra_curves.csv) · [extra_points](extra_points.csv) · [extra_qp](extra_qp.csv)

跨范围查询　[validation](validation.csv) · [combined](combined.csv) · [omit](omit.csv)

时间　[timing](timing.csv) · [clock_points](clock_points.csv) · [rounds](rounds.csv) · [jitter](jitter.csv) · [nearby](nearby.csv) · [paired](paired.csv)

一致性　[audit](audit.csv) · [audit31](audit31.csv) · [m1streams](m1streams.csv) · [native](native.csv) · [recon](recon.csv) · [reject](reject.csv)

## 主窗对 Current

| 版本 | 配置 | Y | U | V | 6∶1∶1 | 解码比 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Original 原组 3 单开 | LB | −0.7787% | −0.7702% | −0.7666% | −0.7761% | 103.31% |
| Original 原组 3 单开 | RA | −0.4087% | −0.4095% | −0.4064% | −0.4085% | 102.07% |
| 01 同权值专用实现 | LB | −0.7787% | −0.7702% | −0.7666% | −0.7761% | 102.23% |
| 01 同权值专用实现 | RA | −0.4087% | −0.4095% | −0.4064% | −0.4085% | 100.78% |
| R1 | LB | −0.7262% | −0.7181% | −0.7157% | −0.7239% | 102.62% |
| R1 | RA | −0.3769% | −0.3778% | −0.3746% | −0.3767% | 101.43% |
| Rich | LB | −0.7573% | −0.7487% | −0.7458% | −0.7548% | 102.18% |
| Rich | RA | −0.4282% | −0.4291% | −0.4257% | −0.4280% | 103.26% |
| FreshY | LB | −0.7752% | −0.7666% | −0.7640% | −0.7728% | 102.49% |
| FreshY | RA | −0.4084% | −0.4091% | −0.4066% | −0.4082% | 101.05% |
| 38P | LB | −0.7850% | −0.7761% | −0.7731% | −0.7824% | 101.05% |
| 38P | RA | −0.4289% | −0.4298% | −0.4267% | −0.4287% | 101.07% |
| 38C | LB | −0.7850% | −0.7761% | −0.7731% | −0.7824% | 102.57% |
| 38C | RA | −0.4289% | −0.4298% | −0.4267% | −0.4287% | 101.21% |
| 45P | LB | −0.7815% | −0.7727% | −0.7697% | −0.7789% | 102.01% |
| 45P | RA | −0.4336% | −0.4346% | −0.4310% | −0.4334% | 100.99% |
| 45C | LB | −0.7815% | −0.7727% | −0.7697% | −0.7789% | 102.25% |
| 45C | RA | −0.4336% | −0.4346% | −0.4310% | −0.4334% | 100.08% |

## 其他窗口对 Current

| 范围 | 版本 | 配置 | Y | U | V | 6∶1∶1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 补充 | M1 | LB | −0.8052% | −0.8009% | −0.7967% | −0.8036% |
| 旧版拟合内 | M1 | LB | −0.7064% | −0.7017% | −0.6952% | −0.7044% |
| 补充 | R1 | LB | −0.7867% | −0.7827% | −0.7784% | −0.7852% |
| 旧版拟合内 | R1 | LB | −0.6234% | −0.6188% | −0.6133% | −0.6215% |
| 补充 | CoverageY | LB | −0.8127% | −0.8085% | −0.8044% | −0.8111% |
| 旧版拟合内 | CoverageY | LB | −0.6147% | −0.6101% | −0.6056% | −0.6130% |
| 补充 | M1 | RA | −0.4728% | −0.4658% | −0.4596% | −0.4703% |
| 旧版拟合内 | M1 | RA | −0.6141% | −0.6103% | −0.6048% | −0.6125% |
| 补充 | R1 | RA | −0.4273% | −0.4205% | −0.4147% | −0.4248% |
| 旧版拟合内 | R1 | RA | −0.4768% | −0.4733% | −0.4691% | −0.4754% |
| 补充 | CoverageY | RA | −0.4644% | −0.4566% | −0.4499% | −0.4616% |
| 旧版拟合内 | CoverageY | RA | −0.4999% | −0.4962% | −0.4911% | −0.4983% |

## 如何查表

01、02、03 为原 M1 及 ER1 的两条固定结构复训对照。新编号仅标明本轮实现。模型 01 的码流还原为 0xDC01 时与 MA1-G3_A1 逐字节一致。Original 指原程序，M1 指等价的 01 专用重构。38P / 45P 与 38C / 45C 分别为普通与紧凑发布工程，38 与 45 为对象单独链接的研究程序。相同编号保留相同码流。

主窗 display 查各模式对 Current、M1、R1、V4 的结果。summary 收录全部直接比较。points 记录实测码量、去哈希计费、分量 PSNR、参考及目标摘要。prior 为复用 V4 数据。curves、qp、qp_mean 在这里保留所有对 Current、M1、R1、V4_427 以及 contrasts 列出的直接比较，所有组合明细保留在本地复算包。qp 的直接码率与单点替换 BD 分列，后者只替换目标 QP，其余点采用同一参考。

hold 为双方拟合区间外的补充样本，extra 为原 M1 拟合内的样本。validation 分三批列出。combined 只对主窗与补充窗按配置内四片等权。不同配置的片名不一致。extra 不并入 combined。两组补充试验不计时。

模型字段使用见 uses 和 banks，group 是用途分类。shared 统计后 26 张表同一位置至少由两类语法访问的比例。stages 正的局部 bit 表示从整数区间宽度计算得到的费用减少。它不含封装和终止。资源计算中的固定表含权值与映射，不含编译进代码的判断和动态标签图。

timing 为主窗的中位 CPU 秒数合计之比，vs_m1 指对原 MA1-G3_A1 的直接百分比。clock_points、rounds、nearby 及 paired 提供逐点、逐轮、相邻参考和共同轮次的核查。原始视频、码流、训练矩阵、可执行文件与工作簿均未上传。
