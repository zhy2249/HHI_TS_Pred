from seven import *
def git(*args):return subprocess.check_output(['git','-C',m,*args]).decode().strip()
assert git('rev-parse','HEAD')=='c5628293d51faf963aa14ccac59e5c612661b173'
assert git('branch','--show-current')=='codex/atg-e10-mixed'
assert not git('diff','--cached','--name-only') and not git('diff','--name-only')
target=docs/'atg_e10_mixed';z=directory/'sir_d6_07';name=target/'sir_d6_07.md';pending={}
def insert(f,token,text):
 v=f.read_text();i=v.rfind('\n',0,v.index(token))+1;pending[f]=v[:i]+text+'\n\n'+v[i:]
head,tail=(r7/'SIR-D6-07.md').read_text().split('\n',1)
pending[name]=head+'\n\n[四点汇总](../results/atg_e10_mixed/sir_d6_07/bd_summary.csv) · [结果索引](../results/atg_e10_mixed/sir_d6_07/README.md) · [原上下文更新初筛](sir_d6_05_context.md) · [Fold16](sir_d6_06.md)\n'+tail
for key in 'catalog panel ctc match raw_rate bd bd_summary qp qp_summary time_points time_summary times negative memory7 ep bvi_charges bvi_bits point_differences sensitivity stability traffic transfer value value_points value_clips value_qp roll7 pooled_basis joint jointq approx ptfusion rollfusion'.split():
 pending[z/(key+'.csv')]=(db/(key+'.csv')).read_text()
pending[z/'README.md']='''# SIR-D6-07　Edge4

[算法与测量条件](../../../atg_e10_mixed/sir_d6_07.md) · [方法目录](catalog.csv) · [输入矩阵](panel.csv) · [重建摘要](match.csv) · [不匹配身份](negative.csv)

## 固定决策整数重放及独立解码

- [最终码量与分量 PSNR](ctc.csv) · [逐片曲线](bd.csv) · [同配置均值](bd_summary.csv) · [逐片单点替换](qp.csv) · [单点替换均值](qp_summary.csv) · [原始同点比较](raw_rate.csv) · [相对不同基线的码量差](point_differences.csv) · [留一片源复算](stability.csv)。CTC 的 LB7 由 LBC、LBE 组成，RAC 使用同名四片 C，32 与 33 帧分别计。SEI 不计，身份信令计入。BD-rate 负值有利。替换一项时其余三点沿用参考。
- [六点解码汇总](time_summary.csv) · [逐点时间](time_points.csv) · [原始逐轮计时](times.csv) · [删去一轮的敏感性](sensitivity.csv) · [权值与动态状态](memory7.csv) · [操作和访存统计](traffic.csv) · [旁路转入](ep.csv)。cycle 0 为预热。存储按字节，net 不含 567，front 为另行分配的上边界缓存。
- [名义费用与实际文件](value.csv) · [逐点](value_points.csv) · [逐片](value_clips.csv) · [分 QP 汇总](value_qp.csv) · [分支归因](transfer.csv)。以各自 Current 的总比特归一。total 为相对 Current 的单点节省，其他节省均相对 Fold16，正值有利。分支沿用完整历史，未独立启用。

## BVI-DVC

- [冻结后 35 流整数文件](bvi_charges.csv) · [逐流](bvi_bits.csv)。原始文件含 SEI，正值有利。未计算 BVI 的 BD-rate。复核片源曾在历史中观察过。
- [九种来源](roll7.csv) · [共享维数的二次近似](pooled_basis.csv) · [固定移位对照](joint.csv) · [按任务选移位](jointq.csv) · [边界与归一化](approx.csv) · [接入方式](rollfusion.csv) · [开发逐流](ptfusion.csv)。拟合使用 19 个 BVI 片源，开发使用另四个。池化表中 west、north、add、both 分别是左邻、上邻、先相加共用读出、两侧分开读出。interaction 为 both 减去两个单项。one 为冻结版。检查 BVI 时保留未达项和反例，未用 CTC 参与这些决策。
'''
assert not any(f.exists()for f in pending)
insert(docs/'README.md','(atg_e10_mixed/sir_d6_06.md)','- 2026-12-29 · [SIR-D6-07　用四个数在邻接边传递预测误差](atg_e10_mixed/sir_d6_07.md) · [结果表](results/atg_e10_mixed/sir_d6_07/README.md)')
insert(target/'README.md','(sir_d6_06.md)','2026-12-29 · [SIR-D6-07　Edge4 的共享边界表示](sir_d6_07.md) · [实测结果](../results/atg_e10_mixed/sir_d6_07/bd_summary.csv)')
insert(docs/'results/README.md','(atg_e10_mixed/sir_d6_06/README.md)','- 2026-12-29 · [SIR-D6-07　Edge4 的冻结复核](atg_e10_mixed/sir_d6_07/README.md)')
insert(directory/'README.md','(sir_d6_06/README.md)','2026-12-29 · [SIR-D6-07　邻接路径证据](sir_d6_07/README.md)')
insert(docs/'TS_Predictor_Experiment_Log.md','## 2026-12-29 · SIR-D6-06','''## 2026-12-29 · SIR-D6-07 Edge4 的共享边界表示

[数学推导与实测](atg_e10_mixed/sir_d6_07.md) · [归因与结果](results/atg_e10_mixed/sir_d6_07/README.md)。用 BVI 拟合邻接路径的共享投影，左、上两侧共用四维表示。全量传递未归一化误差出现负收益。最终版以 637 B 固定参数和独立边界状态换取对 Fold16 的增量。44 个 CTC 短窗点均减小，BVI 历史复核 28/35 个点改善。两配置仍未达到 3%。未用 CTC 选型。''')
def entry(cfg):
 r,=[x for x in tab7('bd_summary') if x['ref']=='Current'and x['label']=='Edge4'and x['scope']==cfg]
 return ' / '.join(f"{float(r[k]):.5f}" for k in ['bd_y_pct','bd_u_pct','bd_v_pct','bd_611_pct']).replace('-','−')
