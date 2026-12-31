from twentyone import *
def git(*args):return subprocess.check_output(['git','-C',m,*args],text=True).strip()
assert git('rev-parse','HEAD')=='8e93ce32f63d9b652951962524854d41692092d8'
assert git('branch','--show-current')=='codex/atg-e10-mixed'
assert not git('diff','--cached','--name-only')and not git('diff','--name-only')
pending={}
target=docs/'atg_e10_mixed'
z=directory/'sir_d6_21';name=target/'sir_d6_21.md'
def insert(f,token,text):
 v=f.read_text();i=v.rfind('\n',0,v.index(token))+1;pending[f]=v[:i]+text+'\n\n'+v[i:]
h,rest=(pub21/'SIR-D6-21.md').read_text().split('\n',1)
pending[name]=h+'\n\n[结果索引](../results/atg_e10_mixed/sir_d6_21/README.md) · [同窗四点](../results/atg_e10_mixed/sir_d6_21/bd_summary.csv) · [Wave18](sir_d6_18.md) · [基础表压缩](sir_d6_20.md)\n'+rest
for key in 'catalog panel ctc match raw_rate bd bd_summary qp qp_summary time_points time_summary times negative memory ep bvi_charges bvi_bits sensitivity stability value567 phase phase_points phase_clips phase_qp interaction interaction_points exposure roles sections precheck cards lines_summary Line21_points Line21_native sketch split signs grid_summary law_plans law_summary gap_law path_fit shared_plans shared_summary shared_sources order mix_summary mix_sources'.split():
 pending[z/(key+'.csv')]=(tb21/(key+'.csv')).read_text()
pending[z/'README.md']='''# SIR-D6-21　两种基础表与两种终点更新的交叉比较

[理论与实现](../../../atg_e10_mixed/sir_d6_21.md) · [程序身份](catalog.csv) · [模型身份](cards.csv) · [原窗口](panel.csv) · [重建核验](match.csv) · [负例](negative.csv)

## 冻结后短窗

- [四点汇总](bd_summary.csv) · [逐片](bd.csv) · [实际码量和 PSNR](ctc.csv) · [单点](raw_rate.csv) · [每次剔除一片](stability.csv) · [单个 QP 替换](qp_summary.csv) · [逐片替换](qp.csv)。直接对各基线计算。BD-rate 越负越好。QP 替换结果不可相加。
- [时间汇总](time_summary.csv) · [逐点](time_points.csv) · [完整轮换](times.csv) · [删轮范围](sensitivity.csv) · [固定和动态资源](memory.csv) · [相对 567](value567.csv) · [编译后段大小](sections.csv)。336 条计时含预热，正式比较 7 轮。
- [增量](phase.csv) · [逐点](phase_points.csv) · [逐源](phase_clips.csv) · [QP](phase_qp.csv) · [交互](interaction.csv) · [逐点交互](interaction_points.csv) · [行变化](exposure.csv) · [任务费用](roles.csv) · [旁路](ep.csv)。增量中以正数表示相对所列基线的额外节省。check 与 ctc 分开统计。
- [历史复核](bvi_charges.csv) · [逐 BVI 流](bvi_bits.csv) · [开发预检](precheck.csv)。BVI 不计算正式 BD-rate。19 个拟合片源与 4 个开发片源分离，另 6 个片源用作历史复核。CTC 只用于冻结后检验。

## 数学假设与消融

| 问题 | 记录 |
|---|---|
| 读出与写回的共同信息 | [二次估计](sketch.csv) · [有符号选择](split.csv) · [固定分组](signs.csv) · [整数对照](grid_summary.csv) |
| 八行系数的精确表示 | [插值对照](lines_summary.csv) · [等价版时间](Line21_points.csv) · [时间原值](Line21_native.csv) |
| 单次写回为何高估 | [参数](law_plans.csv) · [整数代价](law_summary.csv) · [误差分解](gap_law.csv) |
| 同一参数重复使用 | [完整路径](path_fit.csv) · [计划](shared_plans.csv) · [开发对照](shared_summary.csv) · [逐源](shared_sources.csv) · [排序](order.csv) |
| 作用与资源取舍 | [基础表和终点交叉](mix_summary.csv) · [逐源](mix_sources.csv) |

离线组合的基础表编号 0、10、18 分别代表原 Z4、266 表和 168 表。更新编号 −1、1、5、9 分别为 Wave18、总分、两小计、两小计加组偏置。未重新编码视频，未开展正式全帧或服务器测试。'''
assert not any(f.exists()for f in pending)
insert(docs/'README.md','(atg_e10_mixed/sir_d6_20.md)','- 2026-12-30 · [SIR-D6-21　同一组条件同时指导当前读出与历史更新](atg_e10_mixed/sir_d6_21.md) · [四版对照](results/atg_e10_mixed/sir_d6_21/README.md)')
insert(target/'README.md','(sir_d6_20.md)','2026-12-30 · [SIR-D6-21　共享表响应和有序路径拟合](sir_d6_21.md) · [四点与时间](../results/atg_e10_mixed/sir_d6_21/README.md)')
insert(docs/'results/README.md','(atg_e10_mixed/sir_d6_20/README.md)','- 2026-12-30 · [SIR-D6-21　四版固定决策短窗与七程序计时](atg_e10_mixed/sir_d6_21/README.md)')
insert(directory/'README.md','(sir_d6_20/README.md)','2026-12-30 · [SIR-D6-21　Sum21、Split21、Thin21 与 Share21](sir_d6_21/README.md)')
insert(docs/'TS_Predictor_Experiment_Log.md','## 2026-12-30 · SIR-D6-20','''## 2026-12-30 · SIR-D6-21 共享表响应和全路径误差

[研究报告](atg_e10_mixed/sir_d6_21.md) · [结果与消融](results/atg_e10_mixed/sir_d6_21/README.md)。按已知条件分配表响应，利用两个小计服务当前读出和后续状态。沿完整语法路径计入不同写回间的交叉项，纠正独立近似过于乐观的问题。Split21 相对 Wave18 各短窗曲线都略有改善，Thin21 固定存储最低。原生计时没有显示整体提速。RA 和单位资源收益仍有明显差距。''')
def entry(n,s):
 r,=[v for v in tab21('bd_summary')if (v['label'],v['ref'],v['scope'])==(n,'Current',s)]
 return ' / '.join(f"{float(r['bd_'+c+'_pct']):.5f}" for c in ('y','u','v','611')).replace('-','−')
