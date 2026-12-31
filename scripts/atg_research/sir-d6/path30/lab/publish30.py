from thirty import *
def git(*args):return subprocess.check_output(['git','-C',m,*args],text=True).strip()
assert git('rev-parse','HEAD')==git('rev-parse','origin/codex/atg-e10-mixed')=='4b1a909f861694442c089e4d322a733e09fee510'
assert git('branch','--show-current')=='codex/atg-e10-mixed'
assert not git('diff','--cached','--name-only')and not git('diff','--name-only')
pending={};target=docs/'atg_e10_mixed'
z=directory/'sir_d6_30';name=target/'sir_d6_30.md'
def insert(f,token,text):
 v=f.read_text();i=v.rfind('\n',0,v.index(token))+1;pending[f]=v[:i]+text+'\n\n'+v[i:]
h,rest=(pub30/'SIR-D6-30.md').read_text().split('\n',1)
pending[name]=h+'\n\n[验证索引](../results/atg_e10_mixed/sir_d6_30/README.md) · [四点结果](../results/atg_e10_mixed/sir_d6_30/bd_summary.csv) · [分帧](../results/atg_e10_mixed/sir_d6_30/frame_summary.csv) · [上轮](sir_d6_29.md)\n'+rest
for key in 'catalog cards checks packets panel ctc bd bd_summary qp qp_summary raw_rate time_points time_summary times drop unit effect stability negative sections layout bvi_points bvi_summary pre cancellation early_summary flex_cards flex_summary high_cards high_summary qat_cards qat_summary integer example lanes dependency dependency_summary pilot_time pilot_points pilot_roll frame_points frame_summary'.split():
 pending[z/(key+'.csv')]=(tb30/(key+'.csv')).read_text()
pending[z/'README.md']='''# SIR-D6-30　历史状态与当前观测的联合读出

[研究报告](../../../atg_e10_mixed/sir_d6_30.md) · [版本身份](catalog.csv) · [模型摘要](cards.csv) · [前一轮](../sir_d6_29/README.md)

## 冻结短窗

- [样本](panel.csv) · [计费位、PSNR 与重建核验](ctc.csv) · [单点](raw_rate.csv) · [逐片直接曲线](bd.csv) · [分量汇总](bd_summary.csv) · [单点替换](qp.csv) · [逐 QP 汇总](qp_summary.csv) · [删片](stability.csv)。新增 132 点，复用同窗 1,628 点。负数表示节码。单点替换不可叠加。
- [整数算术](packets.csv) · [重建](checks.csv) · [标识拒绝](negative.csv) · [按帧段和类型拆分](frame_points.csv) · [片源等权](frame_summary.csv)。分帧节省以正值表示，单位是原文件百分点。开头两帧和帧内图像是不同划分。
- [逐轮](times.csv) · [逐点](time_points.csv) · [CPU 汇总](time_summary.csv) · [删轮敏感性](drop.csv) · [单位收益](unit.csv) · [与旧版本直接比值](effect.csv)。六点七程序，预热一轮，正式七轮。
- [模型及状态](layout.csv) · [程序段](sections.csv) · [同任务依赖](dependency.csv) · [依赖汇总](dependency_summary.csv)。对齐字节与模型有效数据分列。

## BVI-DVC 分区

- [二次投影](cancellation.csv) · [写入规则](early_summary.csv) · [读出方向和共享](flex_cards.csv) · [逐配置](flex_summary.csv) · [量化尺度](high_cards.csv) · [尺度汇总](high_summary.csv) · [量化感知训练](qat_cards.csv) · [分配置](qat_summary.csv)。
- [定点检查](integer.csv) · [示例](example.csv) · [分量](lanes.csv) · [开发流预检](pre.csv) · [四点试跑](pilot_points.csv) · [试跑计时](pilot_time.csv) · [汇总](pilot_roll.csv)。
- [历史复核](bvi_points.csv) · [按片平均](bvi_summary.csv)。拟合 19 片、开发 4 片、复核 6 片。节省为正，单位是原文件百分点。无原视频重编码、编码计时、全帧或 DQ8 续跑。
'''
assert not any(f.exists()for f in pending)
insert(docs/'README.md','(atg_e10_mixed/sir_d6_29.md)','- 2026-12-30 · [SIR-D6-30　历史状态和当前观测的联合读出](atg_e10_mixed/sir_d6_30.md) · [短窗及分帧结果](results/atg_e10_mixed/sir_d6_30/README.md)')
insert(target/'README.md','(sir_d6_29.md)','2026-12-30 · [SIR-D6-30　同时构造读出与写回](sir_d6_30.md) · [短窗及分帧结果](../results/atg_e10_mixed/sir_d6_30/README.md)')
insert(docs/'results/README.md','(atg_e10_mixed/sir_d6_29/README.md)','- 2026-12-30 · [SIR-D6-30　同一表示的读出与写回](atg_e10_mixed/sir_d6_30/README.md)')
insert(directory/'README.md','(sir_d6_29/README.md)','2026-12-30 · [SIR-D6-30　Slim30、Byte30、Open30](sir_d6_30/README.md)')
insert(docs/'TS_Predictor_Experiment_Log.md','## 2026-12-30 · SIR-D6-29','''## 2026-12-30 · SIR-D6-30　当前观测与历史的联合读出

[理论与实现](atg_e10_mixed/sir_d6_30.md) · [核验与代价](results/atg_e10_mixed/sir_d6_30/README.md)。Slim30 通过同一观测量完成读出和写回，直接压紧读取四组向量。相对 Current 的短窗 6∶1∶1 BD-rate 为 LB −2.52123%、RA −1.72135%，比 Lean29 直接改善 0.11107%、0.09013%。六点解码 CPU 比例为 107.502%，有效模型 26,704 B。LB 单位额外时间收益为 567 的 94.89%，未达同一方案的综合目标。''')
def entry(n,s):
 r,=[v for v in tab30('bd_summary')if (v['label'],v['ref'],v['scope'])==(n,'Current',s)]
 return ' / '.join(f"{float(r['bd_'+c+'_pct']):.5f}"for c in ('y','u','v','611')).replace('-','−')
