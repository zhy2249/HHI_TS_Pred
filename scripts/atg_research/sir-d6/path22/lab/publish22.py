from twentytwo import *
def git(*args):return subprocess.check_output(['git','-C',m,*args],text=True).strip()
assert git('rev-parse','HEAD')=='6fcd426f5ff2e4c87e91361e39b70d34b1807c29'
assert git('branch','--show-current')=='codex/atg-e10-mixed'
assert not git('diff','--cached','--name-only')and not git('diff','--name-only')
pending={}
target=docs/'atg_e10_mixed';z=directory/'sir_d6_22';name=target/'sir_d6_22.md'
def insert(f,token,text):
 v=f.read_text();i=v.rfind('\n',0,v.index(token))+1;pending[f]=v[:i]+text+'\n\n'+v[i:]
h,rest=(pub22/'SIR-D6-22.md').read_text().split('\n',1)
pending[name]=h+'\n\n[结果索引](../results/atg_e10_mixed/sir_d6_22/README.md) · [时间明细](../results/atg_e10_mixed/sir_d6_22/point_times.csv) · [Split21](sir_d6_21.md) · [原始四点](../results/atg_e10_mixed/sir_d6_21/bd_summary.csv)\n'+rest
for key in 'catalog negative proof paired times point_times drop efficiency life_summary life exact causal_points causal_summary reference profile_points profile_summary layer_points layer_summary outlet_summary axes_summary pair_points pair_summary pair_sources pair_tasks period_summary head_summary head_pairs layer_gains tail_roles bvi_structure ctc_structure ctc_contrib ctc_segments mix_segments mix_scope'.split():
 pending[z/(key+'.csv')]=(tb22/(key+'.csv')).read_text()
