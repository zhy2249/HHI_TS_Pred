from twenty import *
def git(*args):return subprocess.check_output(['git','-C',m,*args],text=True).strip()
assert git('rev-parse','HEAD')=='792f7927ea3d0d11e5da5fdaed58aded2df9978c'
assert git('branch','--show-current')=='codex/atg-e10-mixed'
assert not git('diff','--cached','--name-only')and not git('diff','--name-only')
pending={}
target=docs/'atg_e10_mixed'
z=directory/'sir_d6_20';name=target/'sir_d6_20.md'
def insert(f,token,text):
 v=f.read_text();i=v.rfind('\n',0,v.index(token))+1;pending[f]=v[:i]+text+'\n\n'+v[i:]
h,rest=(pub20/'SIR-D6-20.md').read_text().split('\n',1)
pending[name]=h+'\n\n[包内统计索引](../results/atg_e10_mixed/sir_d6_20/README.md) · [冻结复核](../results/atg_e10_mixed/sir_d6_20/final_summary.csv) · [Wave18](sir_d6_18.md) · [状态传播](sir_d6_19.md)\n'+rest
for key in 'final_summary final_points final_clips confirm_select confirm_check artifacts plans energy recover_avg recover_tasks sparse trial_summary realloc realloc_scores realloc_clips'.split():
 pending[z/(key+'.csv')]=(tb20/(key+'.csv')).read_text()
pending[z/'README.md']='''# SIR-D6-20　Z4 条件信息与保留权值重估

[理论及边界](../../../atg_e10_mixed/sir_d6_20.md) · [拟合与打包身份](artifacts.csv) · [开发和复核对照](final_summary.csv)

- [分数可恢复比例](energy.csv) · [观察量和参数规模](plans.csv) · [使用自身历史](recover_avg.csv) · [费用按事件任务归属](recover_tasks.csv)。
- [删减排序生成的方案](sparse.csv) · [按共同口径计入补偿存储](trial_summary.csv) · [保留表重估](realloc_scores.csv) · [布局](realloc.csv) · [逐开发源](realloc_clips.csv)。sparse 中的字节数是用于排序的代理量，实际紧凑存储见 trial_summary 及 realloc。
- [分片](final_clips.csv) · [分点](final_points.csv) · [开发流计数](confirm_select.csv) · [历史复核流计数](confirm_check.csv)。

只使用 19 个 BVI 拟合源，另 4 个开发源及 6 个历史复核源。计数文件中 −3 是 Wave18，−2 是取消 Z4，−1 是清零历史的 56 项重建，10 和 18 分别是 266 表及 168 表候选。fee 是相对 Wave18 的整数算术载荷差，除以各自 Current 文件比特后乘 100。正数表示增加。没有正式 BD-rate、CTC、新视频编码或完整解码器计时。'''
assert not any(f.exists()for f in pending)
insert(docs/'README.md','(atg_e10_mixed/sir_d6_19.md)','- 2026-12-30 · [SIR-D6-20　能否用已有向量替代基础表](atg_e10_mixed/sir_d6_20.md) · [BVI 离线明细](results/atg_e10_mixed/sir_d6_20/README.md)')
insert(target/'README.md','(sir_d6_19.md)','2026-12-30 · [SIR-D6-20　Z4 的可恢复性和压缩](sir_d6_20.md) · [离线验证](../results/atg_e10_mixed/sir_d6_20/final_summary.csv)')
insert(docs/'results/README.md','(atg_e10_mixed/sir_d6_19/README.md)','- 2026-12-30 · [SIR-D6-20　两份紧凑参数的载荷复核](atg_e10_mixed/sir_d6_20/README.md)')
insert(directory/'README.md','(sir_d6_19/README.md)','2026-12-30 · [SIR-D6-20　266 表、168 表与 Wave18 对照](sir_d6_20/README.md)')
insert(docs/'TS_Predictor_Experiment_Log.md','## 2026-12-30 · SIR-D6-19','''## 2026-12-30 · SIR-D6-20 基础表的条件可恢复性

[研究报告](atg_e10_mixed/sir_d6_20.md) · [验证明细](results/atg_e10_mixed/sir_d6_20/README.md)。利用已有信号直接线性重建 Z4 只能保留部分信息。用条件二次型指导删减后重估保留表，可在较小载荷损失下减少有效参数。两份紧凑模型均未超过 Wave18 的载荷效率，保留作资源取舍研究。''')
insert(docs/'TS_Predictor_Results_Ledger.md','## 2026-12-30 · SIR-D6-19','''## 2026-12-30 · SIR-D6-20 离线整数载荷

BVI-DVC 77 条拟合、25 条开发、35 条冻结后复核。参考 Wave18，逐点以 Current 文件比特归一。复核 LB 19 条、RA 16 条。266 表版 LB / RA 载荷变化 +0.01855 / +0.00970 个百分点，168 表版 +0.05098 / +0.04480 个百分点。Y、U、V、6∶1∶1 BD-rate 及完整编解码时间均未测。未开展 CTC、补点或正式全帧测试。

[范围](results/atg_e10_mixed/sir_d6_20/README.md) · [逐源](results/atg_e10_mixed/sir_d6_20/final_clips.csv) · [逐点](results/atg_e10_mixed/sir_d6_20/final_points.csv) · [身份](results/atg_e10_mixed/sir_d6_20/artifacts.csv)''')
for f,v in pending.items():
 if f==name or f.parent==z:assert not re.search(r'(/home/|/mnt/|/tmp/|password|api[_-]?key|secret)',v,re.I),f
 for url in re.findall(r'\]\(([^)]+)\)',v):
  if url.startswith('https://'):continue
  if f==name or f.parent==z or 'sir_d6_20'in url:assert (f.parent/url).resolve().is_file()or (f.parent/url).resolve() in pending,url
for f,v in pending.items():f.parent.mkdir(exist_ok=True,parents=True);put(f,v)
put(work20/'allow',''.join(v+'\n'for v in sorted(str(f.relative_to(m))for f in pending)))
print('documents',len(pending))
