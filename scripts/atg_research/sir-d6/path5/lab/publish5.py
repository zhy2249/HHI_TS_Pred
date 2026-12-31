from five import *
def git(*args):return subprocess.check_output(['git','-C',m,*args]).decode().strip()
assert git('rev-parse','HEAD')=='c7cc9381fb3693bd75cb3bba83ff4d716ef1017f'
assert git('branch','--show-current')=='codex/atg-e10-mixed'
assert not git('diff','--cached','--name-only') and not git('diff','--name-only')
target=docs/'atg_e10_mixed';z=directory/'sir_d6_05';name=target/'sir_d6_05.md';addendum=target/'sir_d6_05_context.md';pending={}
def insert(f,token,text):
 v=f.read_text();i=v.rfind('\n',0,v.index(token))+1;pending[f]=v[:i]+text+'\n\n'+v[i:]
head,tail=(dist/'SIR-D6-05.md').read_text().split('\n',1)
pending[name]=head+'\n\n[四点汇总](../results/atg_e10_mixed/sir_d6_05/bd_summary.csv) · [方法与复核](../results/atg_e10_mixed/sir_d6_05/README.md) · [原上下文更新附记](sir_d6_05_context.md) · [上轮 P128](sir_d6_04.md)\n'+tail
head,tail=(dist/'SIR-D6-05-context.md').read_text().split('\n',1)
pending[addendum]=head+'\n\n[冻结主方案](sir_d6_05.md) · [八点逐项费用](../results/atg_e10_mixed/sir_d6_05/context_points.csv) · [按语法归因](../results/atg_e10_mixed/sir_d6_05/context_by_task.csv)\n'+tail
for key in 'panel ctc match raw_rate bd bd_summary qp qp_summary time_points time_summary times negative memory ep bvi_charges bvi_bits point_differences traffic sensitivity role_share bounds diagnostic projections selection stability cash credit_units credit_tasks credit_clips ctc_scope ab_points ab_roll context_sources context_points context_summary context_by_task restored'.split():
 pending[z/(key+'.csv')]=(tb/(key+'.csv')).read_text()
weights={r['label']:r['fp']for r in take('memory')};weights['A4']=sha(d5/'models/BV_A4.net')
records=[]
for label,rows in by(take('ctc'),lambda v:v['label']).items():
 assert len(rows)==44 and len(set(r['decoder']for r in rows))==1
 records.append(dict(experiment='SIR-D6-05-R1',label=label,identifier=rows[0]['identity'],model=weights.get(label,'host'),reader=rows[0]['decoder'],points=len(rows),frames=sum(int(r['checked'])for r in rows),anchor='Current',kind='frozen replay + native decode'if label in ('C8','C4')else 'prior verified records',scope='LB7 32f / RA C 33f',qp='22 27 32 37',scheme=sha(dist/'frozen.json')))
