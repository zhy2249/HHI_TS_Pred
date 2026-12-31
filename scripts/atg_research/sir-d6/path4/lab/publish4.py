from four import *
def git(*args):return subprocess.check_output(['git','-C',m,*args]).decode().strip()
assert git('rev-parse','HEAD')=='85ae0845061bd63be3246229129e840472e57b70'
assert git('branch','--show-current')=='codex/atg-e10-mixed'
assert not git('diff','--cached','--name-only')and not git('diff','--name-only')
target=docs/'atg_e10_mixed';z=directory/'sir_d6_04';name=target/'sir_d6_04.md';pending={}
def insert(f,token,text):
 v=f.read_text();i=v.rfind('\n',0,v.index(token))+1;pending[f]=v[:i]+text+'\n\n'+v[i:]
head,tail=(dist/'SIR-D6-04.md').read_text().split('\n',1)
pending[name]=head+'\n\n[配置汇总](../results/atg_e10_mixed/sir_d6_04/bd_summary.csv) · [验证记录](../results/atg_e10_mixed/sir_d6_04/README.md) · [上轮 R38 的完整定义](sir_d6_03.md)\n'+tail
for key in 'panel ctc match raw_rate bd bd_summary qp qp_summary time_points time_summary times negative memory ep bvi_charges bvi_bits point_differences traffic sensitivity assign comparison path_counts grid_select_roll sign probe_gain rice_roll short_Q16_select_summary'.split():pending[z/(key+'.csv')]=(tb/(key+'.csv')).read_text()
weights={r['label']:r['profile']for r in take('memory')};weights['A4']=sha(d5/'models/BV_A4.net')
records=[]
for label,rows in by(take('ctc'),lambda v:v['label']).items():
 assert len(rows)==44 and len(set(r['decoder']for r in rows))==1
 records.append(dict(experiment='SIR-D6-04-R1',label=label,identifier=rows[0]['identity'],model=weights.get(label,'host'),reader=rows[0]['decoder'],points=len(rows),frames=sum(int(r['checked'])for r in rows),anchor='Current',kind='frozen replay + native decode'if label in ('P128','L128')else 'prior verified records',scope='LB7 32f / RA C 33f',qp='22 27 32 37',scheme=sha(dist/'scheme.json')))
