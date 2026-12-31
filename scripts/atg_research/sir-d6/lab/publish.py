from data import *
def git(*args):return subprocess.check_output(['git','-C',m,*args]).decode().strip()
assert git('rev-parse','HEAD')=='d126b8d99ef07151ede24a0a73567feb96ec33f0'
assert git('branch','--show-current')=='codex/atg-e10-mixed'
assert not git('diff','--cached','--name-only') and not git('diff','--name-only')
target=docs/'atg_e10_mixed';z=directory/'sir_d6_01'
s=target/'sir_d6_01.md';pending={}
def insert(f,token,text):
 v=f.read_text();i=v.rfind('\n',0,v.index(token))+1;pending[f]=v[:i]+text+'\n\n'+v[i:]
head,tail=(release/'SIR-D6-01.md').read_text().split('\n',1)
pending[s]=head+'\n\n[复核数据与口径](../results/atg_e10_mixed/sir_d6_01/README.md) · [此前语法路径推导](sir_d5_paths.md) · [原 A4 解码开销](sir_d5_speed.md)\n'+tail
for nm in 'transfer_check transfer_select transfer_points_select transfer_points_check timings destinations ep_summary paths_summary_train aligned_summary quant_summary_select quant_summary_check avx train16 local_clock'.split():
 pending[z/(nm+'.csv')]=(t/(nm+'.csv')).read_text()
for k in ('check','select'):
 rows=load('quant_points_'+k);out=[{a:v[a]for a in list(v)[:17]}for v in rows if v['label']in ('four','shift')]
 save('public_'+k,out);pending[z/(k+'.csv')]=(t/('public_'+k+'.csv')).read_text()
for k in ('S16','R16'):
 rows=load(k+'_select_total')
 save('grid_'+k,[{a:v[a]for a in list(v)[:11]}for v in rows])
 pending[z/(k+'.csv')]=(t/('grid_'+k+'.csv')).read_text()
a={r['i']:r for r in load('cohort')}
obs=[dict(**{x:a[r['i']][x]for x in ['i','part','seq','cfg','qp','frames','bits','regular','ep','source']},**{x:r[x] for x in ['ctu','cu','cg','n','ep_no_site','reg_no_site']})for k in ('train','select','check')for r in load('aux_'+k)]
save('observation',obs);pending[z/'observation.csv']=(t/'observation.csv').read_text()
pending[z/'README.md']='''# SIR-D6-01　选择性遗忘与跨语法状态共享

[数学、原型与结果](../../../atg_e10_mixed/sir_d6_01.md) · [SIR-D5 历史来源](../sir_d5/README.md)

所有费用均为固定真实轨迹上的名义节省。分母为对应 BVI Current 文件比特，正数有利。baseline 相对 Current，gain 以及 main、four、shift 相对冻结 567 的新增贡献，单位为百分点。total 为相对 Current 总节省。按各配置在同源内平均，再对片源等权。没有新增实际 RD 曲线、候选码流或整机时间。

- [观察清单](observation.csv) · [训练事件数](train16.csv) · [三假设与代理边界](paths_summary_train.csv) · [真实 CTU/CU 入口对照](aligned_summary.csv) · [旁路](ep_summary.csv)。span −2 为 CTU，−3 为 CU。19 片探索，4 片选型，6 片复核。之前在 23 片上观察过总体统计。部分基线权值曾使用所有 BVI 片源。
- [自适应与固定状态](S16.csv) · [变号与轮换](R16.csv)。S16 的中间编号 0 为无历史，1 为固定保留，2 为自适应保留。R16 为变号、逐事件轮换和按路径轮换。最后一位表示轮次。
- [选型对照](transfer_select.csv) · [复核对照](transfer_check.csv) · [选型逐流](transfer_points_select.csv) · [复核逐流](transfer_points_check.csv)。cross 为完整浮点模型减去仅同方向历史读出，保留全部状态衰减。other 为公开项加跨方向读出。static4、fix 为重新拟合后的对照。A4、D4 仅为旧版本的同点资料，这些点曾参与二者选型。
- [选型量化](quant_summary_select.csv) · [冻结量化](quant_summary_check.csv) · [选型点](select.csv) · [复核点](check.csv) · [接收任务](destinations.csv)。four 与 shift 分别为 Q4 与 Q8。byte、block 是另外两种量化对照。任务归因不可理解为各自独立训练的收益。
- [数值一致性](avx.csv) · [内核计时](timings.csv) · [各轮](local_clock.csv)。zero 为保留等概率处理的两类旁路事件数。计时单位 ns/输入事件，按点取三轮中位数。这些结果不含实际解码时间。
'''
assert not any(f.exists()for f in pending)
insert(docs/'README.md','(atg_e10_mixed/sir_d5_paths.md)','- 2026-12-29 · [SIR-D6-01　选择性遗忘与跨语法状态共享](atg_e10_mixed/sir_d6_01.md) · [整数原型复核](results/atg_e10_mixed/sir_d6_01/README.md)')
insert(target/'README.md','(sir_d5_paths.md)','2026-12-29 · [SIR-D6-01　可合成状态与整数原型](sir_d6_01.md) · [检查结果](../results/atg_e10_mixed/sir_d6_01/README.md)')
insert(docs/'results/README.md','(atg_e10_mixed/sir_d5/README.md)','- 2026-12-29 · [SIR-D6-01　BVI-DVC 状态共享及实现复核](atg_e10_mixed/sir_d6_01/README.md)')
insert(directory/'README.md','(sir_d5/README.md)','2026-12-29 · [SIR-D6-01　可合成状态与整数原型](sir_d6_01/README.md)')
insert(docs/'TS_Predictor_Experiment_Log.md','## 2026-12-29 · SIR-D5 语法路径','''## 2026-12-29 · SIR-D6-01 选择性遗忘与跨语法状态共享

[数学推导、反例与实现](atg_e10_mixed/sir_d6_01.md) · [BVI 复核](results/atg_e10_mixed/sir_d6_01/README.md)。单一活跃度共享失效后，改用可合成的逐维递推。核对跨方向传递、整数概率行和状态、独立内核时间。新增收益尚低于旧 A4，未验证实际 BD-rate，SIR-D6 目标继续。''')
insert(docs/'TS_Predictor_Results_Ledger.md','## 2026-12-29 · SIR-D5 既有费用','''## 2026-12-29 · SIR-D6-01 BVI 轨迹

复用 137 条 Current 旧流，3,110 帧。拟合 77 条、选型 25 条、冻结复核 35 条。Q4 对 567 增量 LB 0.37758、RA 0.40176 个百分点，Q8 分别为 0.38716、0.40829。名义费用，无新增 Y/U/V、6∶1∶1 BD-rate、候选码流或原生时间。[逐流数据](results/atg_e10_mixed/sir_d6_01/check.csv) · [范围与来源](results/atg_e10_mixed/sir_d6_01/README.md)。''')
for file,text in pending.items():
 if file==s or file.parent==z:assert not re.search(r'/home/|/mnt/|/tmp/|secret|password',text,re.I)
 for url in re.findall(r'\]\(([^)]+)\)',text):
  if file==s or file.parent==z or 'sir_d6_01' in url:
   assert (file.parent/url).resolve().is_file()or (file.parent/url).resolve()in pending,url
for file,text in pending.items():file.parent.mkdir(exist_ok=True,parents=True);put(file,text)
put(work/'approve',''.join(a+'\n'for a in sorted(str(f.relative_to(m))for f in pending)))
print(len(pending),'documents')
