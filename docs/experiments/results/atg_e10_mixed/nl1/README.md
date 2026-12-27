# N 系列查表消融结果明细

[实验与结论](../../../atg_e10_mixed/nl1_results.md) · [统一编号](../../../atg_e10_mixed/n_experiment_numbers.md) · [旧五轮清单](../recent_ablations/README.md)

| 用途 | 数据及单位 |
|---|---|
| 身份 | [358 版选组模式](catalog.csv)、[685 版总索引](register.csv)、[主窗配置指纹](input_cases.csv)、[BVI-DVC 样本](training.csv) |
| 验收 | [六族选用总版](all_six.csv)、[前轮原版](historical_check.csv)、[新增五个总版](acceptance.csv)、[逐片检查](by_content.csv) |
| 分支与组合 | [单开及去一](branch.csv)、[条件增量](margins.csv)、[358 版汇总](overview.csv)、[预筛对照](iterations.csv) |
| 曲线 | [逐 QP 计费位、码率和 Y/U/V](points.csv)、[逐片主对照曲线](curves.csv)、[主配置分量](results.csv)、[有向比较](direct.csv) |
| 资源 | [计时汇总](timing.csv)、[计时逐点](clock_points.csv)、[每头拟合](heads.csv)、[查表次数](work.csv)、[各版模型](size.csv)、[组三同族原表](g3_model.csv) |
| 核验 | [整流复原和逆解](integer_audit.csv)、[原生短窗](native.csv)、[主线宏 0](off.csv)、[复算](validation.csv) |

NL1 使用模式码 100×任务号加局部编号，NL4 的任务号为 4。模式区间限各工程登记的合法值。局部 0 为公共基点，1～63 为六来源非空子集，各位值见 branch.csv 的来源单开顺序。63 是全开。71 起为冻结语法开关。所有语法段均打开时复用 63。N5 的第 3 级和第 4～7 级共用最后的预测头。

points 表以 id 与 case 为键。Current 的 16 条原始参考在两批间共用，五个同族 G3 参照另有 80 点，新增候选有 5,728 点。原始固定决策重放沿用相同重建 PSNR，rate 与 ref_rate 单位为 kbit/s。curves 和 direct 的 id 为候选，ref 与 base 分别定位直接参考。no_header 用于诊断扣除新增 SPS 信令的变化。BD-rate 和时间均按百分数存储。timing 用 batch_id 区分两批各自计时的 Current，空白表示未测。

读取 branch 表时，alone 表示单开对 Current，add 为完全版对去一，remove 为去一对完全版。margins 表在来源集合为空时以公共基点作参考，在语法集合为空时以 Current 作参考。汇总口径不得相加。每轮保留完全版与子实验的独立身份，固定模型为独立部署的逻辑表字节数。时间是实际通用程序 CPU 比，C/E 两片按片等权的码率结果与时间采用不同统计方式。

六族总表的 N1 由前五轮资料核对，N4 原始 V2 的 LB 回退留在 historical_check。NL4 的新 N4 与旧 FOC 不是同一输入字典。2026-12-27 本地核验，无正式全帧或服务器结果。
