from six import *
def git(*args):return subprocess.check_output(['git','-C',m,*args]).decode().strip()
assert git('rev-parse','HEAD')=='9d76830b2d25e118f0d118ff64958b25a5f03193'
assert git('branch','--show-current')=='codex/atg-e10-mixed'
assert not git('diff','--cached','--name-only') and not git('diff','--name-only')
target=docs/'atg_e10_mixed';z=directory/'sir_d6_06';name=target/'sir_d6_06.md';pending={}
def insert(f,token,text):
 v=f.read_text();i=v.rfind('\n',0,v.index(token))+1;pending[f]=v[:i]+text+'\n\n'+v[i:]
head,tail=(dist/'SIR-D6-06.md').read_text().split('\n',1)
pending[name]=head+'\n\n[四点汇总](../results/atg_e10_mixed/sir_d6_06/bd_summary.csv) · [结果索引](../results/atg_e10_mixed/sir_d6_06/README.md) · [原上下文更新初筛](sir_d6_05_context.md) · [C8 和 C4](sir_d6_05.md)\n'+tail
for key in 'catalog panel ctc match raw_rate bd bd_summary qp qp_summary time_points time_summary times negative memory ep bvi_charges bvi_bits point_differences sensitivity bounds stability cash credit_units credit_tasks credit_clips ctc_scope ab_points ab_roll queue_roll variants fee_summary feedback flat_summary split_summary'.split():
 pending[z/(key+'.csv')]=(tb/(key+'.csv')).read_text()
pending[z/'README.md']='''# SIR-D6-06　条件均值与系数路径

[推导、模型、手算例及测量边界](../../../atg_e10_mixed/sir_d6_06.md) · [版本目录](catalog.csv) · [矩阵和输入](panel.csv) · [逐帧核验记录摘要](match.csv) · [身份不匹配检查](negative.csv)

## 短窗四点

- [逐点码量与 PSNR](ctc.csv) · [逐片直接比较](bd.csv) · [等权汇总](bd_summary.csv) · [逐 QP 单点替换](qp.csv) · [替换汇总](qp_summary.csv) · [原始单点比率](raw_rate.csv) · [实际码量差](point_differences.csv) · [每次去掉一个片源](stability.csv)。原 Current 固定决策。LB7 包含 LBC 和 LBE，RAC 只有同名四片 C。SEI 不计，身份信令计入。BD-rate 负值有利。每项替换保留另三点，结果不能相加。
- [解码汇总](time_summary.csv) · [逐点中位数](time_points.csv) · [逐轮计时](times.csv) · [相对 C8 的波动](sensitivity.csv) · [模型与动态状态](memory.csv) · [整数界限](bounds.csv) · [实际事件和更新次数](ctc_scope.csv) · [旁路转入](ep.csv)。计时含进程启动和模型加载。cycle 0 仅预热。存储按字节，net 不含 567，wideBytes 为未压紧的核验对象。
- [费用分解](fee_summary.csv) · [逐片对应值](cash.csv) · [分支](credit_units.csv) · [语法任务](credit_tasks.csv) · [逐片分支](credit_clips.csv)。分母为 Current 计费比特，正值有利。base 和 prev 为 567 对 Current 及 C8 对 567。gain、fold_only、light、joint 为相对 C8 的漂移、路径含重训、合用和交互名义费用。initial、later 为漂移首帧和后续。integer、fold_integer 为区间费用，actual、fold_actual 为最终码量。

## BVI-DVC

- [冻结后 35 流实际文件重放](bvi_charges.csv) · [逐流](bvi_bits.csv)。以原始文件含 SEI 比特为分母，正值有利。未计算此集合的 BD-rate。复核片源曾在历史实验中出现。
- [独立名义费用与交互](ab_roll.csv) · [明细](ab_points.csv) · [不同状态宽度与写回方式](variants.csv) · [延迟队列](queue_roll.csv) · [不同反馈目的地](feedback.csv) · [二阶估算](flat_summary.csv) · [分角色二阶估算](split_summary.csv)。train、select、check 分别指 19 个拟合、4 个选型、6 个历史复核片源。漂移状态在最终概率行生成后更新，原 CABAC 窗口和旧评分历史保持原更新路径。旧慢窗试验见[上期附记](../../../atg_e10_mixed/sir_d6_05_context.md)，不计入两项结果。
'''
assert not any(f.exists()for f in pending)
insert(docs/'README.md','(atg_e10_mixed/sir_d6_05.md)','- 2026-12-29 · [SIR-D6-06　条件均值与系数路径末端写回](atg_e10_mixed/sir_d6_06.md) · [结果表](results/atg_e10_mixed/sir_d6_06/README.md)')
insert(target/'README.md','(sir_d6_05.md)','2026-12-29 · [SIR-D6-06　Drift16 和 Fold16](sir_d6_06.md) · [实测结果](../results/atg_e10_mixed/sir_d6_06/bd_summary.csv)')
insert(docs/'results/README.md','(atg_e10_mixed/sir_d6_05/README.md)','- 2026-12-29 · [SIR-D6-06　条件均值及路径重构](atg_e10_mixed/sir_d6_06/README.md)')
insert(directory/'README.md','(sir_d6_05/README.md)','2026-12-29 · [SIR-D6-06　条件均值与路径写回](sir_d6_06/README.md)')
insert(docs/'TS_Predictor_Experiment_Log.md','## 2026-12-29 · SIR-D6-05','''## 2026-12-29 · SIR-D6-06 条件均值与系数路径末端写回

[推导与实测](atg_e10_mixed/sir_d6_06.md) · [结果索引](results/atg_e10_mixed/sir_d6_06/README.md)。新增状态只累积实际输出行与基础行之差，原上下文反馈保留为储备。以路径终点为短状态写入时机，去掉 666 个不可达入口。Fold16 的 11 条短窗曲线都优于 C8，固定权值减少 15,984 B，六点解码时间略增，两配置均未达到 3%。工作环境在汇总时重启，重验 44 点并在同次后续启动下完成六点计时。''')
def entry(key,cfg):
 r,=[x for x in take('bd_summary') if x['ref']=='Current'and x['label']==key and x['scope']==cfg]
 return ' / '.join(f"{float(r[k]):.5f}" for k in ['bd_y_pct','bd_u_pct','bd_v_pct','bd_611_pct']).replace('-','−')
