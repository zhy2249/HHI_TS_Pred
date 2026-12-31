from fourteen import *
def git(*args):return subprocess.check_output(['git','-C',m,*args]).decode().strip()
assert git('rev-parse','HEAD')=='c5c177a8384d539f4851d45aee0072fcd234c1eb'
assert git('branch','--show-current')=='codex/atg-e10-mixed'
assert not git('diff','--cached','--name-only')and not git('diff','--name-only')
target=docs/'atg_e10_mixed';z=directory/'sir_d6_14';name=target/'sir_d6_14.md';pending={}
def insert(f,token,text):
 v=f.read_text();i=v.rfind('\n',0,v.index(token))+1;pending[f]=v[:i]+text+'\n\n'+v[i:]
head,tail=(pub14/'SIR-D6-14.md').read_text().split('\n',1)
pending[name]=head+'\n\n[原始 PrismS](sir_d6_13.md) · [同流计时与拆分](../results/atg_e10_mixed/sir_d6_14/README.md)\n'+tail
for key in 'native cpu_summary measured relative cost_points nominal_points nominal times shape_times shape_summary folding'.split():
 pending[z/(key+'.csv')]=(tb14/(key+'.csv')).read_text()
pending[z/'README.md']='''# SIR-D6-14　两种等价参数布局

[理论和算法](../../../atg_e10_mixed/sir_d6_14.md) · [原 PrismS 记录](../sir_d6_13/README.md) · [复用短窗及解码器](../sir_d6_13/ctc.csv) · [原始四点](../sir_d6_13/bd.csv)

- [同期原生汇总](cpu_summary.csv) · [逐点解码](measured.csv) · [原生五轮与预热](native.csv) · [相对 567 的资源效率](relative.csv)。bd_ref 引用已有相同流的结果。Index 和 Rank 与 PrismS 保持同一标识，区分程序指纹。
- [去重布局](folding.csv) · [BVI 八种等价实现](shape_summary.csv) · [开发计时明细](shape_times.csv)。这些是预测部分的离线耗时。
- [关停模块的名义损失](nominal.csv) · [逐点](nominal_points.csv) · [离线预测计时](times.csv) · [逐点耗时](cost_points.csv)。固定已训练参数，损失单位为 Current 文件码量的百分点。'''
assert not any(f.exists()for f in pending)
insert(docs/'README.md','(atg_e10_mixed/sir_d6_13.md)','- 2026-12-30 · [SIR-D6-14　PrismS 等价存储与计算](atg_e10_mixed/sir_d6_14.md) · [拆分和原生计时](results/atg_e10_mixed/sir_d6_14/README.md)')
insert(target/'README.md','(sir_d6_13.md)','2026-12-30 · [SIR-D6-14　精确合并与并行计算](sir_d6_14.md) · [六点计时](../results/atg_e10_mixed/sir_d6_14/cpu_summary.csv)')
insert(docs/'results/README.md','(atg_e10_mixed/sir_d6_13/README.md)','- 2026-12-30 · [SIR-D6-14　同码流成本对照](atg_e10_mixed/sir_d6_14/README.md)')
insert(directory/'README.md','(sir_d6_13/README.md)','2026-12-30 · [SIR-D6-14　完全相同的概率输出与两种参数布局](sir_d6_14/README.md)')
insert(docs/'TS_Predictor_Experiment_Log.md','## 2026-12-29 · SIR-D6-13','''## 2026-12-30 · SIR-D6-14 等价计算及存储

[实现和推导](atg_e10_mixed/sir_d6_14.md) · [同流对照](results/atg_e10_mixed/sir_d6_14/README.md)。在 BVI 开发集核对 31,765,801 个事件，Index 与 Rank 逐项一致。去重后分别少用 8,436 B 和 18,082 B。直接取消历史写回损失较大，后续优先研究多种修正共用历史。''')
insert(docs/'TS_Predictor_Results_Ledger.md','## 2026-12-29 · SIR-D6-13','''## 2026-12-30 · SIR-D6-14 同流成本复核

Index、Rank 原生程序复用 PrismS 0xD65D。LB_HIGH 32 帧、RA_HIGH 33 帧，每配置 BasketballDrill QP22、BQMall QP27、RaceHorsesC QP32，同期测 Current、567、PrismS、Index、Rank。六点共 180 次，5,850 帧核验完成。无新增 BD-rate 点。分量和 6∶1∶1 仅引用 [SIR-D6-13](results/atg_e10_mixed/sir_d6_13/bd_summary.csv)，[逐点](results/atg_e10_mixed/sir_d6_13/ctc.csv) · [计时](results/atg_e10_mixed/sir_d6_14/measured.csv) · [程序身份](results/atg_e10_mixed/sir_d6_14/native.csv)。''')
for f,v in pending.items():
 if f==name or f.parent==z:assert not re.search(r'(/home/|/mnt/|/tmp/|password|api[_-]?key|secret)',v,re.I),f
 for url in re.findall(r'\]\(([^)]+)\)',v):
  if url.startswith('https://'):continue
  if f==name or f.parent==z or 'sir_d6_14'in url:assert (f.parent/url).resolve().is_file() or (f.parent/url).resolve() in pending,url
for f,v in pending.items():f.parent.mkdir(exist_ok=True,parents=True);put(f,v)
put(work14/'allow',''.join(v+'\n'for v in sorted(str(f.relative_to(m))for f in pending)))
print('documents',len(pending))
