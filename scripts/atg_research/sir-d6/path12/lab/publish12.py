from twelve import *
def git(*args):return subprocess.check_output(['git','-C',m,*args]).decode().strip()
assert git('rev-parse','HEAD')=='6e4dacece06530f8ffdbdc2ab23dd45bb573b20f'
assert git('branch','--show-current')=='codex/atg-e10-mixed'
assert not git('diff','--cached','--name-only') and not git('diff','--name-only')
target=docs/'atg_e10_mixed';z=directory/'sir_d6_12';name=target/'sir_d6_12.md';pending={}
def insert(f,token,text):
 v=f.read_text();i=v.rfind('\n',0,v.index(token))+1;pending[f]=v[:i]+text+'\n\n'+v[i:]
head,tail=(pub12/'SIR-D6-12.md').read_text().split('\n',1)
pending[name]=head+'\n\n[直接四点](../results/atg_e10_mixed/sir_d6_12/bd_summary.csv) · [结果索引](../results/atg_e10_mixed/sir_d6_12/README.md) · [Pulse8](sir_d6_11.md) · [与 567 比较](../results/atg_e10_mixed/sir_d6_12/value567.csv)\n'+tail
for key in 'catalog panel ctc match raw_rate bd bd_summary qp qp_summary time_points time_summary times negative memory value567 ep bvi_charges bvi_bits point_differences sensitivity stability traffic fee_total fee_points fee_clips fee_qp capacity sections split load captures residual_budget verification lag_comp lag_clip link_score ml_test sign_test curves'.split():
 pending[z/(key+'.csv')]=(tb12/(key+'.csv')).read_text()
pending[z/'README.md']='''# SIR-D6-12　Axis4 与 Axis8

[理论、算法和实验](../../../atg_e10_mixed/sir_d6_12.md) · [身份清单](catalog.csv) · [输入窗口](panel.csv) · [符号来源](captures.csv) · [核验](match.csv) · [身份负例](negative.csv)

## 实际码量与复杂度

- [汇总](bd_summary.csv) · [四点直接积分](bd.csv) · [配置差异](split.csv) · [实际码率及 PSNR](ctc.csv) · [单点](raw_rate.csv) · [各基准差异](point_differences.csv)。固定决策算术写出和原生解码，负 BD-rate 有利。
- [逐 QP 汇总](qp_summary.csv) · [逐片逐 QP 替换](qp.csv) · [去片敏感性](stability.csv)。一次仅替换一个实测点。
- [解码时间](time_summary.csv) · [六个工作点](time_points.csv) · [五轮及预热](times.csv) · [计时波动](sensitivity.csv) · [存储](memory.csv) · [程序分区](sections.csv) · [567 归一效率](value567.csv)。Axis4 无同批 Pulse4 计时。
- [BVI 35 流](bvi_charges.csv) · [完整文件](bvi_bits.csv) · [已核验事件](verification.csv) · [访问](load.csv) · [逐点负担](traffic.csv) · [旁路转入](ep.csv)。
- [匹配基线](fee_total.csv) · [分片](fee_clips.csv) · [逐点](fee_points.csv) · [QP](fee_qp.csv) · [名义与整数差异](residual_budget.csv) · [历史能力](capacity.csv)。Axis8 对 Pulse8，Axis4 对 Pulse4，正为占 Current 的节省百分点。BVI 文件含 SEI，CTC 不含。

## 验证与消融

[原上下文多尺度检验](curves.csv) · [方向初筛](sign_test.csv) · [联合回归](ml_test.csv) · [符号和幅值通道](link_score.csv) · [方向与缓存](lag_comp.csv) · [逐开发片源](lag_clip.csv)。

拟合和开发均按原 BVI 片源分组。最终冻结的 Axis8 采用 k=1、b=9，Axis4 采用 k=0、b=8。b 是索引位数。k=3～5 只用幅值调制项，k=0～2 采用两项联合。二阶估计、名义费用和四点实测曲线分开记录。'''
assert not any(f.exists()for f in pending)
insert(docs/'README.md','(atg_e10_mixed/sir_d6_11.md)','- 2026-12-29 · [SIR-D6-12　直传符号与相对位置](atg_e10_mixed/sir_d6_12.md) · [四点、同核复核与消融](results/atg_e10_mixed/sir_d6_12/README.md)')
insert(target/'README.md','(sir_d6_11.md)','2026-12-29 · [SIR-D6-12　Axis4 和 Axis8](sir_d6_12.md) · [直接四点](../results/atg_e10_mixed/sir_d6_12/bd_summary.csv)')
insert(docs/'results/README.md','(atg_e10_mixed/sir_d6_11/README.md)','- 2026-12-29 · [SIR-D6-12　直传符号的独立增量与成本](atg_e10_mixed/sir_d6_12/README.md)')
insert(directory/'README.md','(sir_d6_11/README.md)','2026-12-29 · [SIR-D6-12　冻结模型和工程性价比](sir_d6_12/README.md)')
insert(docs/'TS_Predictor_Experiment_Log.md','## 2026-12-29 · SIR-D6-11','''## 2026-12-29 · SIR-D6-12 直传符号的因果预测

[理论与实际短窗](atg_e10_mixed/sir_d6_12.md) · [结果索引](results/atg_e10_mixed/sir_d6_12/README.md)。在两个原等概率任务上按方向累计已解符号的乘积。Axis8 和 Axis4 分别对 Pulse8 和 Pulse4 直接积分，两种配置都改善。Axis8 的 LB 七片仍未达到 −3%。首帧贡献较高，未外推全帧收益。''')
def entry(label,cfg):
 r,=[x for x in tab12('bd_summary') if x['ref']=='Current'and x['label']==label and x['scope']==cfg]
 return ' / '.join(f"{float(r[k]):.5f}" for k in ['bd_y_pct','bd_u_pct','bd_v_pct','bd_611_pct']).replace('-','−')
