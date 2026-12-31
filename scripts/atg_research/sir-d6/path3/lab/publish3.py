from proj import *
def git(*args):return subprocess.check_output(['git','-C',m,*args]).decode().strip()
assert git('rev-parse','HEAD')=='ebcf22c12ff66aa4c2130a295e5f388e900c53f8'
assert git('branch','--show-current')=='codex/atg-e10-mixed'
assert not git('diff','--cached','--name-only')and not git('diff','--name-only')
target=docs/'atg_e10_mixed';z=directory/'sir_d6_03';name=target/'sir_d6_03.md';pending={}
def insert(f,token,text):
 v=f.read_text();i=v.rfind('\n',0,v.index(token))+1;pending[f]=v[:i]+text+'\n\n'+v[i:]
head,tail=(dist/'SIR-D6-03.md').read_text().split('\n',1)
pending[name]=head+'\n\n[分组结果](../results/atg_e10_mixed/sir_d6_03/bd_summary.csv) · [复核数据](../results/atg_e10_mixed/sir_d6_03/README.md) · [前期条件变化模型](sir_d6_02.md)\n'+tail
for key in 'panel ctc match raw_rate bd bd_summary qp qp_summary time_points time_summary times negative memory ep bvi_charges bvi_bits bvi_roles bvi_fixed holdout scalar quant0'.split():pending[z/(key+'.csv')]=(tb/(key+'.csv')).read_text()
for key in ['J16_select_summary','block_select_summary']:
 v=[{k:u for k,u in row.items()if not re.fullmatch('r[0-9]+',k)}for row in take(key)]
 export('guide_'+key,v)
 pending[z/(key+'.csv')]=(tb/('guide_'+key+'.csv')).read_text()
weights={r['label']:r['coefficient_file']for r in take('memory')};weights['A4']=sha(d5/'models/BV_A4.net')
records=[]
for label,rows in by(take('ctc'),lambda v:v['label']).items():
 assert len(rows)==44 and len(set(r['decoder']for r in rows))==1
 records.append(dict(experiment='SIR-D6-03B-R1',label=label,identifier=rows[0]['identity'],model=weights.get(label,'host'),reader=rows[0]['decoder'],points=len(rows),frames=sum(int(r['checked'])for r in rows),anchor='Current',kind='frozen replay + native decode'if label in ('R38','R10')else 'prior verified records',scope='LB7 32f / RA C 33f',qp='22 27 32 37',pair=sha(dist/'pair.json')))
