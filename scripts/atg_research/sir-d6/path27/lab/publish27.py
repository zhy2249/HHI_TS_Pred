from twentyseven import *
def git(*args):return subprocess.check_output(['git','-C',m,*args],text=True).strip()
assert git('rev-parse','HEAD')=='7af71b1d0bb157a60fb443c03b69e36725126087'
assert git('branch','--show-current')=='codex/atg-e10-mixed'
assert not git('diff','--cached','--name-only')and not git('diff','--name-only')
pending={};target=docs/'atg_e10_mixed'
z=directory/'sir_d6_27';name=target/'sir_d6_27.md'
def insert(f,token,text):
 v=f.read_text();i=v.rfind('\n',0,v.index(token))+1;pending[f]=v[:i]+text+'\n\n'+v[i:]
h,rest=(pub27/'SIR-D6-27.md').read_text().split('\n',1)
pending[name]=h+'\n\n[验证索引](../results/atg_e10_mixed/sir_d6_27/README.md) · [四点结果](../results/atg_e10_mixed/sir_d6_27/bd_summary.csv) · [软件计时](../results/atg_e10_mixed/sir_d6_27/time_summary.csv) · [上一轮](sir_d6_26.md)\n'+rest
for key in 'catalog cards checks packets panel ctc bd bd_summary qp qp_summary raw_rate time_points time_summary times drop unit stability memory negative frame_summary frame_points sections layout bvi_points bvi_summary example pre audit agreement coverage roles lag coherence factor_summary trial_summary refine_summary trust_summary tune_summary correct_summary reduced_summary compose interrupted'.split():
 pending[z/(key+'.csv')]=(tb27/(key+'.csv')).read_text()
pending[z/'README.md']='''# SIR-D6-27　成对状态更新与条件读出

[研究报告](../../../atg_e10_mixed/sir_d6_27.md) · [版本和程序](catalog.csv) · [四版紧凑文件](cards.csv) · [上轮](../sir_d6_26/README.md)

## 短窗

- [窗口](panel.csv) · [总码率和分量](ctc.csv) · [同 QP](raw_rate.csv) · [逐序列](bd.csv) · [等权平均](bd_summary.csv) · [替换单点](qp.csv) · [单点汇总](qp_summary.csv) · [删片](stability.csv)。固定编码决策的整数算术重写、独立解码及四点曲线，负值更优。
- [码量与摘要](packets.csv) · [逐流凭据](checks.csv) · [信令错配](negative.csv) · [按编码顺序分解](frame_points.csv) · [图像汇总](frame_summary.csv)。四个新增模型各 44 点，5,696 帧次。分图像的同 QP 节省为相对 Wide26 的增量，分母是 Current 计费比特。
- [计时记录](times.csv) · [分点](time_points.csv) · [配置均值](time_summary.csv) · [留一轮](drop.csv) · [相对 567 单位效率](unit.csv) · [中断样本，未纳入](interrupted.csv)。同核交替计时以 Wide26 作父版本对照。
- [模型总量](memory.csv) · [实际布局](layout.csv) · [程序段](sections.csv) · [还原检查](agreement.csv) · [实例](example.csv)。

## 推导与开发

- [单分支覆盖](coverage.csv) · [各任务调用](roles.csv) · [未来影响](lag.csv) · [分解后交叉影响](coherence.csv) · [状态干预](factor_summary.csv)。
- [完全共享对照](trial_summary.csv) · [读出精度](refine_summary.csv) · [自由校正](correct_summary.csv) · [强校正](tune_summary.csv) · [受限校正](trust_summary.csv) · [整流联合方程](reduced_summary.csv) · [输入联合](compose.csv)。开发列的正值为相对 Joint24 的额外载荷百分点。原型参数字节不替代程序实测依赖。
- [开发预检](pre.csv) · [开发逐事件摘要](audit.csv) · [历史复核](bvi_points.csv) · [历史片源等权](bvi_summary.csv)。留出列的正值是节省。按 BVI-DVC 片名分区。本轮 CTC 未用于调参或选结构，未重跑编码搜索、正式全帧或服务器作业。
'''
assert not any(f.exists()for f in pending)
insert(docs/'README.md','(atg_e10_mixed/sir_d6_26.md)','- 2026-12-30 · [SIR-D6-27　按未来代价共享两个后继动作](atg_e10_mixed/sir_d6_27.md) · [分量与验证](results/atg_e10_mixed/sir_d6_27/README.md)')
insert(target/'README.md','(sir_d6_26.md)','2026-12-30 · [SIR-D6-27　成对更新和条件读出](sir_d6_27.md) · [性能与机制](../results/atg_e10_mixed/sir_d6_27/README.md)')
insert(docs/'results/README.md','(atg_e10_mixed/sir_d6_26/README.md)','- 2026-12-30 · [SIR-D6-27　成对状态更新](atg_e10_mixed/sir_d6_27/README.md)')
insert(directory/'README.md','(sir_d6_26/README.md)','2026-12-30 · [SIR-D6-27　Twin27、Cell27、Joint27、Pair27](sir_d6_27/README.md)')
def runtime(k):return float(next(r['time']for r in tab27('time_summary')if r['cfg']=='all'and r['label']==k))
insert(docs/'TS_Predictor_Experiment_Log.md','## 2026-12-30 · SIR-D6-26',f'''## 2026-12-30 · SIR-D6-27 成对写回及实际读写代价

[理论、算法与反例](atg_e10_mixed/sir_d6_27.md) · [测量和消融](results/atg_e10_mixed/sir_d6_27/README.md)。一个四位码指定真值 0、1 的两种写回，读出保留三位或四位。联合方程计及不同编号之间的影响。Joint27 相对重训练 Current 的短窗 6∶1∶1 为 LB −3.00978%、RA −2.07220%，固定 42,116 B。六点解码为 {runtime("Joint27"):.3f}%，Wide26 为 {runtime("Wide26"):.3f}%，567 为 {runtime("567"):.3f}%。相对 Wide26 略损失码率，存储下降。RA 与单位开销目标仍未达到。''')
def entry(n,s):
 r,=[v for v in tab27('bd_summary')if (v['label'],v['ref'],v['scope'])==(n,'Current',s)]
 return ' / '.join(f"{float(r['bd_'+c+'_pct']):.5f}"for c in ('y','u','v','611')).replace('-','−')