insert(docs/'TS_Predictor_Results_Ledger.md','## 2026-12-30 · SIR-D6-29','''## 2026-12-30 · SIR-D6-30 冻结短窗

重训练 Current 参考，固定决策整数写入、原生解码，QP 22、27、32、37。复用 1,628 个同窗参考点，三版各 44 点，4,272 帧次逐帧重建相同，无补点。单位为 %，按 Y / U / V / 6∶1∶1 列出。

|候选|LB_HIGH 七片 32 帧|RA_HIGH 四片 C 33 帧|
|---|---|---|
'''+''.join('|'+k+'|'+entry(k,'LB7')+'|'+entry(k,'RAC')+'|\n'for k in ('Slim30','Byte30','Open30'))+'''
[版本](results/atg_e10_mixed/sir_d6_30/catalog.csv) · [逐点](results/atg_e10_mixed/sir_d6_30/ctc.csv) · [逐片](results/atg_e10_mixed/sir_d6_30/bd.csv) · [逐 QP](results/atg_e10_mixed/sir_d6_30/qp.csv) · [校验](results/atg_e10_mixed/sir_d6_30/checks.csv)''')
for f,v in pending.items():
 if f==name or f.parent==z:assert not re.search(r'(/home/|/mnt/|/tmp/|password|api[_-]?key|secret)',v,re.I),f
 for url in re.findall(r'\]\(([^)]+)\)',v):
  if url.startswith('https://'):continue
  if f==name or f.parent==z or 'sir_d6_30'in url:assert (f.parent/url).resolve().is_file()or (f.parent/url).resolve() in pending,url
for f,v in pending.items():f.parent.mkdir(exist_ok=True,parents=True);put(f,v)
put(work30/'allow',''.join(v+'\n'for v in sorted(str(f.relative_to(m))for f in pending)))
print('documents',len(pending))
