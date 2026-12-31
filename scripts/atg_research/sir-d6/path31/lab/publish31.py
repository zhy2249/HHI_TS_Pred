from thirtyone import *
from verify31 import check
def git(*args):return subprocess.check_output(['git','-C',m,*args],text=True).strip()
check()
assert git('rev-parse','HEAD')==git('rev-parse','origin/codex/atg-e10-mixed')=='3108317ee3786075f840b3d42bc631d0d33e8ffa'
assert git('branch','--show-current')=='codex/atg-e10-mixed'
assert not git('diff','--cached','--name-only')and not git('diff','--name-only')
pending={};target=docs/'atg_e10_mixed'
z=directory/'sir_d6_31';name=target/'sir_d6_31.md'
def insert(f,token,text):
 v=f.read_text();i=v.rfind('\n',0,v.index(token))+1;pending[f]=v[:i]+text+'\n\n'+v[i:]
h,rest=(pub31/'SIR-D6-31.md').read_text().split('\n',1)
pending[name]=h+'\n\n[验证索引](../results/atg_e10_mixed/sir_d6_31/README.md) · [历史复核](../results/atg_e10_mixed/sir_d6_31/check_fee_roll.csv) · [上轮](sir_d6_30.md)\n'+rest
for key in 'cards resources example negative check_actual select_actual check_fee_points check_fee_roll select_fee_points select_fee_roll pilot_time pilot_points pilot_roll plan_select_summary fields_select_summary few_select_summary valid_check_summary small_check_summary'.split():
 pending[z/(key+'.csv')]=(tb31/(key+'.csv')).read_text()
pending[z/'README.md']='''# SIR-D6-31　零初始化的同步在线更新

[研究报告](../../../atg_e10_mixed/sir_d6_31.md) · [版本](cards.csv) · [程序和状态](resources.csv) · [逐项计算示例](example.csv)

- [短历史](plan_select_summary.csv) · [其他条件](fields_select_summary.csv) · [少量条件联合](few_select_summary.csv) · [历史小版本复核](small_check_summary.csv) · [条件组合复核](valid_check_summary.csv)。仅计整数算术净荷，正值表示相对原始文件节省的百分点。
- [开发流身份与核验](select_actual.csv) · [开发逐点](select_fee_points.csv) · [开发平均](select_fee_roll.csv) · [复核流身份与核验](check_actual.csv) · [复核逐点](check_fee_points.csv) · [复核平均](check_fee_roll.csv)。paid 包含实际版本标识及封装。按片源等权。Current 回退逐字节一致。未执行 CTC、全帧、服务器或 DQ8。没有 BD-rate 结论。
- [错误标识拒绝](negative.csv) · [逐轮 CPU](pilot_time.csv) · [分点](pilot_points.csv) · [四点试跑](pilot_roll.csv)。每程序每点预热一次，再轮换六次。程序间直接实测，不能替代 CTC 复杂度。
'''
assert not any(f.exists()for f in pending)
insert(docs/'README.md','(atg_e10_mixed/sir_d6_30.md)','- 2026-12-30 · [SIR-D6-31　零初始化的同步在线概率模型](atg_e10_mixed/sir_d6_31.md) · [独立验证与资源](results/atg_e10_mixed/sir_d6_31/README.md)')
insert(target/'README.md','(sir_d6_30.md)','2026-12-30 · [SIR-D6-31　同步在线更新](sir_d6_31.md) · [验证与资源](../results/atg_e10_mixed/sir_d6_31/README.md)')
insert(docs/'results/README.md','(atg_e10_mixed/sir_d6_30/README.md)','- 2026-12-30 · [SIR-D6-31　零初始化的在线模型](atg_e10_mixed/sir_d6_31/README.md)')
insert(directory/'README.md','(sir_d6_30/README.md)','2026-12-30 · [SIR-D6-31　Tiny31、Pair31、Quad31](sir_d6_31/README.md)')
insert(docs/'TS_Predictor_Experiment_Log.md','## 2026-12-30 · SIR-D6-30','''## 2026-12-30 · SIR-D6-31　从零开始同步学习

[原理与算法](atg_e10_mixed/sir_d6_31.md) · [计费和重建](results/atg_e10_mixed/sir_d6_31/README.md)。主对照 Pair31 不加载新增预训练模型，使用两个条件读写 576 B 权值。35 条 BVI-DVC 历史流相对 Current 全文件净省 LB 0.08886%、RA 0.11730%。另在 4 个 BVI 开发点上解码 CPU 比值为 101.08%。三版共 180 点逐帧回读。该机制适合研究在线学习，单独应用时收益明显低于完整高性能模型。''')
insert(docs/'TS_Predictor_Results_Ledger.md','## 2026-12-30 · SIR-D6-30','''## 2026-12-30 · SIR-D6-31　BVI-DVC 在线更新复核

Tiny31、Pair31、Quad31。固定决策，重训练 Current 参考。25 条开发流、35 条历史复核流，三版各 60 点，4,257 帧次重建一致。仅记录逐点实际码量与校验，Y / U / V / 6∶1∶1 BD-rate 未测。无补点，无 CTC。

[版本](results/atg_e10_mixed/sir_d6_31/cards.csv) · [开发](results/atg_e10_mixed/sir_d6_31/select_actual.csv) · [复核](results/atg_e10_mixed/sir_d6_31/check_actual.csv) · [分点](results/atg_e10_mixed/sir_d6_31/check_fee_points.csv)''')
for f,v in pending.items():
 if f==name or f.parent==z:assert not re.search(r'(/home/|/mnt/|/tmp/|password|api[_-]?key|secret)',v,re.I),f
 for url in re.findall(r'\]\(([^)]+)\)',v):
  if url.startswith('https://'):continue
  if f==name or f.parent==z or 'sir_d6_31'in url:assert (f.parent/url).resolve().is_file()or (f.parent/url).resolve() in pending,url
for f,v in pending.items():f.parent.mkdir(exist_ok=True,parents=True);put(f,v)
put(work31/'allow',''.join(v+'\n'for v in sorted(str(f.relative_to(m))for f in pending)))
print('documents',len(pending))
