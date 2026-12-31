from eighteen import *
def git(*args):return subprocess.check_output(['git','-C',m,*args]).decode().strip()
assert git('rev-parse','HEAD')=='5822cab93878f7c3220218a5d33e7d6a32eacefc'
assert git('branch','--show-current')=='codex/atg-e10-mixed'
assert not git('diff','--cached','--name-only')and not git('diff','--name-only')
target=docs/'atg_e10_mixed';z=directory/'sir_d6_18';name=target/'sir_d6_18.md';pending={}
def insert(f,token,text):
 v=f.read_text();i=v.rfind('\n',0,v.index(token))+1;pending[f]=v[:i]+text+'\n\n'+v[i:]
head,tail=(pub18/'SIR-D6-18.md').read_text().split('\n',1)

pending[name]=head+'\n\n[四点直接对照](../results/atg_e10_mixed/sir_d6_18/bd_summary.csv) · [结果索引](../results/atg_e10_mixed/sir_d6_18/README.md) · [Pair17 基础方案](sir_d6_17.md)\n'+tail
for key in 'catalog panel ctc match raw_rate bd bd_summary qp qp_summary time_points time_summary times negative memory value567 ep bvi_charges bvi_bits point_differences sensitivity stability fee_total fee_points fee_clips fee_qp capacity sections states channel cards ranges inputs writes priors nibble alphabet actions first_avg updates_avg second_avg third_avg absorption_avg exactread_avg gradtest_avg iterated_avg paths_avg paths_clips v_iterate i_iterate v_gradients i_gradients precheck'.split():
 pending[z/(key+'.csv')]=(tb18/(key+'.csv')).read_text()
pending[z/'README.md']='''# SIR-D6-18　同一读出方向与紧凑状态转移

[数学与算法](../../../atg_e10_mixed/sir_d6_18.md) · [身份](catalog.csv) · [窗口](panel.csv) · [重建核对](match.csv) · [负例](negative.csv) · [BVI 开发预检](precheck.csv)

## 同窗四点

- [汇总](bd_summary.csv) · [逐片](bd.csv) · [逐点码量和 PSNR](ctc.csv) · [单点](raw_rate.csv) · [逐点对各基线](point_differences.csv)。BD-rate 为负表示节省。每版分别直接积分。
- [单 QP 替换](qp_summary.csv) · [逐片替换](qp.csv) · [剔除一片](stability.csv)。每次只替换一个点，结果不可相加。
- [原生时间](time_summary.csv) · [6 个工作点](time_points.csv) · [6 程序轮换与预热](times.csv) · [波动](sensitivity.csv) · [整套存储](memory.csv) · [控制器](cards.csv) · [状态](states.csv) · [程序分区](sections.csv) · [对 567 的单位资源效率](value567.csv)。
- [BVI 保留复核](bvi_charges.csv) · [逐点](bvi_bits.csv) · [对 Pair17 的直接增量](fee_total.csv) · [逐点增量](fee_points.csv) · [逐片](fee_clips.csv) · [QP](fee_qp.csv) · [同窗口 D4 等名义对照](capacity.csv)。正增量表示相对 Pair17 节省的比特数占 Current 码量的百分点。
- [位宽界](ranges.csv) · [旁路](ep.csv) · [任务增量](channel.csv)。位宽按冻结表的独立极值计算。

## 训练与开发

[输入](inputs.csv) · [四位输入](nibble.csv) · [整行](writes.csv) · [校准](priors.csv) · [分通道字典](alphabet.csv) · [共用字典](actions.csv)

| 对照范围 | 开发结果 |
|---|---|
| 单项 | [输入](first_avg.csv) · [整行写回](updates_avg.csv) · [通道和辅助数据](second_avg.csv) |
| 联合 | [初次压缩](third_avg.csv) · [控制与方向合并](absorption_avg.csv) · [未压缩对照](exactread_avg.csv) |
| 训练 | [梯度对照](gradtest_avg.csv) · [迭代重估](iterated_avg.csv) · [四位步长](v_gradients.csv) · [八位步长](i_gradients.csv) |
| 更新 | [四位训练](v_iterate.csv) · [八位训练](i_iterate.csv) · [开发集](paths_avg.csv) · [逐源](paths_clips.csv) |

g3、g9、g5 对应 Wave18、Byte18、Swift18。开发统计中 loss 和 byte 为正表示比 Pair17 增加名义费用或整数载荷。19 个片源拟合，4 个片源开发，6 个历史复核片源冻结后检查。CTC 沿用已有短窗，不参加模型选择。未重新搜索决策或测试正式全帧。'''
assert not any(f.exists()for f in pending)
insert(docs/'README.md','(atg_e10_mixed/sir_d6_17.md)','- 2026-12-30 · [SIR-D6-18　按未来读出共享状态转移，将静态校准并入主方向](atg_e10_mixed/sir_d6_18.md) · [冻结复核与效率](results/atg_e10_mixed/sir_d6_18/README.md)')
insert(target/'README.md','(sir_d6_17.md)','2026-12-30 · [SIR-D6-18　Wave18、Byte18 与 Swift18](sir_d6_18.md) · [四点结果](../results/atg_e10_mixed/sir_d6_18/bd_summary.csv)')
insert(docs/'results/README.md','(atg_e10_mixed/sir_d6_17/README.md)','- 2026-12-30 · [SIR-D6-18　方向合并与未来误差训练](atg_e10_mixed/sir_d6_18/README.md)')
insert(directory/'README.md','(sir_d6_17/README.md)','2026-12-30 · [SIR-D6-18　Wave18、Byte18 与 Swift18 的固定决策验证](sir_d6_18/README.md)')
insert(docs/'TS_Predictor_Experiment_Log.md','## 2026-12-30 · SIR-D6-17','''## 2026-12-30 · SIR-D6-18 紧凑字典与控制项合并

[研究报告](atg_e10_mixed/sir_d6_18.md) · [复核明细](results/atg_e10_mixed/sir_d6_18/README.md)。从联合状态的未来读出选择逐维写回规则，合并静态控制与主方向，在拟合时把未来预测误差传回输入向量。三版均保持 LB 七片均值超过 3% 节码，固定存储减少 25.64% 至 28.05%。整机提速小于一个百分点，RA 和单位资源收益仍有差距。''')
def entry(label,cfg):
 r,=[x for x in tab18('bd_summary') if x['ref']=='Current'and x['label']==label and x['scope']==cfg]
 return ' / '.join(f"{float(r[k]):.5f}" for k in ['bd_y_pct','bd_u_pct','bd_v_pct','bd_611_pct']).replace('-','−')