export('entries',records);pending[z/'catalog.csv']=(tb/'entries.csv').read_text()
pending[z/'README.md']='''# SIR-D6-04　P128 和 L128 的路径共享

[推导与方法表](../../../atg_e10_mixed/sir_d6_04.md) · [上一阶段](../sir_d6_03/README.md)

## CTC 冻结结果

- [实验编号与指纹](catalog.csv) · [片名与测试范围](panel.csv) · [逐点码量和分量](ctc.csv) · [每点哈希核验摘要](match.csv) · [逐点实际比特差](point_differences.csv) · [名义及实际单点结果](raw_rate.csv)。历史五个版本沿用前轮原生解码记录。Current、567、R38 的文件重新逐字节复现。对 P128 和 L128 新增 88 条整数重放与原生解码流，三分量重建哈希一致。按去 SEI、计入新信令的原项目口径计费，沿用同重建的原始 PSNR。
- [各配置逐片](bd.csv) · [直接积分及等权结果](bd_summary.csv) · [每片每 QP 替换结果](qp.csv) · [分 QP 汇总](qp_summary.csv)。负数有利。LB7 包含 LBC 和 LBE，RAC 只有同名四片 C。逐 QP 表仅替换该点的完整实测元组，保留三点参考，不相加还原 BD-rate。
- [计时](time_summary.csv) · [逐点](time_points.csv) · [逐轮](times.csv) · [敏感性](sensitivity.csv) · [旁路变化](ep.csv) · [存储](memory.csv) · [错误标识测试](negative.csv)。每点同一逻辑核，预热后五轮平衡轮换，逐点进程 CPU 秒中位数之比再等权。中断前已完成 36 次，复核后沿用。计时包含启动和哈希。原版 A4、R10 未在本轮重测。

## BVI-DVC 与设计证据

- [整数汇总](bvi_charges.csv) · [整数明细](bvi_bits.csv) · [消融与资源预算](comparison.csv) · [地址分配](assign.csv) · [读取次数](traffic.csv)。19 个拟合源、4 个选型源、6 个历史复核源。以含 SEI 原文件长度为分母，正数有利。A128 八位为 P128，F128 四位为 L128。Sub16 单开系数，A128other 只给其余任务加档，A128regular 只给常规事件加档。仅 BVI 整数表按真实码量统计，消融和其他研究为名义费用。读取次数只计指定向量，不表示硬件带宽。
- [完整位置与强制起点](path_counts.csv) · [48 个静态对照](probe_gain.csv) · [位置共享对照](grid_select_roll.csv) · [相同参数规模的六个对照](short_Q16_select_summary.csv) · [Rice 旁路](rice_roll.csv) · [原始符号](sign.csv)。grid 表的 raw、peak 分别相对 Current、567，其他相对 R38。Q16 的 extra 相对 567，符号研究相对等概率旁路。符号、Rice 记录和 Q16 写入试验均未叠加到两套冻结方案。没有将已观察片源视为全新盲测。
'''
assert not any(f.exists()for f in pending)
insert(docs/'README.md','(atg_e10_mixed/sir_d6_03.md)','- 2026-12-29 · [SIR-D6-04　按完整路径共享预测误差](atg_e10_mixed/sir_d6_04.md) · [结果表](results/atg_e10_mixed/sir_d6_04/README.md)')
insert(target/'README.md','(sir_d6_03.md)','2026-12-29 · [SIR-D6-04　P128 和 L128](sir_d6_04.md) · [四点汇总](../results/atg_e10_mixed/sir_d6_04/bd_summary.csv)')
insert(docs/'results/README.md','(atg_e10_mixed/sir_d6_03/README.md)','- 2026-12-29 · [SIR-D6-04　路径共享、计时及独立消融](atg_e10_mixed/sir_d6_04/README.md)')
insert(directory/'README.md','(sir_d6_03/README.md)','2026-12-29 · [SIR-D6-04　44 点短窗的路径共享验证](sir_d6_04/README.md)')
insert(docs/'TS_Predictor_Experiment_Log.md','## 2026-12-29 · SIR-D6-03','''## 2026-12-29 · SIR-D6-04 路径共享与预算分配

[推导和验证](atg_e10_mixed/sir_d6_04.md) · [整数费用和短窗实测](results/atg_e10_mixed/sir_d6_04/README.md)。两版沿用 R38、R10 的向量参数，重新组织误差传播，在同一系数的连续阈值之间复用十项输入。P128 在 44 点全部小于 R38，但两配置仍未达到 3%。180 次计时包括中断前 36 条核验过的记录。未开展正式全帧或源视频重编码。''')
def entry(key,cfg):
 r,=[x for x in take('bd_summary') if x['ref']=='Current'and x['label']==key and x['scope']==cfg]
 return ' / '.join(f"{float(r[k]):.5f}" for k in ['bd_y_pct','bd_u_pct','bd_v_pct','bd_611_pct']).replace('-','−')
insert(docs/'TS_Predictor_Results_Ledger.md','## 2026-12-29 · SIR-D6-03','''## 2026-12-29 · SIR-D6-04 冻结短窗

重训练 Current 参考，QP 22、27、32、37，固定决策整数重放与原生解码。复用五组 220 条历史记录，新增两套 88 条流共 2,848 帧，未补点。下表为 Y / U / V / 6∶1∶1 BD-rate，单位 %。

|候选|LB_HIGH 七片 32 帧|RA_HIGH 四片 C 33 帧|
|---|---|---|
'''+''.join('|'+k+'|'+entry(k,'LB7')+'|'+entry(k,'RAC')+'|\n'for k in ['P128','L128'])+'''
[版本目录](results/atg_e10_mixed/sir_d6_04/catalog.csv) · [各点与来源](results/atg_e10_mixed/sir_d6_04/ctc.csv) · [逐片](results/atg_e10_mixed/sir_d6_04/bd.csv) · [逐 QP 替换](results/atg_e10_mixed/sir_d6_04/qp.csv) · [解码时间](results/atg_e10_mixed/sir_d6_04/time_summary.csv)。''')
for f,v in pending.items():
 if f==name or f.parent==z:assert not re.search(r'(/home/|/mnt/|/tmp/|password|api[_-]?key|secret)',v,re.I),f
 for url in re.findall(r'\]\(([^)]+)\)',v):
  if f==name or f.parent==z or 'sir_d6_04' in url:
   assert (f.parent/url).resolve().is_file() or (f.parent/url).resolve() in pending,url
for f,v in pending.items():f.parent.mkdir(exist_ok=True,parents=True);put(f,v)
put(wk/'allow',''.join(v+'\n'for v in sorted(str(f.relative_to(m))for f in pending)))
print('documents',len(pending))

