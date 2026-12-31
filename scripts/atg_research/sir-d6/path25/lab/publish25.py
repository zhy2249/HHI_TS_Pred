from twentyfive import *
def git(*args):return subprocess.check_output(['git','-C',m,*args],text=True).strip()
assert git('rev-parse','HEAD')=='38897f0e85b3149b15ab2405473772cf9141e54c'
assert git('branch','--show-current')=='codex/atg-e10-mixed'
assert not git('diff','--cached','--name-only')and not git('diff','--name-only')
pending={};target=docs/'atg_e10_mixed'
z=directory/'sir_d6_25';name=target/'sir_d6_25.md'
def insert(f,token,text):
 v=f.read_text();i=v.rfind('\n',0,v.index(token))+1;pending[f]=v[:i]+text+'\n\n'+v[i:]
h,rest=(pub25/'SIR-D6-25.md').read_text().split('\n',1)
pending[name]=h+'\n\n[验证索引](../results/atg_e10_mixed/sir_d6_25/README.md) · [四点结果](../results/atg_e10_mixed/sir_d6_25/bd_summary.csv) · [软件计时](../results/atg_e10_mixed/sir_d6_25/time_summary.csv) · [上一轮](sir_d6_24.md)\n'+rest
for key in 'catalog cards checks packets panel ctc bd bd_summary qp qp_summary raw_rate time_points time_summary times drop unit stability memory negative frame_summary frame_points sections bounds layout operations volume bvi_points bvi_summary differences isolated interventions cut_summary projection affine feedback loop_summary law example pre audit'.split():
 pending[z/(key+'.csv')]=(tb25/(key+'.csv')).read_text()
pending[z/'README.md']='''# SIR-D6-25　系数路径共用预测与末端反馈

[研究报告](../../../atg_e10_mixed/sir_d6_25.md) · [程序身份](catalog.csv) · [模型](cards.csv) · [上一轮](../sir_d6_24/README.md)

## 冻结验证

- [短窗范围](panel.csv) · [总码率与分量](ctc.csv) · [单点](raw_rate.csv) · [逐序列 BD-rate](bd.csv) · [配置均值](bd_summary.csv) · [逐 QP 替换](qp.csv) · [替换汇总](qp_summary.csv) · [逐片删除](stability.csv)。负数为节省，QP 替换不可相加。
- [整数码流](packets.csv) · [重建核验](checks.csv) · [错配拒绝](negative.csv) · [分帧](frame_points.csv) · [分帧汇总](frame_summary.csv)。44 个旧短窗，复用 792 个已核实的参考点。四版共新增 176 个点、5,696 帧次，分帧按同 QP 的计费比特统计，正值为相对 Joint24 的节省百分点。
- [交替计时](times.csv) · [六点](time_points.csv) · [按配置](time_summary.csv) · [留一轮](drop.csv) · [单位收益](unit.csv)。计时列 vs24 按 Joint24 R2 归一到 100%，参考归档 R1 与该版码流一致。
- [参数与状态](memory.csv) · [对象](layout.csv) · [指令和只读数据](sections.csv) · [整数边界](bounds.csv)。固定存储量与程序运行对象分别记录。

## 模型依据与独立复核

- [计算量](operations.csv) · [原始计数](volume.csv) · [地址变化](differences.csv) · [替代首项](isolated.csv) · [整组干预](interventions.csv) · [按项停用](cut_summary.csv)。消融为开发集损失，正值表示开销增加。
- [秩](projection.csv) · [仿射约束](affine.csv) · [量化方案](law.csv) · [反馈方向](feedback.csv) · [末端重放](loop_summary.csv) · [实例](example.csv)。投影列使用近似目标，末端整数净荷单列。
- [开发重放](audit.csv) · [预检](pre.csv) · [历史留出流](bvi_points.csv) · [片源等权](bvi_summary.csv)。留出流正值表示节省。CTC 不参与调参，未做完整视频编码、正式全帧或服务器测试。
'''
assert not any(f.exists()for f in pending)
insert(docs/'README.md','(atg_e10_mixed/sir_d6_24.md)','- 2026-12-30 · [SIR-D6-25　系数路径共用预测与末端反馈](atg_e10_mixed/sir_d6_25.md) · [实验与分量](results/atg_e10_mixed/sir_d6_25/README.md)')
insert(target/'README.md','(sir_d6_24.md)','2026-12-30 · [SIR-D6-25　系数路径的共用预测](sir_d6_25.md) · [核验与资源](../results/atg_e10_mixed/sir_d6_25/README.md)')
insert(docs/'results/README.md','(atg_e10_mixed/sir_d6_24/README.md)','- 2026-12-30 · [SIR-D6-25　路径合并与末端反馈](atg_e10_mixed/sir_d6_25/README.md)')
insert(directory/'README.md','(sir_d6_24/README.md)','2026-12-30 · [SIR-D6-25　Keep25、Entry25、Side25、Path25](sir_d6_25/README.md)')
insert(docs/'TS_Predictor_Experiment_Log.md','## 2026-12-30 · SIR-D6-24','''## 2026-12-30 · SIR-D6-25 系数路径的共用预测

[算法与分析](atg_e10_mixed/sir_d6_25.md) · [分量、计时与消融](results/atg_e10_mixed/sir_d6_25/README.md)。后续幅值阈值共用首项与增量，在路径末端作一次低维反馈。Path25 相对重训练 Current 的短窗 6∶1∶1 为 LB −3.05076%、RA −2.10189%，六点原生解码 115.872%，固定 46,422 B。Joint24 R2 同批 115.942%。只合并后缀的整机时间改善很小。未达到 RA 和 567 单位开销目标。无新视频编码作业。''')
def entry(n,s):
 r,=[v for v in tab25('bd_summary')if (v['label'],v['ref'],v['scope'])==(n,'Current',s)]
 return ' / '.join(f"{float(r['bd_'+c+'_pct']):.5f}"for c in ('y','u','v','611')).replace('-','−')
