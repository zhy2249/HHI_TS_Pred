from twentysix import *
def git(*args):return subprocess.check_output(['git','-C',m,*args],text=True).strip()
assert git('rev-parse','HEAD')=='8edfd202d952bba7df088091ed0b864ca5752109'
assert git('branch','--show-current')=='codex/atg-e10-mixed'
assert not git('diff','--cached','--name-only')and not git('diff','--name-only')
pending={};target=docs/'atg_e10_mixed'
z=directory/'sir_d6_26';name=target/'sir_d6_26.md'
def insert(f,token,text):
 v=f.read_text();i=v.rfind('\n',0,v.index(token))+1;pending[f]=v[:i]+text+'\n\n'+v[i:]
h,rest=(pub26/'SIR-D6-26.md').read_text().split('\n',1)
pending[name]=h+'\n\n[验证索引](../results/atg_e10_mixed/sir_d6_26/README.md) · [四点结果](../results/atg_e10_mixed/sir_d6_26/bd_summary.csv) · [软件计时](../results/atg_e10_mixed/sir_d6_26/time_summary.csv) · [上一轮](sir_d6_25.md)\n'+rest
for key in 'catalog cards checks packets panel ctc bd bd_summary qp qp_summary raw_rate time_points time_summary times drop unit stability memory negative frame_summary frame_points sections layout bvi_points bvi_summary example pre audit ranges fixed_summary scales sweep_summary plan distinguish merges rank dictionary palette pal_roll readout_roll interrupted'.split():
 pending[z/(key+'.csv')]=(tb26/(key+'.csv')).read_text()
pending[z/'README.md']='''# SIR-D6-26　共同整数刻度与双窗口字典

[研究报告](../../../atg_e10_mixed/sir_d6_26.md) · [版本识别](catalog.csv) · [四版紧凑布局](cards.csv) · [上一轮](../sir_d6_25/README.md)

## 冻结验证

- [窗口](panel.csv) · [码量与分量](ctc.csv) · [实际单点](raw_rate.csv) · [逐片](bd.csv) · [平均](bd_summary.csv) · [单点替换](qp.csv) · [单点替换汇总](qp_summary.csv) · [删片检查](stability.csv)。固定决策整数重写后原生解码，负 BD-rate 表示节省。
- [单流凭据](packets.csv) · [重建](checks.csv) · [错误信令](negative.csv) · [图像位置明细](frame_points.csv) · [图像位置汇总](frame_summary.csv)。旧参考 968 点，新增 176 点、5,696 帧次。位置表以正数表示相对 Joint24 的节省。
- [交替计时](times.csv) · [六点](time_points.csv) · [分配置](time_summary.csv) · [删轮](drop.csv) · [单位收益](unit.csv) · [未纳入计时](interrupted.csv)。Joint24 R2 用作计时和存储对照。中断的两个点均完整重测。
- [软件布局](layout.csv) · [模型依赖](memory.csv) · [程序段与指纹](sections.csv) · [通道边界](ranges.csv) · [算例](example.csv)。存储单位为 B。

## 构造依据

- [衰减特征](distinguish.csv) · [维度试验](rank.csv) · [按组投影](merges.csv) · [模型编号](plan.csv) · [顺序重放](sweep_summary.csv)。低秩读出与迭代历史的误差分开报告。
- [缩放](scales.csv) · [精度诊断](fixed_summary.csv) · [字节候选](dictionary.csv) · [字节重放](readout_roll.csv) · [整数值表](palette.csv) · [四位重放](pal_roll.csv)。开发资料正值为相对 Joint24 的损失百分点。普通索引和最终双窗口存储分列。
- [开发预检](pre.csv) · [紧凑与展开对照](audit.csv) · [历史留出复核](bvi_points.csv) · [留出均值](bvi_summary.csv)。BVI-DVC 按片源分区，留出表正值代表节省。CTC 不参与调参，未进行全帧、服务器任务或编码器计时。
'''
assert not any(f.exists()for f in pending)
insert(docs/'README.md','(atg_e10_mixed/sir_d6_25.md)','- 2026-12-30 · [SIR-D6-26　共享输入的字节累加与双窗口索引](atg_e10_mixed/sir_d6_26.md) · [实验与分量](results/atg_e10_mixed/sir_d6_26/README.md)')
insert(target/'README.md','(sir_d6_25.md)','2026-12-30 · [SIR-D6-26　共同整数刻度与双窗口](sir_d6_26.md) · [核验与资源](../results/atg_e10_mixed/sir_d6_26/README.md)')
insert(docs/'results/README.md','(atg_e10_mixed/sir_d6_25/README.md)','- 2026-12-30 · [SIR-D6-26　输入表示和状态维度](atg_e10_mixed/sir_d6_26/README.md)')
insert(directory/'README.md','(sir_d6_25/README.md)','2026-12-30 · [SIR-D6-26　Byte26、Wide26、Mid26、Slim26](sir_d6_26/README.md)')
def runtime(k):return float(next(r['time']for r in tab26('time_summary')if r['cfg']=='all'and r['label']==k))
insert(docs/'TS_Predictor_Experiment_Log.md','## 2026-12-30 · SIR-D6-25',f'''## 2026-12-30 · SIR-D6-26 共同刻度与双窗口字典

[算法与分析](atg_e10_mixed/sir_d6_26.md) · [分量、计时与消融](results/atg_e10_mixed/sir_d6_26/README.md)。按任务直接压缩全部历史会放大后续误差。新实现保留 16 个状态通道，先在共同刻度下作字节累加，再准确恢复整数和。Wide26 输入表从 6,400 B 降至 4,624 B，完整固定量 44,692 B。相对重训练 Current 的短窗 6∶1∶1 为 LB −3.03323%、RA −2.08877%。同批六点解码 Wide26 {runtime("Wide26"):.3f}%，Joint24 R2 {runtime("Joint24"):.3f}%，567 {runtime("567"):.3f}%。RA 和单位开销目标仍未达。未重新编码视频。''')
def entry(n,s):
 r,=[v for v in tab26('bd_summary')if (v['label'],v['ref'],v['scope'])==(n,'Current',s)]
 return ' / '.join(f"{float(r['bd_'+c+'_pct']):.5f}"for c in ('y','u','v','611')).replace('-','−')