insert(docs/'TS_Predictor_Results_Ledger.md','## 2026-12-30 · SIR-D6-17','''## 2026-12-30 · SIR-D6-18 冻结短窗

重训练 Current 参考，QP 22、27、32、37，固定决策整数重放与原生解码。复用五组 220 点，新增三组 132 点、4,272 帧，无补点。下表依次为 Y / U / V / 6∶1∶1 BD-rate，单位 %。

|候选|LB_HIGH 七片 32 帧|RA_HIGH 四片 C 33 帧|
|---|---|---|
'''+''.join('|'+k+'|'+entry(k,'LB7')+'|'+entry(k,'RAC')+'|\n'for k in ['Wave18','Byte18','Swift18'])+'''
[程序](results/atg_e10_mixed/sir_d6_18/catalog.csv) · [逐点](results/atg_e10_mixed/sir_d6_18/ctc.csv) · [逐片](results/atg_e10_mixed/sir_d6_18/bd.csv) · [逐 QP 替换](results/atg_e10_mixed/sir_d6_18/qp.csv) · [六点原生时间](results/atg_e10_mixed/sir_d6_18/time_summary.csv)。D4 仅有同窗名义费用。BVI 未测 BD-rate，未测正式全帧及完整编码时间。''')
for f,v in pending.items():
 if f==name or f.parent==z:assert not re.search(r'(/home/|/mnt/|/tmp/|password|api[_-]?key|secret)',v,re.I),f
 for url in re.findall(r'\]\(([^)]+)\)',v):
  if url.startswith('https://'):continue
  if f==name or f.parent==z or 'sir_d6_18'in url:assert (f.parent/url).resolve().is_file()or (f.parent/url).resolve() in pending,url
for f,v in pending.items():f.parent.mkdir(exist_ok=True,parents=True);put(f,v)
put(work18/'allow',''.join(v+'\n'for v in sorted(str(f.relative_to(m))for f in pending)))
print('documents',len(pending))
