from common import *
def git(*args):return subprocess.check_output(['git','-C',m,*args]).decode().strip()
assert git('rev-parse','HEAD')=='29c3040fcaa818ed3598106873f59e712cc8f67b'
assert git('branch','--show-current')=='codex/atg-e10-mixed'
assert not git('diff','--cached','--name-only') and not git('diff','--name-only')
target=docs/'atg_e10_mixed';z=directory/'sir_d6_02';name=target/'sir_d6_02.md';pending={}
def insert(f,token,text):
 v=f.read_text();i=v.rfind('\n',0,v.index(token))+1;pending[f]=v[:i]+text+'\n\n'+v[i:]
head,tail=(dist/'SIR-D6-02.md').read_text().split('\n',1)
pending[name]=head+'\n\n[短窗 BD-rate](../results/atg_e10_mixed/sir_d6_02/bd_summary.csv) · [复核数据](../results/atg_e10_mixed/sir_d6_02/README.md) · [S16 数学基础](sir_d6_01.md)\n'+tail
for key in 'panel ctc match raw_rate bd bd_summary qp qp_summary time_points time_summary times arithmetic_totals negative live ctc_units ctc_credit fields rates delay_cost_total timings'.split():pending[z/(key+'.csv')]=(tb/(key+'.csv')).read_text()
for key in ('q_summary_select','locked_summary_check'):
 pick=[{a:v for a,v in row.items()if not re.fullmatch('r[0-9]+',a)}for row in take(key)]
 export('guide_'+key,pick)
 pending[z/(key+'.csv')]=(tb/('guide_'+key+'.csv')).read_text()
records=[]
for label,rows in by(take('ctc'),lambda v:v['label']).items():
 assert len(rows)==44 and len(set(r['decoder']for r in rows))==1
 fp={'Flux8':sha(wk/'Flux_8.dat'),'Mix4':sha(wk/'Mix_4.dat'),'A4':sha(d5/'models/BV_A4.net')}.get(label,'host')
 records.append(dict(experiment='SIR-D6-02-R1',label=label,identifier=rows[0]['identity'],model=fp,reader=rows[0]['decoder'],points=len(rows),frames=sum(int(r['checked'])for r in rows),anchor='Current',kind='fixed path replay with native decoder',scope='LB7 32f; RA C 33f',qp='22 27 32 37',prior=sha(dist/'frozen.json')))