insert(docs/'TS_Predictor_Results_Ledger.md','## 2026-12-29 · SIR-D6-11','''## 2026-12-29 · SIR-D6-12 冻结短窗

重训练 Current 参考，QP 22、27、32、37，固定决策整数重放与原生解码。五组 220 条历史记录，新增两组 88 条、2,848 帧，无补点。下表为 Y / U / V / 6∶1∶1 BD-rate，单位 %。

|候选|LB_HIGH 七片 32 帧|RA_HIGH 四片 C 33 帧|
|---|---|---|
'''+''.join('|'+k+'|'+entry(k,'LB7')+'|'+entry(k,'RAC')+'|\n'for k in ['Axis4','Axis8'])+'''
[程序](results/atg_e10_mixed/sir_d6_12/catalog.csv) · [逐点](results/atg_e10_mixed/sir_d6_12/ctc.csv) · [逐片](results/atg_e10_mixed/sir_d6_12/bd.csv) · [逐 QP 替换](results/atg_e10_mixed/sir_d6_12/qp.csv) · [原生时间](results/atg_e10_mixed/sir_d6_12/time_summary.csv)。D4 仅有同窗名义费用，BVI 样本未测 BD-rate，未测全编码器。''')
for f,v in pending.items():
 if f==name or f.parent==z:assert not re.search(r'(/home/|/mnt/|/tmp/|password|api[_-]?key|secret)',v,re.I),f
 for url in re.findall(r'\]\(([^)]+)\)',v):
  if url.startswith('https://'):continue
  if f==name or f.parent==z or 'sir_d6_12'in url:assert (f.parent/url).resolve().is_file() or (f.parent/url).resolve() in pending,url
for f,v in pending.items():f.parent.mkdir(exist_ok=True,parents=True);put(f,v)
put(work12/'allow',''.join(v+'\n'for v in sorted(str(f.relative_to(m))for f in pending)))
print('documents',len(pending))
