from sixteen import *
a=(lab15/'publish15.py').read_text()
def change(z):
 return z.replace('from fifteen','from sixteen').replace('df7d941fba74c4a8999305f7ecfafe79fb641c7e','472e7091b3f7e557d2e6c5c4a73683942a7c2a18').replace('sir_d6_15','sir_d6_16').replace('SIR-D6-15','SIR-D6-16').replace('sir_d6_14','sir_d6_15').replace('SIR-D6-14','SIR-D6-15').replace('pub15','pub16').replace('tab15','tab16').replace('tb15','tb16').replace('work15','work16').replace('Arc384','Sum384').replace('Arc512','Sum512')
z=change(a[:a.index('pending[name]=')])
z+="""
pending[name]=head+'\\\\n\\\\n[四点直接对照](../results/atg_e10_mixed/sir_d6_16/bd_summary.csv) · [结果索引](../results/atg_e10_mixed/sir_d6_16/README.md) · [Arc 原方案](sir_d6_15.md)\\\\n'+tail
for key in 'catalog panel ctc match raw_rate bd bd_summary qp qp_summary time_points time_summary times negative memory value567 ep bvi_charges bvi_bits point_differences sensitivity stability fee_total fee_points fee_clips fee_qp capacity sections access access_points storage per_bank scopes prices gradient_score path_results_score force_score blend_score combined_score extended_score rounded_score trial_score decisions trial_points channel usage precheck'.split():
 pending[z/(key+'.csv')]=(tb16/(key+'.csv')).read_text()
pending[z/'README.md']='''# SIR-D6-16　联合计价和单次区间投影

[数学与算法](../../../atg_e10_mixed/sir_d6_16.md) · [身份](catalog.csv) · [窗口](panel.csv) · [重建核对](match.csv) · [负例](negative.csv) · [BVI 开发预检](precheck.csv)

## 同窗四点

- [汇总](bd_summary.csv) · [逐片](bd.csv) · [逐点码量和 PSNR](ctc.csv) · [单点](raw_rate.csv) · [逐点对各基线](point_differences.csv)。BD-rate 为负表示节省。每版分别直接积分。
- [单 QP 替换](qp_summary.csv) · [逐片替换](qp.csv) · [剔除一片](stability.csv)。每次只替换一个点，结果不可相加。
- [原生时间](time_summary.csv) · [6 个工作点](time_points.csv) · [6 程序轮换与预热](times.csv) · [波动](sensitivity.csv) · [整套存储](memory.csv) · [基础表](storage.csv) · [按族](per_bank.csv) · [程序分区](sections.csv) · [对 567 的单位资源效率](value567.csv)。
- [BVI 保留复核](bvi_charges.csv) · [逐点](bvi_bits.csv) · [对同规模 Arc 的直接增量](fee_total.csv) · [逐点增量](fee_points.csv) · [逐片](fee_clips.csv) · [QP](fee_qp.csv) · [同窗口 D4 等名义对照](capacity.csv)。正增量表示相对匹配 Arc 节省的比特数占 Current 码量的百分点。
- [实际激活](access.csv) · [逐点访问](access_points.csv) · [旁路](ep.csv) · [角色增量](channel.csv)。地址位数按实际表调用统计，不能外推为指令数。

## BVI 训练与开发

[激活统计](usage.csv) · [原概率的双重作用](scopes.csv) · [受影响方向](prices.csv) · [梯度](gradient_score.csv) · [资源代价](path_results_score.csv) · [压力对照](force_score.csv) · [折中](blend_score.csv) · [按族组合](combined_score.csv) · [配置无关的决策](decisions.csv) · [未扩展范围](rounded_score.csv) · [完整范围](extended_score.csv) · [冻结前整数载荷](trial_score.csv) · [逐点](trial_points.csv)

scopes 和 prices 中 loss 正数代表关闭后变差。target 为 −1 表示所有方向，为 0 至 8 表示 N01 至 N09。op 为 1、2、3 分别表示完全关闭、只留区间起点、只留条件作用。开发 trial 中 Sum384 对应 384 和 Z4_71，Sum512 对应 512 和 Z1_71。19 源拟合，4 源开发，6 源冻结后复核。CTC 只在冻结后复核，没有正式全帧和重新搜索编码实验。'''
"""
z=z.replace('\\\\n','\\n')
z+=change(a[a.index('assert not any(f.exists()'):a.index("insert(docs/'TS_Predictor_Experiment_Log.md'")]).replace('同一索引的读出、写回和校准','联合计价与基础分数合并').replace('联合表示、共享索引与实际成本','联合模型与条件压缩的代价')
z+="""insert(docs/'TS_Predictor_Experiment_Log.md','## 2026-12-30 · SIR-D6-15','''## 2026-12-30 · SIR-D6-16 最终误差驱动的联合压缩

[研究报告](atg_e10_mixed/sir_d6_16.md) · [复核明细](results/atg_e10_mixed/sir_d6_16/README.md)。以 Arc 最终误差分配基础条件，合并对数几率并保留余数。Sum512 在 CTC 七片 LB 与四片 RA 上都改善。BVI 保留流没有显示同等增量。Sum384 固定存储降到 63,835 B，解码速度相对 Arc 的差距较小，单位资源收益与 RA 仍未达到整体目标。''')
"""
z+=change(a[a.index('def entry('):])
put(lab16/'publish16.py',z)

