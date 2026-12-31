from thirtytwo import *
from verify32 import verify
def git(*args):return subprocess.check_output(['git','-C',m,*args],text=True).strip()
assert git('rev-parse','HEAD')==git('rev-parse','origin/codex/atg-e10-mixed')=='af58a5121441259d8dcf037dbed0c48ed34729a9'
assert git('branch','--show-current')=='codex/atg-e10-mixed'
assert not git('diff','--cached','--name-only')and not git('diff','--name-only')
verify()
pending={};target=docs/'atg_e10_mixed'
z=directory/'sir_d6_32';name=target/'sir_d6_32.md'
def insert(f,token,text):
 v=f.read_text();i=v.rfind('\n',0,v.index(token))+1;pending[f]=v[:i]+text+'\n\n'+v[i:]
h,rest=(pub32/'SIR-D6-32.md').read_text().split('\n',1)
pending[name]=h+'\n\n[验证索引](../results/atg_e10_mixed/sir_d6_32/README.md) · [实际净增量](../results/atg_e10_mixed/sir_d6_32/fee_check_summary.csv) · [计时](../results/atg_e10_mixed/sir_d6_32/timing_check.csv) · [上轮](sir_d6_31.md)\n'+rest
for key in 'cards example negative native_check native_select fee_check fee_select fee_check_summary fee_select_summary pilot_time pilot_points pilot_roll timing_check hold_summary readout_summary allocation front line shape_summary transport_summary transport_plan prior_plan prior_select_summary weigh_plan weigh_summary weigh_points policy members project_select_summary project_check_summary project_check_points'.split():
 pending[z/(key+'.csv')]=(tb32/(key+'.csv')).read_text()
pending[z/'README.md']='''# SIR-D6-32　初值、更新范围与代价

[数学原理、实现与结论](../../../atg_e10_mixed/sir_d6_32.md) · [程序及资源](cards.csv) · [数值实例](example.csv)

- [开发验证](native_select.csv) · [开发计费](fee_select.csv) · [开发平均](fee_select_summary.csv) · [历史复核](native_check.csv) · [复核计费](fee_check.csv) · [分配置平均](fee_check_summary.csv) · [错误信令](negative.csv)。预测参数以 Slim30 为起点。正值为节省，按 Current 原文件比特归一。无需把新旧曲线相减。未做本轮 CTC 或全帧实验。
- [程序轮换记录](pilot_time.csv) · [分点](pilot_points.csv) · [四点汇总](pilot_roll.csv) · [删轮](timing_check.csv)。每点预热一次，六轮计时，额外时间以同批 Slim30 为直接分母。开发计时不和复核节省合算效率。
- [阈值和更新策略](prior_plan.csv) · [开发结果](prior_select_summary.csv) · [复核清单](weigh_plan.csv) · [逐流](weigh_points.csv) · [复核平均](weigh_summary.csv)。初值为八分数。rate 为 99 表示不适应。其他值与本次有效地址数共同确定步长。Z 为基础表，S 为完整预测。增量分别相对本组固定版本，不能跨组比较为同一收益。
- [稀疏选择](policy.csv) · [表成员](members.csv) · [开发](project_select_summary.csv) · [复核明细](project_check_points.csv) · [复核平均](project_check_summary.csv)。S22、SF、SU 分别对应 Warm32、Few32、Rare32。行编号从 0 开始，权值用原地址掩码压紧，单位 B。这里单列整数载荷，实际封装结果见第一项。
- [直接叠加](hold_summary.csv) · [统一反馈](readout_summary.csv) · [分配](allocation.csv) · [状态预算](front.csv) · [邻域恢复核验](line.csv) · [模板形状](shape_summary.csv) · [块内方向方案](transport_plan.csv) · [方向结果](transport_summary.csv)。这些诊断仅用于衡量条件增量。
'''
assert not any(f.exists()for f in pending)
insert(docs/'README.md','(atg_e10_mixed/sir_d6_31.md)','- 2026-12-30 · [SIR-D6-32　初始权值与同步更新](atg_e10_mixed/sir_d6_32.md) · [实测代价](results/atg_e10_mixed/sir_d6_32/README.md)')
insert(target/'README.md','(sir_d6_31.md)','2026-12-30 · [SIR-D6-32　先验与稀疏表项更新](sir_d6_32.md) · [增量和计时](../results/atg_e10_mixed/sir_d6_32/README.md)')
insert(docs/'results/README.md','(atg_e10_mixed/sir_d6_31/README.md)','- 2026-12-30 · [SIR-D6-32　初值、同步更新和实际成本](atg_e10_mixed/sir_d6_32/README.md)')
insert(directory/'README.md','(sir_d6_31/README.md)','2026-12-30 · [SIR-D6-32　Warm32、Few32、Rare32](sir_d6_32/README.md)')
insert(docs/'TS_Predictor_Experiment_Log.md','## 2026-12-30 · SIR-D6-31','''## 2026-12-30 · SIR-D6-32　初始权值与在线纠偏

[原理与算法](atg_e10_mixed/sir_d6_32.md) · [验证与计时](results/atg_e10_mixed/sir_d6_32/README.md)。比较完整初值、减弱初值、不同步长和回归速度。保留完整初值并只更新 24 张表的 Few32 相对 Slim30 在 35 条 BVI 历史流上额外净省 LB 0.03056、RA 0.03039 个百分点，34 条改善、1 条持平。额外状态对象 2,072 B。另取四个开发点，解码时间相对 Slim30 增加 0.634%。全量更新的两项增量分别约 0.059、0.058 个百分点，时间增幅 2.282%。不把开发及复核范围混算为正式效率。''')
insert(docs/'TS_Predictor_Results_Ledger.md','## 2026-12-30 · SIR-D6-31','''## 2026-12-30 · SIR-D6-32　初始权值和同步更新复核

Warm32、Few32、Rare32。固定决策，重训练 Current 及 Slim30 对照。8 条开发流、35 条历史复核流，三版各 43 点，合计 3,084 帧次重建一致。Y / U / V / 6∶1∶1 BD-rate 未测。无补点，无新增 CTC。

[程序](results/atg_e10_mixed/sir_d6_32/cards.csv) · [开发](results/atg_e10_mixed/sir_d6_32/native_select.csv) · [复核](results/atg_e10_mixed/sir_d6_32/native_check.csv) · [实际码量](results/atg_e10_mixed/sir_d6_32/fee_check.csv)''')
for f,v in pending.items():
 if f==name or f.parent==z:assert not re.search(r'(/home/|/mnt/|/tmp/|password|api[_-]?key|secret)',v,re.I),f
 for url in re.findall(r'\]\(([^)]+)\)',v):
  if url.startswith('https://'):continue
  if f==name or f.parent==z or 'sir_d6_32'in url:assert (f.parent/url).resolve().is_file()or (f.parent/url).resolve()in pending,url
for f,v in pending.items():f.parent.mkdir(exist_ok=True,parents=True);put(f,v)
put(work32/'allow',''.join(v+'\n'for v in sorted(str(f.relative_to(m))for f in pending)))
print('documents',len(pending))
