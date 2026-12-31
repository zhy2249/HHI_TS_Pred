from thirtythree import *
from paper33 import table,write
from portable33 import check33
def git(*args):return subprocess.check_output(['git','-C',m,*args],text=True).strip()
assert git('rev-parse','HEAD')==git('rev-parse','origin/codex/atg-e10-mixed')=='4d4e267c0ff4933b9eb3e4fa5f0fa7f17ecc6891'
assert git('branch','--show-current')=='codex/atg-e10-mixed'
assert not git('diff','--cached','--name-only')and not git('diff','--name-only')
assert (r33/'logs/verify').read_text().strip().endswith('passed')
assert (r33/'logs/packagefinal').read_text().strip().endswith('validated True')
check33()
pending={};target=docs/'atg_e10_mixed'
z=directory/'sir_d6_33';name=target/'sir_d6_33.md'
def insert(f,token,text):
 v=f.read_text();i=v.rfind('\n',0,v.index(token))+1;pending[f]=v[:i]+text+'\n\n'+v[i:]
h,rest=write(False).split('\n',1)
pending[name]=h+'\n\n[验证索引](../results/atg_e10_mixed/sir_d6_33/README.md) · [单位收益](../results/atg_e10_mixed/sir_d6_33/unit.csv) · [直接比较](../results/atg_e10_mixed/sir_d6_33/bd_summary.csv) · [原版 D6-30](sir_d6_30.md)\n'+rest
for key in 'catalog compression address layout sections audit native proof_check proof_select negative timing time_points time_summary drop unit pilot source bd bd_summary qp qp_summary frames history dependency_summary example lanes'.split():
 pending[z/(key+'.csv')]=(tb33/(key+'.csv')).read_text()
pending[z/'README.md']='''# SIR-D6-33　D6-30 三版保真简化

[算法与实现](../../../atg_e10_mixed/sir_d6_33.md) · [原始版本](../sir_d6_30/README.md) · [本轮身份](catalog.csv)

- [源点](source.csv) · [逐片](bd.csv) · [四点汇总](bd_summary.csv) · [单 QP 替换](qp.csv) · [按 QP 汇总](qp_summary.csv)。从原 30 版的 44 个固定决策窗口提取，按实验身份和源流指纹核对。源点中程序和日志指纹属于原版，Small 的原生读入结果单列。按 curve 关联，不增加独立样本数。
- [原生核验](native.csv) · [拒绝错误标识](negative.csv) · [开发轨迹](proof_select.csv) · [历史复核](proof_check.csv) · [示例](example.csv) · [八维分量](lanes.csv)。新程序读旧流，MD5 与 Current 逐帧对齐。开发轨迹与历史复核相互隔离，原模型参数不变。
- [程序计时](timing.csv) · [逐点](time_points.csv) · [汇总](time_summary.csv) · [逐次删除一轮](drop.csv) · [单位收益](unit.csv)。CPU 以进程用户与内核时间之和计。逐点取中位数后求比，轮号 0 为预热。程序在不同执行顺位上各有一轮。每版只对同名原版求直接时间差。六点未包括 E 和 QP37。
- [开发对照](pilot.csv) · [诊断读表量](audit.csv) · [地址](address.csv) · [压紧布局](compression.csv) · [状态及读取](layout.csv) · [程序段](sections.csv)。诊断读取是观测表所需的逻辑字节，实际 CPU 另表记录。
- [历史曲线](history.csv) · [帧内和帧间](frames.csv) · [同任务依赖](dependency_summary.csv)。这三张表为同一比特流的既有统计。未做新训练、原视频重编码、编码计时、全帧或服务器任务。
'''
assert not any(f.exists()for f in pending)
insert(docs/'README.md','(atg_e10_mixed/sir_d6_32.md)','- 2026-12-30 · [SIR-D6-33　D6-30 三版保真简化](atg_e10_mixed/sir_d6_33.md) · [同批解码与存储](results/atg_e10_mixed/sir_d6_33/README.md)')
insert(target/'README.md','(sir_d6_32.md)','2026-12-30 · [SIR-D6-33　固定分派、节点复用与等价地址](sir_d6_33.md) · [解码与资源](../results/atg_e10_mixed/sir_d6_33/README.md)')
insert(docs/'results/README.md','(atg_e10_mixed/sir_d6_32/README.md)','- 2026-12-30 · [SIR-D6-33　三版旧流重建、计时与单位收益](atg_e10_mixed/sir_d6_33/README.md)')
insert(directory/'README.md','(sir_d6_32/README.md)','2026-12-30 · [SIR-D6-33　Slim30、Byte30、Open30 的同批成本](sir_d6_33/README.md)')
insert(docs/'TS_Predictor_Experiment_Log.md','## 2026-12-30 · SIR-D6-32','''## 2026-12-30 · SIR-D6-33　回到三个 D6-30 模型

[等价依据与实现](atg_e10_mixed/sir_d6_33.md) · [重建与计时](results/atg_e10_mixed/sir_d6_33/README.md)。保留原预测、更新和比特流，固定 567 分派、共享节点观测并合并相同零字。三版复用 44 个短窗，逐帧重建核验一致。六点、八程序、每点预热一次再计八轮。相对 Current 的时间从 Slim30 的 107.669% 降至 106.521%，Byte30 从 107.387% 降至 106.782%，Open30 从 107.736% 降至 107.615%。前两版在本批 LB 和 RA 的时间与存储效率都达到 567，Open30 在 LB 的时间效率为 97.81%。每子流增加 32 B，压紧后有效固定模型分别为 26,540、28,360、28,548 B。未改变模型参数，新增节码为零。''')
tab=table('曲线|范围|Y %|U %|V %|6∶1∶1 %',[(x['label'],x['scope'],*[format(float(x[k]),'.5f')for k in ('bd_y_pct','bd_u_pct','bd_v_pct','bd_611_pct')])for x in tab33('bd_summary')if x['ref']=='Current'and x['scope']in ('LB7','RAC')])
insert(docs/'TS_Predictor_Results_Ledger.md','## 2026-12-30 · SIR-D6-32','''## 2026-12-30 · SIR-D6-33　D6-30 原流复核

相对重训练 Current。复用 D6-30 固定路径重放曲线。LB_HIGH C/E 七片各 32 帧、RA_HIGH 四片 C 各 33 帧，QP 22、27、32、37。SmallSlim30、SmallByte30、SmallOpen30 分别对应同名原模型，44 点各自重建一致，合计 4,272 帧次。无补点，无新增编码曲线，无全帧结果。

'''+tab+'''

[版本和范围](results/atg_e10_mixed/sir_d6_33/catalog.csv) · [逐点](results/atg_e10_mixed/sir_d6_33/source.csv) · [逐序列](results/atg_e10_mixed/sir_d6_33/bd.csv) · [逐 QP](results/atg_e10_mixed/sir_d6_33/qp.csv) · [校验](results/atg_e10_mixed/sir_d6_33/native.csv)''')
for f,v in pending.items():
 if f==name or f.parent==z:assert not re.search(r'(/home/|/mnt/|/tmp/|password|api[_-]?key|secret)',v,re.I),f
 for url in re.findall(r'\]\(([^)]+)\)',v):
  if url.startswith('https://'):continue
  if f==name or f.parent==z or 'sir_d6_33'in url:assert (f.parent/url).resolve().is_file()or (f.parent/url).resolve()in pending,url
for f,v in pending.items():f.parent.mkdir(exist_ok=True,parents=True);put(f,v)
put(work33/'allow',''.join(v+'\n'for v in sorted(str(f.relative_to(m))for f in pending)))
print('documents',len(pending))