insert(docs/'TS_Predictor_Results_Ledger.md','## 2026-12-30 · SIR-D6-24','''## 2026-12-30 · SIR-D6-25 冻结短窗

重训练 Current 参考，固定决策整数重放，QP 22、27、32、37。复用 792 个参考点，四版各 44 点，5,696 帧次全部完成原生解码一致性核验，无补点。单位为 %，按 Y / U / V / 6∶1∶1 列出。

|候选|LB_HIGH 七片 32 帧|RA_HIGH 四片 C 33 帧|
|---|---|---|
'''+''.join('|'+k+'|'+entry(k,'LB7')+'|'+entry(k,'RAC')+'|\n'for k in ('Keep25','Entry25','Side25','Path25'))+'''
[版本](results/atg_e10_mixed/sir_d6_25/catalog.csv) · [逐点](results/atg_e10_mixed/sir_d6_25/ctc.csv) · [逐片](results/atg_e10_mixed/sir_d6_25/bd.csv) · [逐 QP](results/atg_e10_mixed/sir_d6_25/qp.csv) · [校验](results/atg_e10_mixed/sir_d6_25/checks.csv)''')
for f,v in pending.items():
 if f==name or f.parent==z:assert not re.search(r'(/home/|/mnt/|/tmp/|password|api[_-]?key|secret)',v,re.I),f
 for url in re.findall(r'\]\(([^)]+)\)',v):
  if url.startswith('https://'):continue
  if f==name or f.parent==z or 'sir_d6_25'in url:assert (f.parent/url).resolve().is_file()or (f.parent/url).resolve() in pending,url
for f,v in pending.items():f.parent.mkdir(exist_ok=True,parents=True);put(f,v)
put(work25/'allow',''.join(v+'\n'for v in sorted(str(f.relative_to(m))for f in pending)))
print('documents',len(pending))
