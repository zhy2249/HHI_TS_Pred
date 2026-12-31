from twentynine import *
def git(*args):return subprocess.check_output(['git','-C',m,*args],text=True).strip()
assert git('rev-parse','HEAD')==git('rev-parse','origin/codex/atg-e10-mixed')=='e49bb396830b4ede72aed74dc5981b46e92d6cce'
assert git('branch','--show-current')=='codex/atg-e10-mixed'
assert not git('diff','--cached','--name-only')and not git('diff','--name-only')
pending={};target=docs/'atg_e10_mixed'
z=directory/'sir_d6_29';name=target/'sir_d6_29.md'
def insert(f,token,text):
 v=f.read_text();i=v.rfind('\n',0,v.index(token))+1;pending[f]=v[:i]+text+'\n\n'+v[i:]
h,rest=(pub29/'SIR-D6-29.md').read_text().split('\n',1)
pending[name]=h+'\n\n[验证索引](../results/atg_e10_mixed/sir_d6_29/README.md) · [四点结果](../results/atg_e10_mixed/sir_d6_29/bd_summary.csv) · [更换训练集](../results/atg_e10_mixed/sir_d6_29/sensitivity.csv) · [上轮](sir_d6_28.md)\n'+rest
for key in 'catalog cards checks packets panel ctc bd bd_summary qp qp_summary raw_rate time_points time_summary times drop unit effect stability negative sections layout bvi_points bvi_summary pre summary book_summary coupled_summary coupled_identity role conditional front_plan front_summary pace_summary merge_summary sensitivity split_plan split_ids split_points source_effect source_counts derivatives example lanes dependency dependency_summary'.split():
 pending[z/(key+'.csv')]=(tb29/(key+'.csv')).read_text()
pending[z/'README.md']='''# SIR-D6-29　直接使用已有读出量的在线适应

[研究报告](../../../atg_e10_mixed/sir_d6_29.md) · [程序身份](catalog.csv) · [版本参数](cards.csv) · [上轮](../sir_d6_28/README.md)

## 固定决策短窗

- [窗口](panel.csv) · [实际码量、PSNR 和重建校验](ctc.csv) · [单点码率](raw_rate.csv) · [逐片 BD-rate](bd.csv) · [等权平均](bd_summary.csv) · [单点替换](qp.csv) · [替换汇总](qp_summary.csv) · [删片敏感性](stability.csv)。直接积分，负数表示节码。单点替换不能相加。34 个参考版本沿用已核验的同窗结果。新增三版共 132 点。
- [算术轨迹](packets.csv) · [逐点摘要](checks.csv) · [标识拒绝](negative.csv)。每版 44 点，原生解码共 4,272 帧次。未重编码视频，未执行正式全帧或恢复 DQ8。
- [逐轮 CPU](times.csv) · [逐点](time_points.csv) · [汇总](time_summary.csv) · [删轮](drop.csv) · [单位收益](unit.csv) · [稳定性与直接速度比](effect.csv)。六点同核轮换，第 0 轮只预热。
- [参数、状态和操作数](layout.csv) · [程序段](sections.csv) · [同任务访问](dependency.csv) · [汇总](dependency_summary.csv)。状态另计。读表列 read 为增益及动态系数，实际还需计入衰减时的控制量。总读量为 write + control。
  
## 非 CTC 分析

- [逐帧传参](summary.csv) · [参数簿](book_summary.csv) · [联合表训练](coupled_summary.csv) · [整数身份](coupled_identity.csv)。传参启用与不启用均计费。正数表示额外节省，单位为原始文件百分点。
- [语法缺口](role.csv) · [单一条件](conditional.csv) · [可见信息对照](front_plan.csv) · [对照结果](front_summary.csv)。该诊断会运行旧教师，不能当作轻量候选。
- [反馈梯度](derivatives.csv) · [反馈训练](pace_summary.csv) · [取整和衰减](merge_summary.csv) · [开发流预检](pre.csv) · [实例](example.csv) · [逐维计算](lanes.csv)。V160、V161、V261 依次为 Lean29、Core29、Duo29。
- [训练规模](source_counts.csv) · [分组](split_plan.csv) · [片源归属](split_ids.csv) · [增益敏感性](sensitivity.csv) · [逐片](source_effect.csv) · [逐流](split_points.csv)。固定 Lite28，只重训 296 个部署增益，在 25 条开发流上离线评估，未据此修改冻结模型。
- [历史验证逐流](bvi_points.csv) · [按源平均](bvi_summary.csv)。6 个片源 35 条流。节省按原文件比特归一，正数为节省。不是 CTC BD-rate。
'''.replace('\n  \n','\n\n')
assert not any(f.exists()for f in pending)
insert(docs/'README.md','(atg_e10_mixed/sir_d6_28.md)','- 2026-12-30 · [SIR-D6-29　同一组读出权值的预测与在线适应](atg_e10_mixed/sir_d6_29.md) · [短窗和训练敏感性](results/atg_e10_mixed/sir_d6_29/README.md)')
insert(target/'README.md','(sir_d6_28.md)','2026-12-30 · [SIR-D6-29　把误差写入读出权值](sir_d6_29.md) · [短窗和训练敏感性](../results/atg_e10_mixed/sir_d6_29/README.md)')
insert(docs/'results/README.md','(atg_e10_mixed/sir_d6_28/README.md)','- 2026-12-30 · [SIR-D6-29　读出权值的在线适应](atg_e10_mixed/sir_d6_29/README.md)')
insert(directory/'README.md','(sir_d6_28/README.md)','2026-12-30 · [SIR-D6-29　Lean29、Core29、Duo29](sir_d6_29/README.md)')
insert(docs/'TS_Predictor_Experiment_Log.md','## 2026-12-30 · SIR-D6-28','''## 2026-12-30 · SIR-D6-29 同一读出权值的预测和在线适应

[数学和算法](atg_e10_mixed/sir_d6_29.md) · [验证和资源](results/atg_e10_mixed/sir_d6_29/README.md)。在既有 16 项读出中合并动态权值，保持一次点积和一次最终行映射。冻结主版 Lean29 在已有四点短窗相对 Current 的 6∶1∶1 BD-rate 为 LB −2.41299%、RA −1.63272%。对 Lite28 直接节码 0.08526%、0.13742%。六点时间 106.875%，同批 Lite28 为 106.807%。有效固定 23,768 B，较 Lite28 多 592 B 动态状态。新增 296 个增益更换训练片源后，两个半集在四个开发片源保留全量增量的约 86%～99%。这项敏感性检查不涉及重训底层模型或 CTC 选型。同一版本两种配置 3% 的目标未达到。''')
def entry(n,s):
 r,=[v for v in tab29('bd_summary')if (v['label'],v['ref'],v['scope'])==(n,'Current',s)]
 return ' / '.join(f"{float(r['bd_'+c+'_pct']):.5f}"for c in ('y','u','v','611')).replace('-','−')