insert(docs/'TS_Predictor_Results_Ledger.md','## 2026-12-29 · SIR-D6-05','''## 2026-12-29 · SIR-D6-06 冻结短窗

重训练 Current 参考，QP 22、27、32、37，固定决策整数重放与原生解码。五组 220 条历史记录，两套新增 88 条流共 2,848 帧，未补点。下表为 Y / U / V / 6∶1∶1 BD-rate，单位 %。

|候选|LB_HIGH 七片 32 帧|RA_HIGH 四片 C 33 帧|
|---|---|---|
'''+''.join('|'+k+'|'+entry(k,'LB7')+'|'+entry(k,'RAC')+'|\n'for k in ['Drift16','Fold16'])+'''
[版本目录](results/atg_e10_mixed/sir_d6_06/catalog.csv) · [各点与来源](results/atg_e10_mixed/sir_d6_06/ctc.csv) · [逐片](results/atg_e10_mixed/sir_d6_06/bd.csv) · [逐 QP 替换](results/atg_e10_mixed/sir_d6_06/qp.csv) · [解码时间](results/atg_e10_mixed/sir_d6_06/time_summary.csv)。[BVI 文件重放](results/atg_e10_mixed/sir_d6_06/bvi_charges.csv)未测 BD-rate。未测视频全编码器。''')
for f,v in pending.items():
 if f==name or f.parent==z:assert not re.search(r'(/home/|/mnt/|/tmp/|password|api[_-]?key|secret)',v,re.I),f
 for url in re.findall(r'\]\(([^)]+)\)',v):
  if f==name or f.parent==z or 'sir_d6_06' in url:
   assert (f.parent/url).resolve().is_file() or (f.parent/url).resolve() in pending,url
for f,v in pending.items():f.parent.mkdir(exist_ok=True,parents=True);put(f,v)
put(wk/'allow',''.join(v+'\n'for v in sorted(str(f.relative_to(m))for f in pending)))
print('documents',len(pending))
