from nine import *
def git(*args):return subprocess.check_output(['git','-C',m,*args]).decode().strip()
assert git('rev-parse','HEAD')=='c6ad0ff3c1eedbee2f299e288885a875a725c720'
assert git('branch','--show-current')=='codex/atg-e10-mixed'
assert not git('diff','--cached','--name-only') and not git('diff','--name-only')
target=docs/'atg_e10_mixed';z=directory/'sir_d6_09';name=target/'sir_d6_09.md';pending={}
def insert(f,token,text):
 v=f.read_text();i=v.rfind('\n',0,v.index(token))+1;pending[f]=v[:i]+text+'\n\n'+v[i:]
head,tail=(pub9/'SIR-D6-09.md').read_text().split('\n',1)
pending[name]=head+'\n\n[直接四点](../results/atg_e10_mixed/sir_d6_09/bd_summary.csv) · [结果索引](../results/atg_e10_mixed/sir_d6_09/README.md) · [Proj4](sir_d6_08.md) · [与 567 比较](../results/atg_e10_mixed/sir_d6_09/value567.csv)\n'+tail
for key in 'catalog panel ctc match raw_rate bd bd_summary qp qp_summary time_points time_summary times negative memory value567 ep bvi_charges bvi_bits point_differences sensitivity stability traffic task_gain fee_total fee_points8 fee_clips fee_qp capacity8 depth books_score matched matched_score initial9 initial_dual final_score project_score joint9_score compression packed_score bounds effects isolated sections kernel9 kernel_points kernel_all kernel_scope'.split():
 pending[z/(key+'.csv')]=(tb9/(key+'.csv')).read_text()
pending[z/'README.md']='''# SIR-D6-09　Flow4 和 Flow8

[理论、推导及复算](../../../atg_e10_mixed/sir_d6_09.md) · [程序版本](catalog.csv) · [输入矩阵](panel.csv) · [重建校验](match.csv) · [身份负例](negative.csv)

## 短窗和同批资源比较

- [逐点比特、速率和参考 PSNR](ctc.csv) · [逐片](bd.csv) · [配置均值](bd_summary.csv) · [逐片替换](qp.csv) · [替换平均](qp_summary.csv) · [单点相对变化](raw_rate.csv) · [对不同基线的码量差](point_differences.csv) · [留一复算](stability.csv)。计费去除 SEI，保留身份。LB7 包含 LBC 和 LBE。RAC 限同名 C 类，32 和 33 帧分别比较。BD-rate 为负值有利。单点替换固定另三点，不能相加。
- [解码汇总](time_summary.csv) · [逐点](time_points.csv) · [原始轮次](times.csv) · [波动](sensitivity.csv) · [存储](memory.csv) · [实现分区](sections.csv) · [567 归一效率](value567.csv) · [访问](traffic.csv) · [旁路转入](ep.csv)。cycle 0 仅预热，使用进程 CPU 秒。归一效率分别按额外时间与完整固定存储计算，计时为各配置三个代表点。
- [分离的预测内核时间](kernel_all.csv) · [分配置](kernel_scope.csv) · [逐流中位数](kernel_points.csv) · [六轮次序](kernel9.csv)。8 条 BVI 开发流，direct 和 generic 为同一算法的展开及解释执行。所得时间不等于整机编解码时间。
- [费用层次](fee_total.csv) · [逐点](fee_points8.csv) · [逐片](fee_clips.csv) · [按 QP](fee_qp.csv) · [语法归因](task_gain.csv) · [历史同窗 D4 与 A4 名义对照](capacity8.csv)。whole 为相对 Current，其他文件增量相对 Proj4。CTC 原始计费比特不含 SEI。分支记录费用发生位置，没有拆开状态依赖。

## BVI-DVC 拟合与复核

- [历史复核流汇总](bvi_charges.csv) · [逐流码量](bvi_bits.csv) · [机制干预](effects.csv) · [干预逐点](isolated.csv)。固定分组为 19 个拟合、4 个开发、6 个历史复核片源。此前观察过旧 BVI 和 CTC 窗口。复核的 35 流按含 SEI 的原文件比特归一，正值有利。vs_independent 是两处使用与独立训练仅写入版在压紧前的比较，compressed 是偏置量化的影响，vs_ordinary 比较使用未来度量和普通等权的偏置量化。
- [路径灵敏度](depth.csv) · [初次聚类](books_score.csv) · [共用初值的估计](matched.csv) · [共用初值的费用](matched_score.csv)。horizon 取 −1 为等权，1 为下一完整路径，3 为全部未来。gain 表示引入拟合真值梯度的比例。体积为参数文件的写入部分。
- [更新训练](initial9.csv) · [两处共用训练](initial_dual.csv) · [六组实际行增量](final_score.csv) · [八组实际行增量](project_score.csv) · [写入表成本](compression.csv) · [写入压紧对照](joint9_score.csv) · [正式布局](packed_score.csv) · [整数上界](bounds.csv)。initial 为裸模型相对 567 的名义节省，score 为已接回完整状态后相对 Proj4 的开发名义节省。两版均使用 D16_6_6，Flow4 和 Flow8 对应 F40P4、F80P4。
'''
assert not any(f.exists()for f in pending)
insert(docs/'README.md','(atg_e10_mixed/sir_d6_08.md)','- 2026-12-29 · [SIR-D6-09　复用预测变化驱动下一次状态更新](atg_e10_mixed/sir_d6_09.md) · [复核与速度来源](results/atg_e10_mixed/sir_d6_09/README.md)')
insert(target/'README.md','(sir_d6_08.md)','2026-12-29 · [SIR-D6-09　Flow4 和 Flow8](sir_d6_09.md) · [直接四点](../results/atg_e10_mixed/sir_d6_09/bd_summary.csv)')
insert(docs/'results/README.md','(atg_e10_mixed/sir_d6_08/README.md)','- 2026-12-29 · [SIR-D6-09　预测状态与同实现对照](atg_e10_mixed/sir_d6_09/README.md)')
insert(directory/'README.md','(sir_d6_08/README.md)','2026-12-29 · [SIR-D6-09　预测变化的两处用途](sir_d6_09/README.md)')
insert(docs/'TS_Predictor_Experiment_Log.md','## 2026-12-29 · SIR-D6-08','''## 2026-12-29 · SIR-D6-09 预测变化与后继状态

[推导与结果](atg_e10_mixed/sir_d6_09.md) · [完整索引](results/atg_e10_mixed/sir_d6_09/README.md)。将已有标量预测用于当前读出与路径末端写入，形成对角与秩一耦合，按未来影响量化。两版相对 Proj4 在 11 条四点曲线上均改善。直接展开改善整体时间，但相同实现形式下新模型概率内核仍更慢，完整存储与单位额外时间收益尚未达到 567。LB 未达到 −3%。''')
def entry(label,cfg):
 r,=[x for x in tab9('bd_summary') if x['ref']=='Current'and x['label']==label and x['scope']==cfg]
 return ' / '.join(f"{float(r[k]):.5f}" for k in ['bd_y_pct','bd_u_pct','bd_v_pct','bd_611_pct']).replace('-','−')
