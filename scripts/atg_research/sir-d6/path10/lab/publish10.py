from ten import *
def git(*args):return subprocess.check_output(['git','-C',m,*args]).decode().strip()
assert git('rev-parse','HEAD')=='5f9407bfba3316a49cbfe243760f4586ebfd879b'
assert git('branch','--show-current')=='codex/atg-e10-mixed'
assert not git('diff','--cached','--name-only') and not git('diff','--name-only')
target=docs/'atg_e10_mixed';z=directory/'sir_d6_10';name=target/'sir_d6_10.md';pending={}
def insert(f,token,text):
 v=f.read_text();i=v.rfind('\n',0,v.index(token))+1;pending[f]=v[:i]+text+'\n\n'+v[i:]
head,tail=(pub10/'SIR-D6-10.md').read_text().split('\n',1)
pending[name]=head+'\n\n[直接四点](../results/atg_e10_mixed/sir_d6_10/bd_summary.csv) · [结果索引](../results/atg_e10_mixed/sir_d6_10/README.md) · [Flow8](sir_d6_09.md) · [与 567 比较](../results/atg_e10_mixed/sir_d6_10/value567.csv)\n'+tail
for key in 'catalog panel ctc match raw_rate bd bd_summary qp qp_summary time_points time_summary times negative memory value567 ep bvi_charges bvi_bits point_differences sensitivity stability traffic task_gain fee_total fee_points8 fee_clips fee_qp capacity8 bounds sections split development development_points acquisition screen seek transfer_summary metric_loss gradients'.split():
 pending[z/(key+'.csv')]=(tb10/(key+'.csv')).read_text()
pending[z/'README.md']='''# SIR-D6-10　训练时的尺度与整数表示

[推导和结论](../../../atg_e10_mixed/sir_d6_10.md) · [程序与模型](catalog.csv) · [输入及窗口](panel.csv) · [解码哈希核验](match.csv) · [身份负例](negative.csv)

## 四点、复核与复杂度

- [分量与 6∶1∶1 汇总](bd_summary.csv) · [逐片直接积分](bd.csv) · [同名四片](split.csv) · [逐点计费与 PSNR](ctc.csv) · [单点码量](raw_rate.csv) · [逐点变化](point_differences.csv)。CBR 以外的固定决策短窗，负 BD-rate 有利。范围差仅比较两组结果，不充当直接 BD-rate。
- [QP 汇总](qp_summary.csv) · [逐片逐 QP](qp.csv) · [逐一去片](stability.csv)。单点替换其余三点取对应参考。
- [原生时间](time_summary.csv) · [六个工作点](time_points.csv) · [180 次计时](times.csv) · [顺序波动](sensitivity.csv) · [固定与动态资源](memory.csv) · [相对 567 效率](value567.csv) · [程序分区](sections.csv) · [位宽上界](bounds.csv)。
- [35 条 BVI 旧流](bvi_charges.csv) · [重放明细](bvi_bits.csv) · [名义、载荷、实际文件](fee_total.csv) · [逐点](fee_points8.csv) · [逐源](fee_clips.csv) · [逐 QP](fee_qp.csv) · [分支](task_gain.csv) · [D4 同窗口名义对照](capacity8.csv) · [计数器访问](traffic.csv) · [旁路转入](ep.csv)。费用节省以正数表示，分支不是独立消融。

## BVI 拟合与开发

[只读采集](acquisition.csv) · [语法条件](screen.csv) · [逐步条件校准](seek.csv) · [跨帧对照](transfer_summary.csv) · [方向导数](gradients.csv) · [变体与压紧](development.csv) · [开发逐点](development_points.csv) · [量化代价](metric_loss.csv)。

same4、same6 对应相同固定衰减训练四轮和六轮，fixed 为其延长，scaled 从同一第六轮延续，scratch 为同步衰减从零拟合。scratch 的 C16_0_13 为最终量化的来源。packed 中 V2 和 V8 分别为 Scale4 和 Scale8。bits、control、coeff、ep 均为相对 Flow8 的名义节省百分点。含未来或同帧真值的诊断不进入实际模型。
'''.replace('CBR 以外的固定决策短窗','固定决策短窗')
assert not any(f.exists()for f in pending)
insert(docs/'README.md','(atg_e10_mixed/sir_d6_09.md)','- 2026-12-29 · [SIR-D6-10　学习率、权值衰减和可观测误差](atg_e10_mixed/sir_d6_10.md) · [四点、同核复核与消融](results/atg_e10_mixed/sir_d6_10/README.md)')
insert(target/'README.md','(sir_d6_09.md)','2026-12-29 · [SIR-D6-10　Scale4 和 Scale8](sir_d6_10.md) · [直接四点](../results/atg_e10_mixed/sir_d6_10/bd_summary.csv)')
insert(docs/'results/README.md','(atg_e10_mixed/sir_d6_09/README.md)','- 2026-12-29 · [SIR-D6-10　同训练起点与取整对照](atg_e10_mixed/sir_d6_10/README.md)')
insert(directory/'README.md','(sir_d6_09/README.md)','2026-12-29 · [SIR-D6-10　冻结模型和工程性价比](sir_d6_10/README.md)')
insert(docs/'TS_Predictor_Experiment_Log.md','## 2026-12-29 · SIR-D6-09','''## 2026-12-29 · SIR-D6-10 训练和有限精度的共同代价

[推导与结果](atg_e10_mixed/sir_d6_10.md) · [复核材料](results/atg_e10_mixed/sir_d6_10/README.md)。从同一起点确认稀疏行收缩对后期预测的影响，按未来可见度量化条件与读出向量。两版各在 44 个短窗上比 Flow8 节省实际计费比特，Scale8 的 LB 七片与 RA 四片均未达到 −3%。六点解码开销与上版接近，单位存储和单位时间收益仍低于 567。''')
def entry(label,cfg):
 r,=[x for x in tab10('bd_summary') if x['ref']=='Current'and x['label']==label and x['scope']==cfg]
 return ' / '.join(f"{float(r[k]):.5f}" for k in ['bd_y_pct','bd_u_pct','bd_v_pct','bd_611_pct']).replace('-','−')
