from twentyeight import *
def git(*args):return subprocess.check_output(['git','-C',m,*args],text=True).strip()
assert git('rev-parse','HEAD')=='71449752308723887ddddf28b2974c4067ea1025'
assert git('branch','--show-current')=='codex/atg-e10-mixed'
assert not git('diff','--cached','--name-only')and not git('diff','--name-only')
pending={};target=docs/'atg_e10_mixed'
z=directory/'sir_d6_28';name=target/'sir_d6_28.md'
def insert(f,token,text):
 v=f.read_text();i=v.rfind('\n',0,v.index(token))+1;pending[f]=v[:i]+text+'\n\n'+v[i:]
h,rest=(pub28/'SIR-D6-28.md').read_text().split('\n',1)
pending[name]=h+'\n\n[验证索引](../results/atg_e10_mixed/sir_d6_28/README.md) · [四点结果](../results/atg_e10_mixed/sir_d6_28/bd_summary.csv) · [软件计时](../results/atg_e10_mixed/sir_d6_28/time_summary.csv) · [上一轮](sir_d6_27.md)\n'+rest
for key in 'catalog cards checks packets panel ctc bd bd_summary qp qp_summary raw_rate time_points time_summary times drop unit effect stability memory negative frame_summary frame_points sections layout bvi_points bvi_summary example pre pre2 audit stock proof baseline autoregression projection pilot_roll raw_points raw_time raw_check round_plan round_roll cluster share_roll share_plan planned'.split():
 pending[z/(key+'.csv')]=(tb28/(key+'.csv')).read_text()
pending[z/'README.md']='''# SIR-D6-28　直接概率与单次仿射状态更新

[研究报告](../../../atg_e10_mixed/sir_d6_28.md) · [版本身份](catalog.csv) · [记录和模型](cards.csv) · [重构前](../sir_d6_27/README.md)

## 冻结短窗

- [样本身份](panel.csv) · [计费码量和分量](ctc.csv) · [实测单点](raw_rate.csv) · [逐片积分](bd.csv) · [平均](bd_summary.csv) · [单点替换](qp.csv) · [替换汇总](qp_summary.csv) · [删片](stability.csv)。重训练 Current、567、Joint27 等以相同窗口直接积分，BD-rate 负值较好。单点替换不能相加。
- [算术摘要](packets.csv) · [重建核验](checks.csv) · [错误信令](negative.csv) · [分图像](frame_points.csv) · [分图像汇总](frame_summary.csv)。复用 1,320 个参考点。新增四版 176 点、5,696 帧次。分图像增量相对 Joint27，按 Current 归一，正数为节省。
- [逐轮耗时](times.csv) · [逐点](time_points.csv) · [同配置](time_summary.csv) · [留一轮](drop.csv) · [相对 567 单位开销](unit.csv) · [直接对 567 及删轮敏感性](effect.csv)。正式短窗使用 R2 构建，七程序同核轮换。
- [固定参数](memory.csv) · [软件对象](layout.csv) · [程序段](sections.csv) · [原生编译和旁路](stock.csv) · [定点检查](proof.csv) · [重算实例](example.csv)。递推向量单列，保留 567 基础状态。

## BVI-DVC 分区

- [教师和基础项](baseline.csv) · [单步拟合](autoregression.csv) · [连续投影](projection.csv) · [单层原型](pilot_roll.csv) · [原型解码](raw_points.csv) · [原型记录](raw_time.csv) · [独立码流检查](raw_check.csv)。Raw28 是开发计时诊断，不能与主面板混用。
- [整数化配置](round_plan.csv) · [整数化重放](round_roll.csv) · [合并](cluster.csv) · [训练结构](planned.csv) · [编号](share_plan.csv) · [合并前后重放](share_roll.csv)。正数表示载荷节省，单位为原文件百分点。
- [R1 预检](pre.csv) · [R2 预检](pre2.csv) · [紧凑与展开](audit.csv) · [历史复核](bvi_points.csv) · [历史片源等权](bvi_summary.csv)。独立片源拟合、开发和复核，历史流只做增量检验。CTC 未参与本轮参数和结构选择。没有原视频重编码、编码计时、正式全帧或 DQ8 续跑。
'''
assert not any(f.exists()for f in pending)
insert(docs/'README.md','(atg_e10_mixed/sir_d6_27.md)','- 2026-12-30 · [SIR-D6-28　直接概率与单次仿射状态更新](atg_e10_mixed/sir_d6_28.md) · [分量与速度](results/atg_e10_mixed/sir_d6_28/README.md)')
insert(target/'README.md','(sir_d6_27.md)','2026-12-30 · [SIR-D6-28　常规位单次预测与提前更新](sir_d6_28.md) · [验证与成本](../results/atg_e10_mixed/sir_d6_28/README.md)')
insert(docs/'results/README.md','(atg_e10_mixed/sir_d6_27/README.md)','- 2026-12-30 · [SIR-D6-28　常规位单次预测](atg_e10_mixed/sir_d6_28/README.md)')
insert(directory/'README.md','(sir_d6_27/README.md)','2026-12-30 · [SIR-D6-28　Fork28、Wide28、Line28、Lite28](sir_d6_28/README.md)')
insert(docs/'TS_Predictor_Experiment_Log.md','## 2026-12-30 · SIR-D6-27','''## 2026-12-30 · SIR-D6-28 常规位单次预测与提前更新

[理论、实现和对照](atg_e10_mixed/sir_d6_28.md) · [实测与消融](results/atg_e10_mixed/sir_d6_28/README.md)。重构状态演化与计价，去掉多层概率修正、独立校准及逐位旁路预测。Line28 为冻结主候选，Lite28 为推荐保留的轻量版本。Lite28 相对 Current 短窗 6∶1∶1 为 LB −2.32959%、RA −1.49738%，同批六点时间 105.984%，Joint27 为 115.643%，567 为 105.575%。固定模型 23,156 B，递推状态 16 B。在同批样本上两种配置的单位额外时间与单位存储收益均超过 567。仍未同时达到两种配置 −3% 的目标。''')
def entry(n,s):
 r,=[v for v in tab28('bd_summary')if (v['label'],v['ref'],v['scope'])==(n,'Current',s)]
 return ' / '.join(f"{float(r['bd_'+c+'_pct']):.5f}"for c in ('y','u','v','611')).replace('-','−')
