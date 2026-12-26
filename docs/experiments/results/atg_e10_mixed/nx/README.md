# NX-R1　独立重构结果与证据

2026-12-26　BQMall 与 Johnny，LB_HIGH 32 帧，RA_HIGH 33 帧，QP22/27/32/37，两片等权。重训练 Current。五项分别拟合，123 个非空组合、5 个公共对照及 2 个根标志对照。各 16 个候选点，2,080 点按固定路径整数重放与普通解码核验。无补点，无正式全帧。

[方法与掩码](../../../atg_e10_mixed/nx_method.md) · [分析](../../../atg_e10_mixed/nx_results.md) · [原模型对照](../ma1_cross/README.md)

## 各项全开对 Current

| 任务 | 配置 | 全开组合 | Y | U | V | 6∶1∶1 | 解码时间比 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| N6 | LB | FIAMP | −0.1746% | −0.1729% | −0.1721% | −0.1741% | 100.85% |
| N6 | RA | FIAMP | −0.0935% | −0.0937% | −0.0931% | −0.0935% | 100.79% |
| N4 | LB | FOCTP | −0.0949% | −0.0965% | −0.0971% | −0.0954% | 100.34% |
| N4 | RA | FOCTP | −0.1579% | −0.1579% | −0.1591% | −0.1580% | 100.19% |
| N2 | LB | SPMV | −0.1921% | −0.1919% | −0.1918% | −0.1920% | 100.21% |
| N2 | RA | SPMV | −0.0483% | −0.0481% | −0.0492% | −0.0484% | 99.76% |
| N5 | LB | SLPGA | −0.0129% | −0.0134% | −0.0141% | −0.0131% | 100.46% |
| N5 | RA | SLPGA | −0.0760% | −0.0759% | −0.0767% | −0.0761% | 100.17% |
| N3 | LB | SFCP | −0.0363% | −0.0364% | −0.0365% | −0.0363% | 99.01% |
| N3 | RA | SFCP | −0.0707% | −0.0709% | −0.0704% | −0.0707% | 101.49% |

## 索引

模型和身份　[catalog](catalog.csv) · [catalog_models](catalog_models.csv) · [models](models.csv) · [overview](overview.csv) · [programs](programs.csv) · [sources](sources.csv)

训练与执行　[training](training.csv) · [bvi_sources](bvi_sources.csv) · [fit_count](fit_count.csv) · [trace](trace.csv) · [audit](audit.csv) · [banks](banks.csv)

实际结果　[points](points.csv) · [curves](curves.csv) · [summary](summary.csv) · [qp](qp.csv) · [qp_mean](qp_mean.csv)

条件与对照　[effects](effects.csv) · [direct](direct.csv) · [direct_curves](direct_curves.csv) · [pairs](pairs.csv) · [symbols](symbols.csv) · [resources](resources.csv)

解码时间　[clock_summary](clock_summary.csv) · [clock_points](clock_points.csv) · [clock_rounds](clock_rounds.csv) · [clock_jitter](clock_jitter.csv) · [single_check](single_check.csv) · [single_times](single_times.csv)

重建与边界　[native](native.csv) · [recon](recon.csv) · [reject](reject.csv)

## 字段与口径

group 为 N 后的任务号，mask 为组内掩码。相同字母在不同任务的含义见方法文档。候选号 0 在各任务下是同一条原始记录，实验 SPS 为 0x7000 加 100×任务号再加掩码。单一解码程序按合法标识选取权值，宏 0 拒绝实验标识。overview 中 symbol 是宏值。实际输入身份按 catalog 的 case 关联。完整历史对照点位于 [MA1](../ma1/points.csv) 与 [三组合并任务](../ma1_cross/points.csv)。

points 计入对齐、防竞争和实验身份，排除校验 SEI。Y、U、V 为共同重建的 dB，码率为 kb/s。summary / curves 中 base 0 表示 Current，其他数字为重训子集。kind 为 add 时比较该分支加入前后。header_free 只去实验标识。qp 表中的 delta_pct 是实际单点变化，四个分量栏为只替换该 QP 的积分结果。direct 中 legacy 0 指公共条件 B，对旧组 1、2、3 的结果单列。symbols 的局部节省以正值为有利，不能替代 BD-rate。

时间比以 Current 的 100% 为基准，负编号 −1 为实验程序读取 Current，−2 为独立宏 0。rounds 是交替轮数，Current 每轮取三次，完整时间按各点中位数求和后相除。single_check 另列依据主计时选择的最慢点复核，不回填主表。