insert(docs/'TS_Predictor_Results_Ledger.md','## 2026-12-29 · SIR-D6-09','''## 2026-12-29 · SIR-D6-10 冻结短窗

重训练 Current 参考，QP 22、27、32、37，固定决策整数重放与原生解码。五组 220 条历史记录，新增两组 88 条、2,848 帧，无补点。下表为 Y / U / V / 6∶1∶1 BD-rate，单位 %。

|候选|LB_HIGH 七片 32 帧|RA_HIGH 四片 C 33 帧|
|---|---|---|
'''+''.join('|'+k+'|'+entry(k,'LB7')+'|'+entry(k,'RAC')+'|\n'for k in ['Scale4','Scale8'])+'''
[程序](results/atg_e10_mixed/sir_d6_10/catalog.csv) · [逐点](results/atg_e10_mixed/sir_d6_10/ctc.csv) · [逐片](results/atg_e10_mixed/sir_d6_10/bd.csv) · [逐 QP 替换](results/atg_e10_mixed/sir_d6_10/qp.csv) · [原生时间](results/atg_e10_mixed/sir_d6_10/time_summary.csv)。D4 仅有同窗名义费用，BVI 样本未测 BD-rate，未测全编码器。''')
for f,v in pending.items():
 if f==name or f.parent==z:assert not re.search(r'(/home/|/mnt/|/tmp/|password|api[_-]?key|secret)',v,re.I),f
 for url in re.findall(r'\]\(([^)]+)\)',v):
  if url.startswith('https://'):continue
  if f==name or f.parent==z or 'sir_d6_10'in url:assert (f.parent/url).resolve().is_file() or (f.parent/url).resolve() in pending,url
for f,v in pending.items():f.parent.mkdir(exist_ok=True,parents=True);put(f,v)
put(work10/'allow',''.join(v+'\n'for v in sorted(str(f.relative_to(m))for f in pending)))
print('documents',len(pending))
