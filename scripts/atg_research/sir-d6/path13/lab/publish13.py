from thirteen import *
def git(*args):return subprocess.check_output(['git','-C',m,*args]).decode().strip()
assert git('rev-parse','HEAD')=='f95b83153b8a6fd6679d65a521d66d9ac6491d50'
assert git('branch','--show-current')=='codex/atg-e10-mixed'
assert not git('diff','--cached','--name-only') and not git('diff','--name-only')
target=docs/'atg_e10_mixed';z=directory/'sir_d6_13';name=target/'sir_d6_13.md';pending={}
def insert(f,token,text):
 v=f.read_text();i=v.rfind('\n',0,v.index(token))+1;pending[f]=v[:i]+text+'\n\n'+v[i:]
head,tail=(pub13/'SIR-D6-13.md').read_text().split('\n',1)
pending[name]=head+'\n\n[直接四点](../results/atg_e10_mixed/sir_d6_13/bd_summary.csv) · [结果索引](../results/atg_e10_mixed/sir_d6_13/README.md) · [Axis8](sir_d6_12.md) · [与 567 比较](../results/atg_e10_mixed/sir_d6_13/value567.csv)\n'+tail
for key in 'catalog panel ctc match raw_rate bd bd_summary qp qp_summary time_points time_summary times negative memory value567 ep bvi_charges bvi_bits point_differences sensitivity stability traffic fee_total fee_points fee_clips fee_qp capacity sections load channel phase test_score private columns lloyd bound_summary bound_clips'.split():
 pending[z/(key+'.csv')]=(tb13/(key+'.csv')).read_text()
pending[z/'README.md']='''# SIR-D6-13　按条件码长共享上下文读出

[数学、算法和实验](../../../atg_e10_mixed/sir_d6_13.md) · [冻结版本](catalog.csv) · [参考窗口](panel.csv) · [复核](match.csv) · [错用身份](negative.csv)

## 独立四点与成本

- [短窗汇总](bd_summary.csv) · [逐片曲线](bd.csv) · [逐点码量与 PSNR](ctc.csv) · [单点](raw_rate.csv) · [对各参考逐点差异](point_differences.csv)。直接积分，负 BD-rate 表示节码。
- [单 QP 替换汇总](qp_summary.csv) · [逐片逐 QP 替换](qp.csv) · [去片敏感性](stability.csv)。一次只换一个点，行间不可相加。
- [原生解码](time_summary.csv) · [六个工作点](time_points.csv) · [原始记录](times.csv) · [计时敏感性](sensitivity.csv) · [内存](memory.csv) · [编译布局](sections.csv) · [对 567 的单位资源收益](value567.csv)。
- [BVI 复核](bvi_charges.csv) · [35 条流](bvi_bits.csv) · [名义增量与实际单点](fee_total.csv) · [逐片](fee_clips.csv) · [逐点](fee_points.csv) · [QP](fee_qp.csv) · [名义能力](capacity.csv)。
- [访问](load.csv) · [逐点覆盖](traffic.csv) · [各角色名义增量](channel.csv) · [旁路转入核验](ep.csv)。增量按相对 Axis8 多省的码量除以 Current 码量，正值有利。

## 训练与开发

[BVI 任务共享](phase.csv) · [单独编号或缩放](private.csv) · [八个读出方向](columns.csv) · [按二次型共享](lloyd.csv) · [整数对照](test_score.csv) · [紧凑实现](bound_summary.csv) · [分片开发结果](bound_clips.csv)

拟合 19 源，开发 4 源。PrismS 对应 id 3，PrismH 对应 id 13。冻结后复核 6 源 BVI 和已有 CTC 44 点。早期方案有历史暴露，不据此证明未见数据上的稳定收益。'''
assert not any(f.exists()for f in pending)
insert(docs/'README.md','(atg_e10_mixed/sir_d6_12.md)','- 2026-12-29 · [SIR-D6-13　码长加权的上下文共享](atg_e10_mixed/sir_d6_13.md) · [四点、同核复核与消融](results/atg_e10_mixed/sir_d6_13/README.md)')
insert(target/'README.md','(sir_d6_12.md)','2026-12-29 · [SIR-D6-13　PrismS 和 PrismH](sir_d6_13.md) · [直接四点](../results/atg_e10_mixed/sir_d6_13/bd_summary.csv)')
insert(docs/'results/README.md','(atg_e10_mixed/sir_d6_12/README.md)','- 2026-12-29 · [SIR-D6-13　静态版与单时钟版的改进和开销](atg_e10_mixed/sir_d6_13/README.md)')
insert(directory/'README.md','(sir_d6_12/README.md)','2026-12-29 · [SIR-D6-13　冻结模型和工程性价比](sir_d6_13/README.md)')
insert(docs/'TS_Predictor_Experiment_Log.md','## 2026-12-29 · SIR-D6-12','''## 2026-12-29 · SIR-D6-13 上下文读出共享与效率约束

[理论与实际短窗](atg_e10_mixed/sir_d6_13.md) · [结果索引](results/atg_e10_mixed/sir_d6_13/README.md)。用真实路径二阶代价合并上下文读出。PrismS 和 PrismH 分别对 Axis8 重新积分，LB 七片全部改善。两版 LB 均首次达到 −3%，RA 未到，单位额外时间与单位固定存储的收益仍低于 567。进入结构优化阶段。''')
def entry(label,cfg):
 r,=[x for x in tab13('bd_summary') if x['ref']=='Current'and x['label']==label and x['scope']==cfg]
 return ' / '.join(f"{float(r[k]):.5f}" for k in ['bd_y_pct','bd_u_pct','bd_v_pct','bd_611_pct']).replace('-','−')
insert(docs/'TS_Predictor_Results_Ledger.md','## 2026-12-29 · SIR-D6-12','''## 2026-12-29 · SIR-D6-13 冻结短窗

重训练 Current 参考，QP 22、27、32、37，固定决策整数重放与原生解码。五组 220 条历史记录，新增两组 88 条、2,848 帧，无补点。下表为 Y / U / V / 6∶1∶1 BD-rate，单位 %。

|候选|LB_HIGH 七片 32 帧|RA_HIGH 四片 C 33 帧|
|---|---|---|
'''+''.join('|'+k+'|'+entry(k,'LB7')+'|'+entry(k,'RAC')+'|\n'for k in ['PrismS','PrismH'])+'''
[程序](results/atg_e10_mixed/sir_d6_13/catalog.csv) · [逐点](results/atg_e10_mixed/sir_d6_13/ctc.csv) · [逐片](results/atg_e10_mixed/sir_d6_13/bd.csv) · [逐 QP 替换](results/atg_e10_mixed/sir_d6_13/qp.csv) · [原生时间](results/atg_e10_mixed/sir_d6_13/time_summary.csv)。D4 仅有同窗名义费用，BVI 样本未测 BD-rate，未测全编码器。''')
for f,v in pending.items():
 if f==name or f.parent==z:assert not re.search(r'(/home/|/mnt/|/tmp/|password|api[_-]?key|secret)',v,re.I),f
 for url in re.findall(r'\]\(([^)]+)\)',v):
  if url.startswith('https://'):continue
  if f==name or f.parent==z or 'sir_d6_13'in url:assert (f.parent/url).resolve().is_file() or (f.parent/url).resolve() in pending,url
for f,v in pending.items():f.parent.mkdir(exist_ok=True,parents=True);put(f,v)
put(work13/'allow',''.join(v+'\n'for v in sorted(str(f.relative_to(m))for f in pending)))
print('documents',len(pending))
