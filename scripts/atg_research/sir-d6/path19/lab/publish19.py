from nineteen import *
def git(*args):return subprocess.check_output(['git','-C',m,*args]).decode().strip()
assert git('rev-parse','HEAD')=='405f1f54191a5cc334fa6144ee4e3484d644c31b'
assert git('branch','--show-current')=='codex/atg-e10-mixed'
assert not git('diff','--cached','--name-only')and not git('diff','--name-only')
target=docs/'atg_e10_mixed';z=directory/'sir_d6_19';name=target/'sir_d6_19.md';pending={}
def insert(f,token,text):
 v=f.read_text();i=v.rfind('\n',0,v.index(token))+1;pending[f]=v[:i]+text+'\n\n'+v[i:]
head,tail=(pub19/'SIR-D6-19.md').read_text().split('\n',1)

pending[name]=head+'\n\n[四点直接对照](../results/atg_e10_mixed/sir_d6_19/bd_summary.csv) · [结果索引](../results/atg_e10_mixed/sir_d6_19/README.md) · [Wave18 基础方案](sir_d6_18.md)\n'+tail
for key in 'catalog panel ctc match raw_rate bd bd_summary qp qp_summary time_points time_summary times negative memory ep bvi_charges bvi_bits sensitivity stability by_phase phase_points phase_roles efficiency policies units impact_average impact_clips preserve_average preserve_clips timing timing_points timing_summary precheck diagnosis traffic Shared19_points Shared19_native'.split():
 pending[z/(key+'.csv')]=(tb19/(key+'.csv')).read_text()
pending[z/'README.md']='''# SIR-D6-19　入口预测与状态传递

[理论、实现和边界](../../../atg_e10_mixed/sir_d6_19.md) · [程序身份](catalog.csv) · [窗口](panel.csv) · [重建核验](match.csv) · [错误标识](negative.csv)

## 同窗四点

- [汇总](bd_summary.csv) · [逐片](bd.csv) · [逐点码率及 PSNR](ctc.csv) · [单点比较](raw_rate.csv) · [每次剔除一片](stability.csv) · [单 QP 替换](qp_summary.csv) · [逐片替换](qp.csv)。按片名等权。负数表示节省。单点替换互不可加。
- [完整解码时间](time_summary.csv) · [逐点](time_points.csv) · [八轮及预热](times.csv) · [顺序与波动](sensitivity.csv) · [有效模型](memory.csv) · [相对 567 的效率](efficiency.csv)。
- [入口和后续状态的影响](by_phase.csv) · [逐点](phase_points.csv) · [逐任务](phase_roles.csv) · [旁路事件](ep.csv)。名义费用正数表示比 Wave18 增加，文件计费另列。select 只记录开发载荷。
- [BVI 35 条历史流](bvi_charges.csv) · [BVI 逐点](bvi_bits.csv) · [冻结前预检](precheck.csv)。BVI 实际节码正数表示节省，不等同于短窗四点。

## 开发集

[任务调用](traffic.csv) · [拟合排序](units.csv) · [入口掩码](policies.csv) · [干预汇总](diagnosis.csv)

| 范围 | 汇总 | 逐片或逐点 |
|---|---|---|
| 只替换行和删除路径 | [费用](impact_average.csv) | [按片源](impact_clips.csv) |
| 保留传递 | [费用](preserve_average.csv) | [按片源](preserve_clips.csv) |
| 预测程序 | [时间](timing_summary.csv) | [逐点](timing_points.csv) · [原值](timing.csv) |
| 接口对照 | [同码流](Shared19_points.csv) | [原值](Shared19_native.csv) |

Gate19 是 preserve 中的 13。两个干预程序对应的数字意义见报告第四节。预测程序只包含预测、更新和轨迹访问。接口对照使用不变的 Wave18 码流，未合并至 Gate19。没有重新编码视频或进行正式全帧测试。'''
assert not any(f.exists()for f in pending)
insert(docs/'README.md','(atg_e10_mixed/sir_d6_18.md)','- 2026-12-30 · [SIR-D6-19　路径入口的概率选择与后续状态传递](atg_e10_mixed/sir_d6_19.md) · [冻结复核与效率](results/atg_e10_mixed/sir_d6_19/README.md)')
insert(target/'README.md','(sir_d6_18.md)','2026-12-30 · [SIR-D6-19　Gate19](sir_d6_19.md) · [四点结果](../results/atg_e10_mixed/sir_d6_19/bd_summary.csv)')
insert(docs/'results/README.md','(atg_e10_mixed/sir_d6_18/README.md)','- 2026-12-30 · [SIR-D6-19　状态传播与入口简化](atg_e10_mixed/sir_d6_19/README.md)')
insert(directory/'README.md','(sir_d6_18/README.md)','2026-12-30 · [SIR-D6-19　Gate19 的固定决策验证](sir_d6_19/README.md)')
insert(docs/'TS_Predictor_Experiment_Log.md','## 2026-12-30 · SIR-D6-18','''## 2026-12-30 · SIR-D6-19 保留路径入口的条件转移

[研究报告](atg_e10_mixed/sir_d6_19.md) · [复核明细](results/atg_e10_mixed/sir_d6_19/README.md)。对低散度的路径入口保留后续需要的状态信息。局部预测速度提高约 5%，同窗原生计时未显示提速。Gate19 相对 Wave18 在 LB、RA 的四点直接比较均有小幅损失。继续保留 Wave18 作为主要参考，Gate19 用于研究如何复用条件和分离状态价值。''')
def entry(label,cfg):
 r,=[x for x in tab19('bd_summary') if x['ref']=='Current'and x['label']==label and x['scope']==cfg]
 return ' / '.join(f"{float(r[k]):.5f}" for k in ['bd_y_pct','bd_u_pct','bd_v_pct','bd_611_pct']).replace('-','−')