export('entries',records);pending[z/'catalog.csv']=(tb/'entries.csv').read_text()
pending[z/'README.md']='''# SIR-D6-05　C8 和 C4 节点共享

[算法、公式与使用边界](../../../atg_e10_mixed/sir_d6_05.md) · [上下文更新附记](../../../atg_e10_mixed/sir_d6_05_context.md) · [上一阶段](../sir_d6_04/README.md)

## CTC 冻结结果

- [实验编号及身份](catalog.csv) · [起点与参数](panel.csv) · [逐点实际码量和分量](ctc.csv) · [原始及新增哈希摘要](match.csv) · [逐点比特差](point_differences.csv) · [名义与实际](raw_rate.csv)。历史五组沿用原先的实体文件及解码记录。Current、567、P128 再次逐字节复现。新增 88 条候选流，独立解码验证通过。去除 SEI，保留信令，沿用相同重建的 Current 分量 PSNR。
- [逐片四点 BD-rate](bd.csv) · [各组等权平均](bd_summary.csv) · [逐片与 QP 替换](qp.csv) · [分 QP 汇总](qp_summary.csv) · [留一片源复算](stability.csv)。LB7 分为 LBC 和 LBE，RAC 仅为同名四片 C。CTC 负值有利。单点替换保留三点参考，不能相加还原整体。
- [解码时间](time_summary.csv) · [逐点时间](time_points.csv) · [逐轮 CPU 和墙钟](times.csv) · [敏感性](sensitivity.csv) · [存储](memory.csv) · [整数上界](bounds.csv) · [标识负例](negative.csv)。同一测试点固定逻辑核，先预热再五轮平衡轮换，逐点 CPU 时间中位数之比等权。A4 和 L128 本次仅引用历史值。
- [分支](credit_units.csv) · [37 个常规任务与旁路](credit_tasks.csv) · [逐片分支](credit_clips.csv) · [名义、区间和实际](cash.csv) · [原旁路转入数](ep.csv) · [有事件节点的访问次数](ctc_scope.csv)。本组归因以原实测 Current 比特为分母，正值有利。base 为 567 对 Current，prev 为 P128 对 567，gain、light 为 C8、C4 对 P128，initial 和 later 为 C8 首帧及后续，integer 为区间费用。归因沿用相同的完整历史，不能看作单独启用收益。

## BVI-DVC 范围

- [35 条历史复核流的整数费用](bvi_charges.csv) · [逐流](bvi_bits.csv) · [四种状态干预](ab_roll.csv) · [干预逐点](ab_points.csv) · [名义消融与归因](role_share.csv)。以原文件含 SEI 比特为分母，正值表示节省。四种干预使用冻结 C8 的相同权值，单独开关结构侧和读出侧的节点注入，joint 扣掉两种用途的单项效应。
- [选型候选](selection.csv) · [节点低维投影](projections.csv) · [符号、幅值、预测频谱诊断](diagnostic.csv) · [读取次数](traffic.csv) · [补录日志](restored.csv)。train、select、check 分别为 19、4、6 片源，复核片源有历史暴露。V 为统一入口，H 为按事件类型改变用途。H 的 mode 第一位是结构编号，后缀 3 表示节点按 3/4 使用，后缀 4 为全量。C8 和 C4 对应 H2、3/4，两种精度的正式结果以 role_share.csv 中的“完整”记录为准。power 依赖预测块，仅做时序上不可直接部署的诊断。
- [上下文反馈的 8 条输入](context_sources.csv) · [名义汇总](context_summary.csv) · [逐流](context_points.csv) · [按任务](context_by_task.csv)。仅使用四个 BVI 选型源，真实解码继续按原规则运行，在独立的影子分支中比较原行、567 和 C8 的更新。各预报位置的变化不能相加，未计入主表，也不属于 BD-rate。
'''
assert not any(f.exists()for f in pending)
insert(docs/'README.md','(atg_e10_mixed/sir_d6_04.md)','- 2026-12-29 · [SIR-D6-05　节点读出与状态更新](atg_e10_mixed/sir_d6_05.md) · [上下文反馈初筛](atg_e10_mixed/sir_d6_05_context.md) · [结果表](results/atg_e10_mixed/sir_d6_05/README.md)')
insert(target/'README.md','(sir_d6_04.md)','2026-12-29 · [SIR-D6-05　C8 和 C4](sir_d6_05.md) · [原上下文更新附记](sir_d6_05_context.md) · [实测结果](../results/atg_e10_mixed/sir_d6_05/bd_summary.csv)')
insert(docs/'results/README.md','(atg_e10_mixed/sir_d6_04/README.md)','- 2026-12-29 · [SIR-D6-05　节点共享与上下文反馈初筛](atg_e10_mixed/sir_d6_05/README.md)')
insert(directory/'README.md','(sir_d6_04/README.md)','2026-12-29 · [SIR-D6-05　节点共享短窗和对照](sir_d6_05/README.md)')
insert(docs/'TS_Predictor_Experiment_Log.md','## 2026-12-29 · SIR-D6-04','''## 2026-12-29 · SIR-D6-05 节点用途与原上下文反馈初筛

[数学推导与实测](atg_e10_mixed/sir_d6_05.md) · [原上下文附记](atg_e10_mixed/sir_d6_05_context.md) · [费用、计时及消融](results/atg_e10_mixed/sir_d6_05/README.md)。新增节点表示在结构语法与系数等任务中分别改变历史和读出。C8 在 LB 接近 A4，在 RA 四片直接比较均优于 A4，仍未达到 3%。工作环境重启后重新取得 12 份缺失的 BVI 日志，节点数据与原指纹一致。另用 BVI 八条旧流筛查原 CABAC 更新，慢窗结果仅作储备，不合入冻结方案。''')
def entry(key,cfg):
 r,=[x for x in take('bd_summary') if x['ref']=='Current'and x['label']==key and x['scope']==cfg]
 return ' / '.join(f"{float(r[k]):.5f}" for k in ['bd_y_pct','bd_u_pct','bd_v_pct','bd_611_pct']).replace('-','−')
insert(docs/'TS_Predictor_Results_Ledger.md','## 2026-12-29 · SIR-D6-04','''## 2026-12-29 · SIR-D6-05 冻结短窗

重训练 Current 参考，QP 22、27、32、37，固定决策整数重放与原生解码。复用五组 220 条历史记录，新增两套 88 条流共 2,848 帧，未补点。下表为 Y / U / V / 6∶1∶1 BD-rate，单位 %。

|候选|LB_HIGH 七片 32 帧|RA_HIGH 四片 C 33 帧|
|---|---|---|
'''+''.join('|'+k+'|'+entry(k,'LB7')+'|'+entry(k,'RAC')+'|\n'for k in ['C8','C4'])+'''
[版本目录](results/atg_e10_mixed/sir_d6_05/catalog.csv) · [各点与来源](results/atg_e10_mixed/sir_d6_05/ctc.csv) · [逐片](results/atg_e10_mixed/sir_d6_05/bd.csv) · [逐 QP 替换](results/atg_e10_mixed/sir_d6_05/qp.csv) · [解码时间](results/atg_e10_mixed/sir_d6_05/time_summary.csv)。[BVI 上下文反馈初筛](results/atg_e10_mixed/sir_d6_05/context_summary.csv)仅有八点名义费用，BD-rate 未测。''')
for f,v in pending.items():
 if f==name or f==addendum or f.parent==z:assert not re.search(r'(/home/|/mnt/|/tmp/|password|api[_-]?key|secret)',v,re.I),f
 for url in re.findall(r'\]\(([^)]+)\)',v):
  if f in (name,addendum) or f.parent==z or 'sir_d6_05' in url:
   assert (f.parent/url).resolve().is_file() or (f.parent/url).resolve() in pending,url
for f,v in pending.items():f.parent.mkdir(exist_ok=True,parents=True);put(f,v)
put(wk/'allow',''.join(v+'\n'for v in sorted(str(f.relative_to(m))for f in pending)))
print('documents',len(pending))