insert(docs/'TS_Predictor_Results_Ledger.md','## 2026-12-30 · SIR-D6-20','''## 2026-12-30 · SIR-D6-21 冻结短窗

原始重训练 Current 参考，QP 22、27、32、37，固定决策整数重放，实际码流与逐帧原生解码核对。复用 6 组 264 点，新增 4 组 176 点、5,696 帧，无补点。以下为 Y / U / V / 6∶1∶1 BD-rate，单位 %。

|候选|LB_HIGH 七片 32 帧|RA_HIGH 四片 C 33 帧|
|---|---|---|
'''+''.join('|'+k+'|'+entry(k,'LB7')+'|'+entry(k,'RAC')+'|\n'for k in ('Sum21','Split21','Thin21','Share21'))+'''
[版本](results/atg_e10_mixed/sir_d6_21/catalog.csv) · [逐点](results/atg_e10_mixed/sir_d6_21/ctc.csv) · [逐片](results/atg_e10_mixed/sir_d6_21/bd.csv) · [逐 QP 替换](results/atg_e10_mixed/sir_d6_21/qp.csv) · [六点计时](results/atg_e10_mixed/sir_d6_21/time_summary.csv)。BVI 及 Line21 未测独立四点曲线，未测正式全帧或完整编码时间。''')
for f,v in pending.items():
 if f==name or f.parent==z:assert not re.search(r'(/home/|/mnt/|/tmp/|password|api[_-]?key|secret)',v,re.I),f
 for url in re.findall(r'\]\(([^)]+)\)',v):
  if url.startswith('https://'):continue
  if f==name or f.parent==z or 'sir_d6_21'in url:assert (f.parent/url).resolve().is_file()or (f.parent/url).resolve() in pending,url
for f,v in pending.items():f.parent.mkdir(exist_ok=True,parents=True);put(f,v)
put(work21/'allow',''.join(v+'\n'for v in sorted(str(f.relative_to(m))for f in pending)))
print('documents',len(pending))