insert(docs/'TS_Predictor_Results_Ledger.md','## 2026-12-30 · SIR-D6-26','''## 2026-12-30 · SIR-D6-27 冻结短窗

重训练 Current 参考，固定决策整数重放，QP 22、27、32、37。复用 1,144 个参考点，四版各 44 点，5,696 帧次全部完成原生解码一致性核验，无补点。单位为 %，按 Y / U / V / 6∶1∶1 列出。

|候选|LB_HIGH 七片 32 帧|RA_HIGH 四片 C 33 帧|
|---|---|---|
'''+''.join('|'+k+'|'+entry(k,'LB7')+'|'+entry(k,'RAC')+'|\n'for k in ('Twin27','Cell27','Joint27','Pair27'))+'''
[版本](results/atg_e10_mixed/sir_d6_27/catalog.csv) · [逐点](results/atg_e10_mixed/sir_d6_27/ctc.csv) · [逐片](results/atg_e10_mixed/sir_d6_27/bd.csv) · [逐 QP](results/atg_e10_mixed/sir_d6_27/qp.csv) · [校验](results/atg_e10_mixed/sir_d6_27/checks.csv)''')
for f,v in pending.items():
 if f==name or f.parent==z:assert not re.search(r'(/home/|/mnt/|/tmp/|password|api[_-]?key|secret)',v,re.I),f
 for url in re.findall(r'\]\(([^)]+)\)',v):
  if url.startswith('https://'):continue
  if f==name or f.parent==z or 'sir_d6_27'in url:assert (f.parent/url).resolve().is_file()or (f.parent/url).resolve() in pending,url
for f,v in pending.items():f.parent.mkdir(exist_ok=True,parents=True);put(f,v)
put(work27/'allow',''.join(v+'\n'for v in sorted(str(f.relative_to(m))for f in pending)))
print('documents',len(pending))