insert(docs/'TS_Predictor_Results_Ledger.md','## 2026-12-29 · SIR-D6-08','''## 2026-12-29 · SIR-D6-09 冻结短窗

重训练 Current 参考，QP 22、27、32、37，固定决策整数重放与原生解码。五组 220 条历史记录，新增两组 88 条、2,848 帧，无补点。下表为 Y / U / V / 6∶1∶1 BD-rate，单位 %。

|候选|LB_HIGH 七片 32 帧|RA_HIGH 四片 C 33 帧|
|---|---|---|
'''+''.join('|'+k+'|'+entry(k,'LB7')+'|'+entry(k,'RAC')+'|\n'for k in ['Flow4','Flow8'])+'''
[程序](results/atg_e10_mixed/sir_d6_09/catalog.csv) · [逐点](results/atg_e10_mixed/sir_d6_09/ctc.csv) · [逐片](results/atg_e10_mixed/sir_d6_09/bd.csv) · [逐 QP 替换](results/atg_e10_mixed/sir_d6_09/qp.csv) · [原生时间](results/atg_e10_mixed/sir_d6_09/time_summary.csv)。D4 仅有同窗名义费用，BVI 样本未测 BD-rate，未测全编码器。''')
for f,v in pending.items():
 if f==name or f.parent==z:assert not re.search(r'(/home/|/mnt/|/tmp/|password|api[_-]?key|secret)',v,re.I),f
 for url in re.findall(r'\]\(([^)]+)\)',v):
  if url.startswith('https://'):continue
  if f==name or f.parent==z or 'sir_d6_09'in url:assert (f.parent/url).resolve().is_file() or (f.parent/url).resolve() in pending,url
for f,v in pending.items():f.parent.mkdir(exist_ok=True,parents=True);put(f,v)
put(work9/'allow',''.join(v+'\n'for v in sorted(str(f.relative_to(m))for f in pending)))
print('documents',len(pending))