insert(docs/'TS_Predictor_Results_Ledger.md','## 2026-12-30 · SIR-D6-27','''## 2026-12-30 · SIR-D6-28 冻结短窗

重训练 Current 参考，固定决策整数重放、R2 原生解码，QP 22、27、32、37。复用 1,320 个参考点，四版各 44 点，5,696 帧次逐帧重建相同，无补点。单位为 %，按 Y / U / V / 6∶1∶1 列出。

|候选|LB_HIGH 七片 32 帧|RA_HIGH 四片 C 33 帧|
|---|---|---|
'''+''.join('|'+k+'|'+entry(k,'LB7')+'|'+entry(k,'RAC')+'|\n'for k in ('Fork28','Wide28','Line28','Lite28'))+'''
[版本](results/atg_e10_mixed/sir_d6_28/catalog.csv) · [逐点](results/atg_e10_mixed/sir_d6_28/ctc.csv) · [逐片](results/atg_e10_mixed/sir_d6_28/bd.csv) · [逐 QP](results/atg_e10_mixed/sir_d6_28/qp.csv) · [校验](results/atg_e10_mixed/sir_d6_28/checks.csv)''')
for f,v in pending.items():
 if f==name or f.parent==z:assert not re.search(r'(/home/|/mnt/|/tmp/|password|api[_-]?key|secret)',v,re.I),f
 for url in re.findall(r'\]\(([^)]+)\)',v):
  if url.startswith('https://'):continue
  if f==name or f.parent==z or 'sir_d6_28'in url:assert (f.parent/url).resolve().is_file()or (f.parent/url).resolve() in pending,url
for f,v in pending.items():f.parent.mkdir(exist_ok=True,parents=True);put(f,v)
put(work28/'allow',''.join(v+'\n'for v in sorted(str(f.relative_to(m))for f in pending)))
print('documents',len(pending))