insert(docs/'TS_Predictor_Results_Ledger.md','## 2026-12-30 · SIR-D6-28','''## 2026-12-30 · SIR-D6-29 冻结短窗

重训练 Current 参考，固定决策整数写入、原生解码，QP 22、27、32、37。复用 1,496 个同窗参考点，三版各 44 点，4,272 帧次逐帧重建相同，无补点。单位为 %，按 Y / U / V / 6∶1∶1 列出。

|候选|LB_HIGH 七片 32 帧|RA_HIGH 四片 C 33 帧|
|---|---|---|
'''+''.join('|'+k+'|'+entry(k,'LB7')+'|'+entry(k,'RAC')+'|\n'for k in ('Lean29','Core29','Duo29'))+'''
[版本](results/atg_e10_mixed/sir_d6_29/catalog.csv) · [逐点](results/atg_e10_mixed/sir_d6_29/ctc.csv) · [逐片](results/atg_e10_mixed/sir_d6_29/bd.csv) · [逐 QP](results/atg_e10_mixed/sir_d6_29/qp.csv) · [校验](results/atg_e10_mixed/sir_d6_29/checks.csv)''')
for f,v in pending.items():
 if f==name or f.parent==z:assert not re.search(r'(/home/|/mnt/|/tmp/|password|api[_-]?key|secret)',v,re.I),f
 for url in re.findall(r'\]\(([^)]+)\)',v):
  if url.startswith('https://'):continue
  if f==name or f.parent==z or 'sir_d6_29'in url:assert (f.parent/url).resolve().is_file()or (f.parent/url).resolve() in pending,url
for f,v in pending.items():f.parent.mkdir(exist_ok=True,parents=True);put(f,v)
put(work29/'allow',''.join(v+'\n'for v in sorted(str(f.relative_to(m))for f in pending)))
print('documents',len(pending))
