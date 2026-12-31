from fifteen import *
def git(*args):return subprocess.check_output(['git','-C',m,*args]).decode().strip()
assert git('rev-parse','HEAD')=='df7d941fba74c4a8999305f7ecfafe79fb641c7e'
assert git('branch','--show-current')=='codex/atg-e10-mixed'
assert not git('diff','--cached','--name-only')and not git('diff','--name-only')
target=docs/'atg_e10_mixed';z=directory/'sir_d6_15';name=target/'sir_d6_15.md';pending={}
def insert(f,token,text):
 v=f.read_text();i=v.rfind('\n',0,v.index(token))+1;pending[f]=v[:i]+text+'\n\n'+v[i:]
head,tail=(pub15/'SIR-D6-15.md').read_text().split('\n',1)
pending[name]=head+'\n\n[直接四点](../results/atg_e10_mixed/sir_d6_15/bd_summary.csv) · [结果索引](../results/atg_e10_mixed/sir_d6_15/README.md) · [原 PrismS](sir_d6_13.md) · [等价计算](sir_d6_14.md)\n'+tail
for key in 'catalog panel ctc match raw_rate bd bd_summary qp qp_summary time_points time_summary times negative memory value567 ep bvi_charges bvi_bits point_differences sensitivity stability traffic fee_total fee_points fee_clips fee_qp capacity sections load composition cover first_avg precision_avg readfit_avg mixed_avg s2_avg s2_clips layout learn_J learn_K learn_S learn_U learn_N'.split():
 pending[z/(key+'.csv')]=(tb15/(key+'.csv')).read_text()
pending[z/'README.md']='''# SIR-D6-15　Arc384 与 Arc512

[推导、算法与实验](../../../atg_e10_mixed/sir_d6_15.md) · [版本与身份](catalog.csv) · [输入窗口](panel.csv) · [核验](match.csv) · [信令负例](negative.csv)

## 固定编码决策的实际四点

- [汇总](bd_summary.csv) · [逐片曲线](bd.csv) · [实际码量、PSNR 及来源](ctc.csv) · [单点](raw_rate.csv) · [各参考点差异](point_differences.csv)。负 BD-rate 表示节省。
- [单 QP 替换](qp_summary.csv) · [逐片替换](qp.csv) · [去片敏感性](stability.csv)。一次只替换一项，不能相加。
- [同核 CPU 计时](time_summary.csv) · [逐点](time_points.csv) · [交替五轮及预热](times.csv) · [波动](sensitivity.csv) · [参数布局](layout.csv) · [存储](memory.csv) · [程序](sections.csv) · [相对 567 的资源效率](value567.csv)。
- [BVI 历史复核](bvi_charges.csv) · [35 条旧流](bvi_bits.csv) · [相对 PrismS 的名义和实际增量](fee_total.csv) · [分片](fee_clips.csv) · [逐点](fee_points.csv) · [QP](fee_qp.csv) · [D4 名义对照](capacity.csv)。以 Current 为分母，正为比 PrismS 多省的百分点。
- [访问](load.csv) · [逐点负担](traffic.csv) · [旁路](ep.csv) · [Arc512 对 Arc384 的增量分解](composition.csv)。向量读取字节只覆盖输入、联合读出、静态项和选中写回。

## BVI 拟合与开发

- [敏感度](cover.csv) · [分组消融](first_avg.csv) · [精度](precision_avg.csv) · [读出类型](readfit_avg.csv) · [校准保留与移除](mixed_avg.csv) · [共用地址](s2_avg.csv) · [开发片源](s2_clips.csv)。开发的 loss、vsS、vsH 采用名义费用差，负为改善。Arc512 是 A512，Arc384 是 B384，均取 cover、tied=1。
- [完整代价](learn_J.csv) · [384 组](learn_K.csv) · [去交叉项](learn_S.csv) · [对角近似](learn_U.csv) · [全局对角](learn_N.csv)。这些是优化代理量，不换算为实际 BD-rate。

19 源拟合、4 源开发，冻结后复核其它 6 源和 44 个现有 CTC 短窗。历史模型和以往研究有样本暴露。本轮没有重新编码视频或开展正式全帧测试。'''
assert not any(f.exists()for f in pending)
insert(docs/'README.md','(atg_e10_mixed/sir_d6_14.md)','- 2026-12-30 · [SIR-D6-15　同一索引的读出、写回和校准](atg_e10_mixed/sir_d6_15.md) · [冻结复核与效率](results/atg_e10_mixed/sir_d6_15/README.md)')
insert(target/'README.md','(sir_d6_14.md)','2026-12-30 · [SIR-D6-15　Arc384 与 Arc512](sir_d6_15.md) · [四点结果](../results/atg_e10_mixed/sir_d6_15/bd_summary.csv)')
insert(docs/'results/README.md','(atg_e10_mixed/sir_d6_14/README.md)','- 2026-12-30 · [SIR-D6-15　联合表示、共享索引与实际成本](atg_e10_mixed/sir_d6_15/README.md)')
insert(directory/'README.md','(sir_d6_14/README.md)','2026-12-30 · [SIR-D6-15　Arc384 与 Arc512 的固定决策验证](sir_d6_15/README.md)')
insert(docs/'TS_Predictor_Experiment_Log.md','## 2026-12-30 · SIR-D6-14','''## 2026-12-30 · SIR-D6-15 共享读出、写回和校准

[数学与算法](atg_e10_mixed/sir_d6_15.md) · [结果索引](results/atg_e10_mixed/sir_d6_15/README.md)。一份地址字定位当前读出、末端两种写回与静态校准。Arc512 较 PrismS 在两种配置的直接四点均改善，Arc384 将完整固定模型降至 71,764 B。两版都维持 LB 七片 3%，RA 与 567 的单位资源收益仍未达到目标。''')
def entry(label,cfg):
 r,=[x for x in tab15('bd_summary') if x['ref']=='Current'and x['label']==label and x['scope']==cfg]
 return ' / '.join(f"{float(r[k]):.5f}" for k in ['bd_y_pct','bd_u_pct','bd_v_pct','bd_611_pct']).replace('-','−')