export('entries',records);pending[z/'catalog.csv']=(tb/'entries.csv').read_text()
pending[z/'README.md']='''# SIR-D6-03　条件写入与延迟校准

[技术报告与公式](../../../atg_e10_mixed/sir_d6_03.md) · [上一阶段](../sir_d6_02/README.md)

## CTC 冻结验证

- [目录](catalog.csv) · [输入点](panel.csv) · [实际码量和分量](ctc.csv) · [重建摘要](match.csv) · [单点码率](raw_rate.csv)。四组历史点沿用上轮冻结记录和哈希。Current、567、Flux8 原文件再次逐字节复现。R38 与 R10 各新增 44 个整数重放和独立解码结果。计入额外信令，去除 SEI。PSNR 来自哈希比对一致的参考重建，未重新编码视频。
- [逐序列](bd.csv) · [组别均值](bd_summary.csv) · [逐序列逐 QP](qp.csv) · [分 QP 汇总](qp_summary.csv)。分别积分 Y、U、V 并按 6∶1∶1 合成。负数有利。单 QP 表只替换该点，其余三点保留参考，不直接相加。配置内按片等权，LB7 含 LBC 和 LBE，RAC 仅为四片 C。
- [时间汇总](time_summary.csv) · [逐点](time_points.csv) · [逐轮 CPU 和墙钟](times.csv) · [模型开销](memory.csv) · [旁路位转入次数](ep.csv) · [错误标识验证](negative.csv)。识别旧流的负向测试使用新专用程序，不影响原 Current 的独立回退。时间包含启动、模型装载和重建哈希，预热后取五轮中位数，每点固定逻辑核，时间比再等权。未复测 A4。模型存储相对 567，宿主不在增量内。

## BVI-DVC

- [四源写入方案](J16_select_summary.csv) · [四源校准对照](block_select_summary.csv) · [六源冻结消融](holdout.csv) · [冻结版本逐流](bvi_fixed.csv) · [接收位置归因](bvi_roles.csv)。名义节省以正数表示。四源写入表的 extra 相对 567，校准及六源的 gain 相对 Flux8，均以 BVI 原文件比特为分母。写入方案改变历史状态对当前条件的保留比例。38 组与 10 组分别使用任务级与 N01～N09 加旁路的在线校准。归因由接收位置计价，不等同于独立消融。
- [六源整数重放](bvi_charges.csv) · [逐流明细](bvi_bits.csv) · [标量和 AVX2](scalar.csv) · [重训量化差别](quant0.csv)。本实验的重放计费包括终止、标识、转义。以原文件含 SEI 的总比特归一，按源等权，正数有利。Write8、Cal38 仅为离线计量。不能将正数直接解释为 CTC 或实际闭环 BD-rate。六个源有历史暴露。
'''
assert not any(f.exists()for f in pending)
insert(docs/'README.md','(atg_e10_mixed/sir_d6_02.md)','- 2026-12-29 · [SIR-D6-03　任务校准与历史更新](atg_e10_mixed/sir_d6_03.md) · [曲线、计时及消融](results/atg_e10_mixed/sir_d6_03/README.md)')
insert(target/'README.md','(sir_d6_02.md)','2026-12-29 · [SIR-D6-03　两种时间尺度的概率校准](sir_d6_03.md) · [直接对照](../results/atg_e10_mixed/sir_d6_03/bd_summary.csv)')
insert(docs/'results/README.md','(atg_e10_mixed/sir_d6_02/README.md)','- 2026-12-29 · [SIR-D6-03　R38、R10 冻结短窗与 BVI 消融](atg_e10_mixed/sir_d6_03/README.md)')
insert(directory/'README.md','(sir_d6_02/README.md)','2026-12-29 · [SIR-D6-03　44 条短流上的分组校准](sir_d6_03/README.md)')
insert(docs/'TS_Predictor_Experiment_Log.md','## 2026-12-29 · SIR-D6-02','''## 2026-12-29 · SIR-D6-03 历史写入与可延迟概率校准

[推导与验证](atg_e10_mixed/sir_d6_03.md) · [实际码量与计时](results/atg_e10_mixed/sir_d6_03/README.md)。冻结 R38、R10 后复用 44 条 CTC 旧轨迹，对两套新增流作原生重建核验。BVI 整数重放将历史写入与可靠性校准分开。早期第 33 项分组映射纠正后才开展六源复核。两配置均未达到 3%，继续以独立非 CTC 数据研究。未重编码源视频或开展正式全帧测试。''')
def entry(key,cfg):
 r,=[x for x in take('bd_summary') if x['ref']=='Current'and x['label']==key and x['scope']==cfg]
 return ' / '.join(f"{float(r[k]):.5f}" for k in ['bd_y_pct','bd_u_pct','bd_v_pct','bd_611_pct']).replace('-','−')
insert(docs/'TS_Predictor_Results_Ledger.md','## 2026-12-29 · SIR-D6-02','''## 2026-12-29 · SIR-D6-03 冻结短窗

重训练 Current 参考，QP 22、27、32、37，固定决策整数重放与原生解码。复用四组 176 条历史记录，新增两套 88 条流共 2,848 帧，未补点。下表为 Y / U / V / 6∶1∶1 BD-rate，单位 %。

|候选|LB_HIGH 七片 32 帧|RA_HIGH 四片 C 33 帧|
|---|---|---|
'''+''.join('|'+k+'|'+entry(k,'LB7')+'|'+entry(k,'RAC')+'|\n'for k in ['R38','R10'])+'''
[版本目录](results/atg_e10_mixed/sir_d6_03/catalog.csv) · [原始点及来源](results/atg_e10_mixed/sir_d6_03/ctc.csv) · [逐片](results/atg_e10_mixed/sir_d6_03/bd.csv) · [逐 QP 替换](results/atg_e10_mixed/sir_d6_03/qp.csv) · [计时](results/atg_e10_mixed/sir_d6_03/time_summary.csv)。''')
for f,v in pending.items():
 if f==name or f.parent==z:assert not re.search(r'(/home/|/mnt/|/tmp/|password|api[_-]?key|secret)',v,re.I),f
 for url in re.findall(r'\]\(([^)]+)\)',v):
  if f==name or f.parent==z or 'sir_d6_03' in url:
   assert (f.parent/url).resolve().is_file() or (f.parent/url).resolve()in pending,url
for f,v in pending.items():f.parent.mkdir(exist_ok=True,parents=True);put(f,v)
put(wk/'allow',''.join(v+'\n'for v in sorted(str(f.relative_to(m))for f in pending)))
print('documents',len(pending))
