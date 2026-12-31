from thirtyfour import *
from paper34 import paper,table
from verify_local34 import verify_local
def git(*args):return subprocess.check_output(['git','-C',m,*args],text=True).strip()
assert git('rev-parse','HEAD')==git('rev-parse','origin/codex/atg-e10-mixed')=='369a2180da01ed5990e299dd577a4df5f1853e64'
assert git('branch','--show-current')=='codex/atg-e10-mixed'
assert not git('diff','--cached','--name-only')and not git('diff','--name-only')
assert (r34/'logs/verify').read_text().strip().endswith('Finished local validation True')
assert (r34/'logs/kit').read_text().strip().endswith('validated True')
verify_local()
pending={};target=docs/'atg_e10_mixed'
z=directory/'sir_d6_34';name=target/'sir_d6_34.md'
def insert(f,token,text):
 v=f.read_text();i=v.rfind('\n',0,v.index(token))+1;pending[f]=v[:i]+text+'\n\n'+v[i:]
h,rest=paper(False).split('\n',1)
pending[name]=h+'\n\n[验证索引](../results/atg_e10_mixed/sir_d6_34/README.md) · [直接比较](../results/atg_e10_mixed/sir_d6_34/bd_summary.csv) · [单位收益](../results/atg_e10_mixed/sir_d6_34/unit.csv) · [原实现](sir_d6_33.md)\n'+rest
for key in 'catalog cards memory sections native_check native_select net_check net_select seq_check seq_select fee_check fee_select negative repeat pilot_points pilot_roll pilot_time timecheck ctc historical bd bd_summary qp qp_summary raw_rate matched matched_qp omit timing time_points time_summary unit drop example orbit_cards orbit_total gap node_total hold_total share_total contrast axis split'.split():
 pending[z/(key+'.csv')]=(tb34/(key+'.csv')).read_text()