insert(docs/'TS_Predictor_Results_Ledger.md','## 2026-12-30 · SIR-D6-25','''## 2026-12-30 · SIR-D6-26 冻结短窗

重训练 Current 参考，固定决策整数重放，QP 22、27、32、37。复用 968 个参考点，四版各 44 点，5,696 帧次全部完成原生解码一致性核验，无补点。单位为 %，按 Y / U / V / 6∶1∶1 列出。

|候选|LB_HIGH 七片 32 帧|RA_HIGH 四片 C 33 帧|
|---|---|---|
'''+''.join('|'+k+'|'+entry(k,'LB7')+'|'+entry(k,'RAC')+'|\n'for k in ('Byte26','Wide26','Mid26','Slim26'))+'''
[版本](results/atg_e10_mixed/sir_d6_26/catalog.csv) · [逐点](results/atg_e10_mixed/sir_d6_26/ctc.csv) · [逐片](results/atg_e10_mixed/sir_d6_26/bd.csv) · [逐 QP](results/atg_e10_mixed/sir_d6_26/qp.csv) · [校验](results/atg_e10_mixed/sir_d6_26/checks.csv)''')
for f,v in pending.items():
 if f==name or f.parent==z:assert not re.search(r'(/home/|/mnt/|/tmp/|password|api[_-]?key|secret)',v,re.I),f
 for url in re.findall(r'\]\(([^)]+)\)',v):
  if url.startswith('https://'):continue
  if f==name or f.parent==z or 'sir_d6_26'in url:assert (f.parent/url).resolve().is_file()or (f.parent/url).resolve() in pending,url
for f,v in pending.items():f.parent.mkdir(exist_ok=True,parents=True);put(f,v)
put(work26/'allow',''.join(v+'\n'for v in sorted(str(f.relative_to(m))for f in pending)))
print('documents',len(pending))
