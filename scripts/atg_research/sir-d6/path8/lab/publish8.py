from eight import *
def git(*args):return subprocess.check_output(['git','-C',m,*args]).decode().strip()
assert git('rev-parse','HEAD')=='6f32dd8861c9bc70a15f84ad7b0cc238d68a8c09'
assert git('branch','--show-current')=='codex/atg-e10-mixed'
assert not git('diff','--cached','--name-only') and not git('diff','--name-only')
target=docs/'atg_e10_mixed';z=directory/'sir_d6_08';name=target/'sir_d6_08.md';pending={}
def insert(f,token,text):
 v=f.read_text();i=v.rfind('\n',0,v.index(token))+1;pending[f]=v[:i]+text+'\n\n'+v[i:]
head,tail=(pub8/'SIR-D6-08.md').read_text().split('\n',1)
pending[name]=head+'\n\n[直接四点](../results/atg_e10_mixed/sir_d6_08/bd_summary.csv) · [结果索引](../results/atg_e10_mixed/sir_d6_08/README.md) · [Edge4](sir_d6_07.md) · [与 567 比较](../results/atg_e10_mixed/sir_d6_08/value567.csv)\n'+tail
for key in 'catalog panel ctc match raw_rate bd bd_summary qp qp_summary time_points time_summary times negative memory value567 ep bvi_charges bvi_bits point_differences sensitivity stability traffic task_gain fee_total fee_points8 fee_clips fee_qp capacity8 ctx_points ctx_overlap ctx_roll ctx_interaction fee_summary wave_eval ad_summary relay_summary pressure fit_summary price_sweep union_roll spaces supports contrast_roll ablate_points ablate_summary'.split():
 pending[z/(key+'.csv')]=(tb8/(key+'.csv')).read_text()
pending[z/'README.md']='''# SIR-D6-08　Proj1 与 Proj4

[推导、手算例与研究边界](../../../atg_e10_mixed/sir_d6_08.md) · [程序与方法](catalog.csv) · [输入点及起点](panel.csv) · [逐点核验摘要](match.csv) · [标识错配](negative.csv)

## 四点及资源

- [原始码量与参考 PSNR](ctc.csv) · [逐片曲线](bd.csv) · [平均](bd_summary.csv) · [逐片单 QP 替换](qp.csv) · [替换平均](qp_summary.csv) · [同比例点](raw_rate.csv) · [对照点差](point_differences.csv) · [每次删一片](stability.csv)。LB7 含 LBC、LBE，RAC 仅同名四片 C。计费去除 SEI，保留身份信令。负 BD-rate 表示节省。单点替换不能相加。
- [解码时间](time_summary.csv) · [逐点](time_points.csv) · [逐轮](times.csv) · [波动](sensitivity.csv) · [存储](memory.csv) · [567 归一效率](value567.csv) · [访问与限幅](traffic.csv) · [旁路](ep.csv)。cycle 0 排除。用每个配置三个固定计时点作解码成本估计。单位时间和单位存储收益各以 567 为 100%。3% 等比例值是参考，不代表实测。内存表以 B 计，567 使用同格式估算。其它对象列只给出相对原宿主的新增部分。
- [费用来源](fee_total.csv) · [逐点费用](fee_points8.csv) · [片源](fee_clips.csv) · [QP](fee_qp.csv) · [分支](task_gain.csv) · [A4 与 D4 历史同窗名义对照](capacity8.csv)。whole 为相对 Current 的同点节省，其他增量相对 Edge4。以对应 Current 文件比特为分母，首帧和后续为名义值。CTC 的去 SEI 码量与 BVI 的含 SEI 文件分开计。分支只反映费用发生位置。

## 非 CTC 拟合和验证

- [BVI 整数重放](bvi_charges.csv) · [逐流](bvi_bits.csv) · [冻结后消融](ablate_summary.csv) · [消融逐点](ablate_points.csv)。19 片源拟合、4 片源开发、6 片源历史复核。复核共 35 流。BVI 不报告 BD-rate，正值有利。over_cell 和 over_haar 是相同资源下对普通地址重选及仅开放单项差异重选的名义增量，未再次使用复核源调参。
- [原上下文各点](ctx_points.csv) · [更新方式](ctx_roll.csv) · [交互](ctx_interaction.csv) · [逐片重叠](ctx_overlap.csv)。只用八条既有 BVI 开发短流，保持原始算术读取，分支各自推进。未向未来帧写回反事实初始化。
- [价格](fee_summary.csv) · [符号高阶关系](wave_eval.csv) · [表地址](ad_summary.csv) · [状态数量](relay_summary.csv) · [路径计价](price_sweep.csv) · [反馈方式](pressure.csv) · [旧地址竞争](union_roll.csv)。预筛为开发诊断，均不等同于短窗结果。
- [二部图支撑](supports.csv) · [差异读出](contrast_roll.csv) · [资源分配](spaces.csv) · [开发同资源比较](fit_summary.csv)。span 44、48、52 依次开放普通地址、单条件差异和双条件纯交互。使用同一预算分别训练。Proj1 为编号 7，Proj4 为编号 17。
'''
assert not any(f.exists()for f in pending)
insert(docs/'README.md','(atg_e10_mixed/sir_d6_07.md)','- 2026-12-29 · [SIR-D6-08　条件投影和误差反馈](atg_e10_mixed/sir_d6_08.md) · [费用、消融和资源明细](results/atg_e10_mixed/sir_d6_08/README.md)')
insert(target/'README.md','(sir_d6_07.md)','2026-12-29 · [SIR-D6-08　Proj1 和 Proj4](sir_d6_08.md) · [直接四点](../results/atg_e10_mixed/sir_d6_08/bd_summary.csv)')
insert(docs/'results/README.md','(atg_e10_mixed/sir_d6_07/README.md)','- 2026-12-29 · [SIR-D6-08　投影复核与 567 效率对照](atg_e10_mixed/sir_d6_08/README.md)')
insert(directory/'README.md','(sir_d6_07/README.md)','2026-12-29 · [SIR-D6-08　条件差异计数与路径更新](sir_d6_08/README.md)')
insert(docs/'TS_Predictor_Experiment_Log.md','## 2026-12-29 · SIR-D6-07','''## 2026-12-29 · SIR-D6-08 条件差异计数与路径反馈

[公开数学依据、独立推导及对照](atg_e10_mixed/sir_d6_08.md) · [结果索引](results/atg_e10_mixed/sir_d6_08/README.md)。用训练曲率分离公共项、单项与交互，按路径更新有限状态。交互在小预算有效。允许普通地址重选后，35 流名义增量明显缩小。两方案对 Edge4 有直接四点节省，单位额外解码时间与单位模型存储收益仍低于 567。按更新后的目标，LB 七片四点平均达到 −3% 后立即重点优化性价比，不必等待 RA 达标。保持原始上下文反馈为独立储备。''')
def entry(label,cfg):
 r,=[x for x in tab8('bd_summary') if x['ref']=='Current'and x['label']==label and x['scope']==cfg]
 return ' / '.join(f"{float(r[k]):.5f}" for k in ['bd_y_pct','bd_u_pct','bd_v_pct','bd_611_pct']).replace('-','−')