insert(docs/'TS_Predictor_Results_Ledger.md','## 2026-12-30 · SIR-D6-14','''## 2026-12-30 · SIR-D6-15 冻结短窗

重训练 Current 参考，QP 22、27、32、37，固定决策整数重放与原生解码。复用五组 220 点，新增两组 88 点、2,848 帧，无补点。下表依次为 Y / U / V / 6∶1∶1 BD-rate，单位 %。

|候选|LB_HIGH 七片 32 帧|RA_HIGH 四片 C 33 帧|
|---|---|---|
'''+''.join('|'+k+'|'+entry(k,'LB7')+'|'+entry(k,'RAC')+'|\n'for k in ['Arc384','Arc512'])+'''
[程序](results/atg_e10_mixed/sir_d6_15/catalog.csv) · [逐点](results/atg_e10_mixed/sir_d6_15/ctc.csv) · [逐片](results/atg_e10_mixed/sir_d6_15/bd.csv) · [逐 QP 替换](results/atg_e10_mixed/sir_d6_15/qp.csv) · [六点原生时间](results/atg_e10_mixed/sir_d6_15/time_summary.csv)。D4 仅有同窗名义费用。BVI 未测 BD-rate，未测正式全帧及完整编码时间。''')
for f,v in pending.items():
 if f==name or f.parent==z:assert not re.search(r'(/home/|/mnt/|/tmp/|password|api[_-]?key|secret)',v,re.I),f
 for url in re.findall(r'\]\(([^)]+)\)',v):
  if url.startswith('https://'):continue
  if f==name or f.parent==z or 'sir_d6_15'in url:assert (f.parent/url).resolve().is_file()or (f.parent/url).resolve() in pending,url
for f,v in pending.items():f.parent.mkdir(exist_ok=True,parents=True);put(f,v)
put(work15/'allow',''.join(v+'\n'for v in sorted(str(f.relative_to(m))for f in pending)))
print('documents',len(pending))