pending[z/'README.md']='''# SIR-D6-22　解码等价实现和 RA 分段对比

[算法与分析](../../../atg_e10_mixed/sir_d6_22.md) · [程序身份](catalog.csv) · [错误输入](negative.csv) · [前一轮](../sir_d6_21/README.md)

## 原生短窗验证

- [重建核验](proof.csv) · [当前方案与 567 耗时](times.csv) · [六个点](point_times.csv) · [330 次轮换](paired.csv) · [删轮](drop.csv) · [单位资源收益](efficiency.csv)。时间按点取 CPU 中位数后等权，cycle 0 为预热。
- Split21、Reuse22、Fuse22 均识别 0xD699，同一条曲线只登记一次。复用 D6-21 [逐 QP 码率及分量](../sir_d6_21/ctc.csv)、[逐片曲线](../sir_d6_21/bd.csv)、[汇总](../sir_d6_21/bd_summary.csv)、[单点替换](../sir_d6_21/qp.csv)。Current 的 0xFFFF 为工具内编号，原始参考不含本实验扩展。
- [编码顺序与帧类型](ctc_structure.csv) · [逐点分段](ctc_segments.csv) · [分段汇总](ctc_contrib.csv) · [逐对分解](mix_segments.csv) · [混合效应](mix_scope.csv)。正值为节省，分段采用计费字节。RA32 为 RaceHorsesC，RA64 为另外三个 C 类片源，32、64 表示帧内周期。总帧数都为 33。

## BVI 机制对照

- [读取次数](life_summary.csv) · [各流](life.csv) · [等价核验](exact.csv) · [开发解码](causal_summary.csv) · [开发逐点](causal_points.csv)。类别 0 为普通非系数，1 为显著性，2 为幅值，3 为其它旁路，4 为专用符号。same11 表示从 0 到 10 跳过 5 的十个键同时命中。
- [行数与指纹](reference.csv) · [粗分](profile_summary.csv) · [逐点](profile_points.csv) · [细分](layer_summary.csv) · [细分逐点](layer_points.csv)。诊断程序用外部行作控制，不得作为候选的时间。
- [末级校准](outlet_summary.csv) · [分任务名义费用](tail_roles.csv) · [基础和及差分](axes_summary.csv) · [同源配对](pair_summary.csv) · [分片](pair_sources.csv) · [逐对](pair_points.csv) · [逐任务](pair_tasks.csv)。名义与整数费用分开，先片内后片间等权。配对差取 LB 的节省减 RA 的节省。
- [原始 BVI 图像类型](bvi_structure.csv) · [首帧与后续](period_summary.csv) · [分层](layer_gains.csv) · [前两帧](head_summary.csv) · [逐流](head_pairs.csv)。拟合和开发分开。历史验证来源仅核对结构。未重训或重编码视频，未开展正式全帧。'''
assert not any(f.exists()for f in pending)
insert(docs/'README.md','(atg_e10_mixed/sir_d6_21.md)','- 2026-12-30 · [SIR-D6-22　跨路径复用、末级反馈和 RA 收益差距](atg_e10_mixed/sir_d6_22.md) · [核验与分帧](results/atg_e10_mixed/sir_d6_22/README.md)')
insert(target/'README.md','(sir_d6_21.md)','2026-12-30 · [SIR-D6-22　跨路径输入复用](sir_d6_22.md) · [六点计时与分帧](../results/atg_e10_mixed/sir_d6_22/README.md)')
insert(docs/'results/README.md','(atg_e10_mixed/sir_d6_21/README.md)','- 2026-12-30 · [SIR-D6-22　等价解码与 RA 码量构成](atg_e10_mixed/sir_d6_22/README.md)')
insert(directory/'README.md','(sir_d6_21/README.md)','2026-12-30 · [SIR-D6-22　Reuse22 和 Fuse22](sir_d6_22/README.md)')
insert(docs/'TS_Predictor_Experiment_Log.md','## 2026-12-30 · SIR-D6-21','''## 2026-12-30 · SIR-D6-22 跨路径输入复用与反馈分析

[算法与结果](atg_e10_mixed/sir_d6_22.md) · [验证材料](results/atg_e10_mixed/sir_d6_22/README.md)。分离节点投影后，相邻路径可以严格复用两级部分和。开发流输入向量的逻辑读取减少 46.53%，主窗真实解码仅比同批 Split21 节省约 0.715%。主模型未压缩。BVI 现存 RA 流的第二个编码图像均为 CRA，与四片主窗中三片的 TRAIL B 图像不同。末级反馈若不计入自身修正，收益明显下降。''')
insert(docs/'TS_Predictor_Results_Ledger.md','## 2026-12-30 · SIR-D6-21','''## 2026-12-30 · SIR-D6-22 等价解码复核

复用 D6-21 的 0xD699。重训练 Current 参考，QP 22、27、32、37。Fuse22 原生复核全部 44 个点 1,424 帧，Reuse22 仅作六点计时。无重训、补点、重新编码或新曲线。

|已有码流|范围|Y %|U %|V %|6∶1∶1 %|
|---|---|---:|---:|---:|---:|
|Split21|LB_HIGH 七片 32 帧|−3.06458|−3.05633|−3.05858|−3.06280|
|Split21|RA_HIGH 四片 C 33 帧|−2.12254|−2.11681|−2.10710|−2.11990|

[原始逐点](results/atg_e10_mixed/sir_d6_21/ctc.csv) · [原始逐片](results/atg_e10_mixed/sir_d6_21/bd.csv) · [程序身份](results/atg_e10_mixed/sir_d6_22/catalog.csv) · [校验](results/atg_e10_mixed/sir_d6_22/proof.csv) · [六点时间](results/atg_e10_mixed/sir_d6_22/times.csv)。BVI 未测独立 BD-rate，无正式全帧。''')
for f,v in pending.items():
 if f==name or f.parent==z:assert not re.search(r'(/home/|/mnt/|/tmp/|password|api[_-]?key|secret)',v,re.I),f
 for url in re.findall(r'\]\(([^)]+)\)',v):
  if url.startswith('https://'):continue
  if f==name or f.parent==z or 'sir_d6_22'in url:assert (f.parent/url).resolve().is_file()or (f.parent/url).resolve() in pending,url
for f,v in pending.items():f.parent.mkdir(exist_ok=True,parents=True);put(f,v)
put(work22/'allow',''.join(v+'\n'for v in sorted(str(f.relative_to(m))for f in pending)))
print('documents',len(pending))