pending[z/'README.md']='''# SIR-D6-34　相对末位置与联合观测

[报告](../../../atg_e10_mixed/sir_d6_34.md) · [实验身份](catalog.csv) · [三版参数](cards.csv) · [逐通道算例](example.csv) · [D6-33](../sir_d6_33/README.md)

## 固定决策短窗

- [实际计费源点](ctc.csv) · [历史参照](historical.csv) · [四点逐片](bd.csv) · [配置内平均](bd_summary.csv) · [按单个 QP 替换](qp.csv) · [替换后平均](qp_summary.csv)。新版本为 Refit34、Radius34 和 Offset34，另三项为原版参考。A4、Joint27 复用旧版本已核验曲线。输入和结果以 cid、版本及指纹定位，PSNR 来自相同重建。短窗 BD-rate 负数表示改善。
- [相对 Current 和 567 的逐点实际费率](raw_rate.csv) · [相对 Slim30 和 Refit34 的逐点差](matched.csv) · [同 QP 均值](matched_qp.csv) · [逐片剔除](omit.csv)。每条曲线直接积分，单点费率差与单点替换结果分列。
- [八维状态和固定数据](memory.csv) · [二进制分段](sections.csv) · [逐轮](timing.csv) · [分点 CPU](time_points.csv) · [汇总](time_summary.csv) · [删轮](drop.csv) · [单位性能](unit.csv)。第 0 轮预热。六点六程序各六轮，逐点进程 CPU 中位数求比，各点等权。没有测完整视频编码时间。

## BVI-DVC

- [分区](split.csv) · [教师差距](gap.csv) · [节点观测](node_total.csv) · [历史分配](share_total.csv) · [短期记忆](hold_total.csv) · [80 项交叉检验](axis.csv) · [同旧地址的条件检验](contrast.csv)。后三项诊断对照不能直接换算为真实 BD-rate。
- [九种分配方案](orbit_cards.csv) · [开发载荷](orbit_total.csv) · [独立目录重复训练](repeat.csv) · [错误信令](negative.csv)。p0 是浮点续训后打包的定点模型，p1 再经过量化感知训练。最终三版均取 p0。开发和复核分开。
- [预检](native_select.csv) · [逐点](fee_select.csv) · [逐片](seq_select.csv) · [均值](net_select.csv) · [历史复核](native_check.csv) · [逐点](fee_check.csv) · [逐片](seq_check.csv) · [均值](net_check.csv)。BVI 以 Current 整流文件归一，正值表示节省。参考流重放并核对既有摘要，checked 为此次候选新解码帧次。
- [预检计时](pilot_time.csv) · [逐点](pilot_points.csv) · [开发平均](pilot_roll.csv) · [敏感性检查](timecheck.csv)。限固定四个开发点，未混入 CTC 计时。没有正式全帧或服务器任务。
'''
assert not any(f.exists()for f in pending)
insert(docs/'README.md','(atg_e10_mixed/sir_d6_33.md)','- 2026-12-30 · [SIR-D6-34　末非零位置和系数观测](atg_e10_mixed/sir_d6_34.md) · [直接增量和计时](results/atg_e10_mixed/sir_d6_34/README.md)')
insert(target/'README.md','(sir_d6_33.md)','2026-12-30 · [SIR-D6-34　相对坐标与四表重分配](sir_d6_34.md) · [短窗与复核](../results/atg_e10_mixed/sir_d6_34/README.md)')
insert(docs/'results/README.md','(atg_e10_mixed/sir_d6_33/README.md)','- 2026-12-30 · [SIR-D6-34　Refit34、Radius34 和 Offset34](atg_e10_mixed/sir_d6_34/README.md)')
insert(directory/'README.md','(sir_d6_33/README.md)','2026-12-30 · [SIR-D6-34　末非零位置、短窗曲线和单位成本](sir_d6_34/README.md)')
insert(docs/'TS_Predictor_Experiment_Log.md','## 2026-12-30 · SIR-D6-33','''## 2026-12-30 · SIR-D6-34　相对末非零位置

[数学依据与实现](atg_e10_mixed/sir_d6_34.md) · [复核与计时](results/atg_e10_mixed/sir_d6_34/README.md)。从相同旧地址内的方向差异构造新的四表地址，另外验证节点投影及分组状态。Radius34 在 BVI-DVC 35 条历史复核流上对精简 Slim30 全部节码。固定决策 CTC 短窗直接对 Slim30 的 LB、RA 增量为 −0.01588%、−0.02534%，直接对同轮原地址续训对照为 −0.01456%、−0.02040%。六点解码时间为 Current 的 106.557%，Slim30 同批为 106.496%。两者固定 26,540 B，任务状态和节点缓存共 640 B。三份模型各经两次相同设置训练，六个检查点逐字节复现。仍未达到双配置 3% 目标。''')
tab=table('曲线|范围|Y %|U %|V %|6∶1∶1 %',[(x['label'],x['scope'],*[format(float(x[k]),'.5f')for k in ('bd_y_pct','bd_u_pct','bd_v_pct','bd_611_pct')])for x in tab34('bd_summary')if x['ref']=='Current'and x['scope']in ('LB7','RAC')and x['label']in ('Refit34','Radius34','Offset34')])
insert(docs/'TS_Predictor_Results_Ledger.md','## 2026-12-30 · SIR-D6-33','''## 2026-12-30 · SIR-D6-34　相对坐标四点结果

相对重训练 Current。LB_HIGH 七片 C/E 各 32 帧，RA_HIGH 四片 C 各 33 帧，QP 22、27、32、37。固定原始决策，实际整数码流写入和独立原生解码。三个候选各 44 点，4,272 帧次 MD5 一致。无补点，无正式全帧数据。BVI 预检和历史复核各 8、35 流，另计 3,084 帧次核验，未计算 BVI BD-rate。

'''+tab+'''

[身份](results/atg_e10_mixed/sir_d6_34/catalog.csv) · [计费和 PSNR](results/atg_e10_mixed/sir_d6_34/ctc.csv) · [逐序列](results/atg_e10_mixed/sir_d6_34/bd.csv) · [逐 QP](results/atg_e10_mixed/sir_d6_34/qp.csv) · [独立复核](results/atg_e10_mixed/sir_d6_34/native_check.csv)''')
for f,v in pending.items():
 if f==name or f.parent==z:assert not re.search(r'(/home/|/mnt/|/tmp/|password|api[_-]?key|secret)',v,re.I),f
 for url in re.findall(r'\]\(([^)]+)\)',v):
  if url.startswith('https://'):continue
  if f==name or f.parent==z or 'sir_d6_34'in url:assert (f.parent/url).resolve().is_file()or (f.parent/url).resolve()in pending,url
for f,v in pending.items():f.parent.mkdir(exist_ok=True,parents=True);put(f,v)
put(work34/'allow',''.join(v+'\n'for v in sorted(str(f.relative_to(m))for f in pending)))
print('documents',len(pending))