insert(docs/'TS_Predictor_Results_Ledger.md','## 2026-12-29 · SIR-D6-06','''## 2026-12-29 · SIR-D6-07 冻结短窗

重训练 Current 参考，QP 22、27、32、37，固定决策整数重放与原生解码。六组 264 条历史记录，新增 44 条 Edge4 流共 1,424 帧，未补点。下表为 Y / U / V / 6∶1∶1 BD-rate，单位 %。

|候选|LB_HIGH 七片 32 帧|RA_HIGH 四片 C 33 帧|
|---|---|---|
|Edge4|'''+entry('LB7')+'|'+entry('RAC')+'''|

[方法目录](results/atg_e10_mixed/sir_d6_07/catalog.csv) · [各点与来源](results/atg_e10_mixed/sir_d6_07/ctc.csv) · [逐片](results/atg_e10_mixed/sir_d6_07/bd.csv) · [逐 QP 替换](results/atg_e10_mixed/sir_d6_07/qp.csv) · [解码计时](results/atg_e10_mixed/sir_d6_07/time_summary.csv)。[BVI 文件重放](results/atg_e10_mixed/sir_d6_07/bvi_charges.csv)未测 BD-rate。未测全编码器。''')
for f,v in pending.items():
 if f==name or f.parent==z:assert not re.search(r'(/home/|/mnt/|/tmp/|password|api[_-]?key|secret)',v,re.I),f
 for url in re.findall(r'\]\(([^)]+)\)',v):
  if f==name or f.parent==z or 'sir_d6_07' in url:
   assert (f.parent/url).resolve().is_file() or (f.parent/url).resolve() in pending,url
for f,v in pending.items():f.parent.mkdir(exist_ok=True,parents=True);put(f,v)
put(w7/'allow',''.join(v+'\n'for v in sorted(str(f.relative_to(m))for f in pending)))
print('documents',len(pending))
