from sixteen import *
def git(*args):return subprocess.check_output(['git','-C',m,*args]).decode().strip()
assert git('rev-parse','HEAD')=='472e7091b3f7e557d2e6c5c4a73683942a7c2a18'
assert git('branch','--show-current')=='codex/atg-e10-mixed'
assert not git('diff','--cached','--name-only')and not git('diff','--name-only')
target=docs/'atg_e10_mixed';z=directory/'sir_d6_16';name=target/'sir_d6_16.md';pending={}
def insert(f,token,text):
 v=f.read_text();i=v.rfind('\n',0,v.index(token))+1;pending[f]=v[:i]+text+'\n\n'+v[i:]
head,tail=(pub16/'SIR-D6-16.md').read_text().split('\n',1)

pending[name]=head+'\n\n[四点直接对照](../results/atg_e10_mixed/sir_d6_16/bd_summary.csv) · [结果索引](../results/atg_e10_mixed/sir_d6_16/README.md) · [Arc 原方案](sir_d6_15.md)\n'+tail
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
assert not any(f.exists()for f in pending)
insert(docs/'README.md','(atg_e10_mixed/sir_d6_15.md)','- 2026-12-30 · [SIR-D6-16　联合计价与基础分数合并](atg_e10_mixed/sir_d6_16.md) · [冻结复核与效率](results/atg_e10_mixed/sir_d6_16/README.md)')
insert(target/'README.md','(sir_d6_15.md)','2026-12-30 · [SIR-D6-16　Sum384 与 Sum512](sir_d6_16.md) · [四点结果](../results/atg_e10_mixed/sir_d6_16/bd_summary.csv)')
insert(docs/'results/README.md','(atg_e10_mixed/sir_d6_15/README.md)','- 2026-12-30 · [SIR-D6-16　联合模型与条件压缩的代价](atg_e10_mixed/sir_d6_16/README.md)')
insert(directory/'README.md','(sir_d6_15/README.md)','2026-12-30 · [SIR-D6-16　Sum384 与 Sum512 的固定决策验证](sir_d6_16/README.md)')
insert(docs/'TS_Predictor_Experiment_Log.md','## 2026-12-30 · SIR-D6-15','''## 2026-12-30 · SIR-D6-16 最终误差驱动的联合压缩

[研究报告](atg_e10_mixed/sir_d6_16.md) · [复核明细](results/atg_e10_mixed/sir_d6_16/README.md)。以 Arc 最终误差分配基础条件，合并对数几率并保留余数。Sum512 在 CTC 七片 LB 与四片 RA 上都改善。BVI 保留流没有显示同等增量。Sum384 固定存储降到 63,835 B，解码速度相对 Arc 的差距较小，单位资源收益与 RA 仍未达到整体目标。''')
def entry(label,cfg):
 r,=[x for x in tab16('bd_summary') if x['ref']=='Current'and x['label']==label and x['scope']==cfg]
 return ' / '.join(f"{float(r[k]):.5f}" for k in ['bd_y_pct','bd_u_pct','bd_v_pct','bd_611_pct']).replace('-','−')
insert(docs/'TS_Predictor_Results_Ledger.md','## 2026-12-30 · SIR-D6-15','''## 2026-12-30 · SIR-D6-16 冻结短窗

重训练 Current 参考，QP 22、27、32、37，固定决策整数重放与原生解码。复用五组 220 点，新增两组 88 点、2,848 帧，无补点。下表依次为 Y / U / V / 6∶1∶1 BD-rate，单位 %。

|候选|LB_HIGH 七片 32 帧|RA_HIGH 四片 C 33 帧|
|---|---|---|
'''+''.join('|'+k+'|'+entry(k,'LB7')+'|'+entry(k,'RAC')+'|\n'for k in ['Sum384','Sum512'])+'''
[程序](results/atg_e10_mixed/sir_d6_16/catalog.csv) · [逐点](results/atg_e10_mixed/sir_d6_16/ctc.csv) · [逐片](results/atg_e10_mixed/sir_d6_16/bd.csv) · [逐 QP 替换](results/atg_e10_mixed/sir_d6_16/qp.csv) · [六点原生时间](results/atg_e10_mixed/sir_d6_16/time_summary.csv)。D4 仅有同窗名义费用。BVI 未测 BD-rate，未测正式全帧及完整编码时间。''')
for f,v in pending.items():
 if f==name or f.parent==z:assert not re.search(r'(/home/|/mnt/|/tmp/|password|api[_-]?key|secret)',v,re.I),f
 for url in re.findall(r'\]\(([^)]+)\)',v):
  if url.startswith('https://'):continue
  if f==name or f.parent==z or 'sir_d6_16'in url:assert (f.parent/url).resolve().is_file()or (f.parent/url).resolve() in pending,url
for f,v in pending.items():f.parent.mkdir(exist_ok=True,parents=True);put(f,v)
put(work16/'allow',''.join(v+'\n'for v in sorted(str(f.relative_to(m))for f in pending)))
print('documents',len(pending))