insert(docs/'TS_Predictor_Results_Ledger.md','## 2026-12-30 · SIR-D6-18','''## 2026-12-30 · SIR-D6-19 冻结短窗

重训练 Current 参考，QP 22、27、32、37，固定决策整数重放与原生解码。复用六组 264 点，新增一组 44 点、1,424 帧，无补点。下表依次为 Y / U / V / 6∶1∶1 BD-rate，单位 %。

|候选|LB_HIGH 七片 32 帧|RA_HIGH 四片 C 33 帧|
|---|---|---|
'''+''.join('|'+k+'|'+entry(k,'LB7')+'|'+entry(k,'RAC')+'|\n'for k in ['Gate19'])+'''
[程序](results/atg_e10_mixed/sir_d6_19/catalog.csv) · [逐点](results/atg_e10_mixed/sir_d6_19/ctc.csv) · [逐片](results/atg_e10_mixed/sir_d6_19/bd.csv) · [逐 QP 替换](results/atg_e10_mixed/sir_d6_19/qp.csv) · [六点原生时间](results/atg_e10_mixed/sir_d6_19/time_summary.csv)。D4 仅有同窗名义费用。BVI 未测 BD-rate，未测正式全帧及完整编码时间。''')
for f,v in pending.items():
 if f==name or f.parent==z:assert not re.search(r'(/home/|/mnt/|/tmp/|password|api[_-]?key|secret)',v,re.I),f
 for url in re.findall(r'\]\(([^)]+)\)',v):
  if url.startswith('https://'):continue
  if f==name or f.parent==z or 'sir_d6_19'in url:assert (f.parent/url).resolve().is_file()or (f.parent/url).resolve() in pending,url
for f,v in pending.items():f.parent.mkdir(exist_ok=True,parents=True);put(f,v)
put(work19/'allow',''.join(v+'\n'for v in sorted(str(f.relative_to(m))for f in pending)))
print('documents',len(pending))