export('entries',records);pending[z/'catalog.csv']=(tb/'entries.csv').read_text().replace('32f; RA','32f / RA')
pending[z/'README.md']='''# SIR-D6-02　条件差分与 44 点短窗复核

[技术报告](../../../atg_e10_mixed/sir_d6_02.md) · [上一阶段](../sir_d6_01/README.md) · [原 567](../nj3/q2/points.csv)

## 主要结果

- [版本与来源目录](catalog.csv) · [输入窗口](panel.csv) · [码量及分量](ctc.csv) · [逐点摘要](match.csv) · [实际与名义变化](raw_rate.csv)。完整 Current 和 567 与原档逐字节一致。计入新标识，排除 SEI。PSNR 沿用重建哈希一致的 Current 值。Flux8 为八位主候选，Mix4 为四位轻量候选。原始文件和完整日志不上传。
- [四点 BD-rate](bd.csv) · [按片等权](bd_summary.csv) · [逐片逐 QP 替换](qp.csv) · [分 QP 汇总](qp_summary.csv)。LB7 为七片，LBC、LBE 各为其中四片和三片，RAC 为四片 C。先积分 Y、U、V 再作 6∶1∶1 加权。负值有利。单点替换只将该点的完整 RD 元组换为实测，另三点保留参考。非三点补测，不相加还原整体。
- [CPU 时间比](time_summary.csv) · [逐点](time_points.csv) · [逐轮](times.csv) · [负向标识](negative.csv)。六个同名 Class C 计时点，预热后五轮中位数。逐点时间比等权，pooled 另按合计时长计算。每点同核，LB 和 RA 并行两路。时间不是全序列性能。
- [接收方向](ctc_units.csv) · [37 项和旁路](ctc_credit.csv)。本项使用名义费用，增量为相对 567 的百分点，正数有利。delta 为八位相对 A4 的变化。仅用于解释已冻结版本，未从中回选参数。

## BVI-DVC 研究边界

- [位置和幅值筛查](fields.csv) · [非空组实际比例](rates.csv) · [延后符号敏感性](delay_cost_total.csv)。前两项的 anchor=0、1 对应 567 和 S16-Q8，by=0、1 对应语法层级和原上下文。字段标签是脚本内同序号的一组候选，同列在不同语法中含义可不同。详见本地材料包 first.hpp。符号敏感性是假设性费用，没有改变实际时序。
- [四源选型](q_summary_select.csv) · [六源历史复核](locked_summary_check.csv) · [BVI 复核流整数计费](arithmetic_totals.csv)。前两表为冻结决策名义费用，S4 为原结构四轮，S6 为同结构六轮，半量和限幅对照另列。BVI 的 actual 为重放文件相对 567 的额外节省，total 为相对 Current 的整体节省，分母为原始文件比特，包含 SEI，正数有利。这些数值不能作为新测 BD-rate。6 个复核源此前在 S16 中已被观察，且被 A4 用作开发源。
- [BVI 原流内的现场概率复算](live.csv) · [附加内核计时](timings.csv)。后者只计数值读写，单位为 ns/事件。新技术是对原 567 的附加改动，保留旧依赖。未改动训练与验证的分组。
'''
assert not any(f.exists()for f in pending)
insert(docs/'README.md','(atg_e10_mixed/sir_d6_01.md)','- 2026-12-29 · [SIR-D6-02　条件差分与 44 点短窗验证](atg_e10_mixed/sir_d6_02.md) · [逐片和计时](results/atg_e10_mixed/sir_d6_02/README.md)')
insert(target/'README.md','(sir_d6_01.md)','2026-12-29 · [SIR-D6-02　条件差分与独立解码器](sir_d6_02.md) · [四点曲线](../results/atg_e10_mixed/sir_d6_02/bd_summary.csv)')
insert(docs/'results/README.md','(atg_e10_mixed/sir_d6_01/README.md)','- 2026-12-29 · [SIR-D6-02　Flux8、Mix4 短窗 RD 和解码时间](atg_e10_mixed/sir_d6_02/README.md)')
insert(directory/'README.md','(sir_d6_01/README.md)','2026-12-29 · [SIR-D6-02　44 点冻结版本的短窗复核](sir_d6_02/README.md)')
insert(docs/'TS_Predictor_Experiment_Log.md','## 2026-12-29 · SIR-D6-01','''## 2026-12-29 · SIR-D6-02 真实编码状态与条件差分

[推导和处理边界](atg_e10_mixed/sir_d6_02.md) · [曲线、计时及逐点证据](results/atg_e10_mixed/sir_d6_02/README.md)。BVI 冻结后按授权对 44 条旧短流补采并整数重放，Flux8、Mix4 的独立解码器与原参考重建一致。相对 567 的收益在两个配置均成立。与 A4 的差异未完全消除。未重编码源视频，未开展全帧验证，目标仍在推进。''')
insert(docs/'TS_Predictor_Results_Ledger.md','## 2026-12-29 · SIR-D6-01','''## 2026-12-29 · SIR-D6-02 冻结短窗

重训练 Current 参考，QP 22、27、32、37，固定编码决策整数重放，原生解码校验。5 个版本共 220 条流，7,120 帧次。无补点。下表为 Y / U / V / 6∶1∶1 BD-rate，单位 %。

|候选|LB_HIGH 七片 32 帧|RA_HIGH 四片 C 33 帧|
|---|---|---|
|567|−1.97024 / −1.96018 / −1.96362 / −1.96816|RA567|
|A4|LBA4|RAA4|
|Flux8|LBFlux8|RAFlux8|
|Mix4|LBMix4|RAMix4|

[原始点与来源](results/atg_e10_mixed/sir_d6_02/ctc.csv) · [逐片](results/atg_e10_mixed/sir_d6_02/bd.csv) · [逐 QP 替换](results/atg_e10_mixed/sir_d6_02/qp_summary.csv) · [计时](results/atg_e10_mixed/sir_d6_02/time_summary.csv)。''')
ledger=docs/'TS_Predictor_Results_Ledger.md'
for r in take('bd_summary'):
 if r['ref']=='Current'and r['scope']in ['LB7','RAC']:
  key=r['cfg']+r['label'];s=' / '.join(f"{float(r[k]):.5f}" for k in ['bd_y_pct','bd_u_pct','bd_v_pct','bd_611_pct']).replace('-','−')
  if key=='LB567':assert s in pending[ledger];continue
  assert pending[ledger].count(key)==1,key
  pending[ledger]=pending[ledger].replace(key,s)
for f,v in pending.items():
 if f==name or f.parent==z:assert not re.search(r'(/home/|/mnt/|/tmp/|password|api[_-]?key|secret)',v,re.I),f
 for url in re.findall(r'\]\(([^)]+)\)',v):
  if f==name or f.parent==z or 'sir_d6_02' in url:
   assert (f.parent/url).resolve().is_file() or (f.parent/url).resolve()in pending,url
for f,v in pending.items():f.parent.mkdir(exist_ok=True,parents=True);put(f,v)
put(wk/'allow',''.join(v+'\n'for v in sorted(str(f.relative_to(m))for f in pending)))
print('documents',len(pending))