insert(docs/'TS_Predictor_Results_Ledger.md','## 2026-12-29 · SIR-D6-07','''## 2026-12-29 · SIR-D6-08 冻结短窗

重训练 Current 参考，QP 22、27、32、37，固定决策整数重放与原生解码。五组 220 条历史记录，新增两组 88 条、2,848 帧，未补点。下表为 Y / U / V / 6∶1∶1 BD-rate，单位 %。

|候选|LB_HIGH 七片 32 帧|RA_HIGH 四片 C 33 帧|
|---|---|---|
'''+''.join('|'+k+'|'+entry(k,'LB7')+'|'+entry(k,'RAC')+'|\n'for k in ('Proj1','Proj4'))+'''
[版本](results/atg_e10_mixed/sir_d6_08/catalog.csv) · [逐点](results/atg_e10_mixed/sir_d6_08/ctc.csv) · [逐片](results/atg_e10_mixed/sir_d6_08/bd.csv) · [逐 QP 替换](results/atg_e10_mixed/sir_d6_08/qp.csv) · [解码计时](results/atg_e10_mixed/sir_d6_08/time_summary.csv)。D4 仅复用历史同窗名义费用，BVI 文件重放未计算 BD-rate，未测全编码器。''')
for f,v in pending.items():
 if f==name or f.parent==z:assert not re.search(r'(/home/|/mnt/|/tmp/|password|api[_-]?key|secret)',v,re.I),f
 for url in re.findall(r'\]\(([^)]+)\)',v):
  if url.startswith('https://'):continue
  if f==name or f.parent==z or 'sir_d6_08' in url:
   assert (f.parent/url).resolve().is_file() or (f.parent/url).resolve() in pending,url
for f,v in pending.items():f.parent.mkdir(exist_ok=True,parents=True);put(f,v)
put(work8/'allow',''.join(v+'\n'for v in sorted(str(f.relative_to(m))for f in pending)))
print('documents',len(pending))
