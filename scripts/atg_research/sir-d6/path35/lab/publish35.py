from thirtyfive import *
from paper35 import paper,table
from local35 import check
def git(*args):return subprocess.check_output(['git','-C',m,*args],text=True).strip()
assert git('rev-parse','HEAD')==git('rev-parse','origin/codex/atg-e10-mixed')=='4f72fdc1f7254912312fbb8a9909bdd51285fee1'
assert git('branch','--show-current')=='codex/atg-e10-mixed'
assert not git('diff','--cached','--name-only')and not git('diff','--name-only')
assert (r35/'logs/verify').read_text().strip().endswith('verified training trajectory, all controls, integer bounds, native identities, two timing campaigns and report')
assert (r35/'logs/kit').read_text().strip().endswith('validated True')
check()
pending={};target=docs/'atg_e10_mixed'
z=directory/'sir_d6_35';name=target/'sir_d6_35.md'
def insert(f,token,text):
 v=f.read_text();i=v.rfind('\n',0,v.index(token))+1;pending[f]=v[:i]+text+'\n\n'+v[i:]
h,rest=paper(False).split('\n',1)
pending[name]=h+'\n\n[核验索引](../results/atg_e10_mixed/sir_d6_35/README.md) · [直接积分](../results/atg_e10_mixed/sir_d6_35/bd_summary.csv) · [双批计时](../results/atg_e10_mixed/sir_d6_35/dual.csv) · [技术起点](sir_d6_34.md)\n'+rest
for key in 'catalog versions resources limits operations path_counts basis example ctc historical bd bd_summary qp qp_summary raw_rate matched matched_qp omit timing reversed dual_points dual efficiency component component_points split allocation incidence use policy roll options gradient projection formula chain_total fit more_total native_check deployed fee_check fee_select net_check net_select seq_check seq_select pilot_roll flat_roll sensitivity final_negative repeat'.split():
 pending[z/(key+'.csv')]=(tb35/(key+'.csv')).read_text()
pending[z/'README.md']='''# SIR-D6-35　系数路径与校准写回

[理论和完整说明](../../../atg_e10_mixed/sir_d6_35.md) · [版本标识](catalog.csv) · [布局和摘要](versions.csv) · [技术起点](../sir_d6_34/README.md)

## 固定决策 CTC 短窗

- [源点及计费总量](ctc.csv) · [历史对照](historical.csv) · [逐片四点](bd.csv) · [平均](bd_summary.csv) · [单个 QP 替换](qp.csv) · [分 QP 平均](qp_summary.csv)。新增 Pool35、End35、Line35，参考 Current、567、Radius34。A4、Joint27、Slim30 复用同条件记录。CTC 仅用于冻结后验证。负值为节码。
- [原始码量差](raw_rate.csv) · [直接逐点比较](matched.csv) · [同 QP 均值](matched_qp.csv) · [逐次剔除一片](omit.csv)。单点替换积分与实际同点码率差分列，均不相加。
- [逐语法费用分解](component.csv) · [逐点](component_points.csv)。Pool、End、Line、total 分别指 Radius34 到 Pool35、Pool35 到 End35、End35 到 Line35、Radius34 到 Line35 的名义费用节省。每条流都按同一 Current 计费比特归一，正值为改善。
- [初批原始计时](timing.csv) · [反序复测](reversed.csv) · [分点](dual_points.csv) · [合并和配对](dual.csv) · [单位收益](efficiency.csv)。两批各一次预热和六轮正式计时。AB 逐点合并十二次有效计时重取各程序中位数。保留两批反向趋势，不声称稳定提速。

## 设计与独立复核

- [片源分区](split.csv) · [读出槽分配](allocation.csv) · [任务与上下文](incidence.csv) · [开发调用](use.csv) · [冻结权值干预](policy.csv) · [训练设置](options.csv) · [18 个结构](roll.csv) · [校准合并](gradient.csv)。增量用 Current 整流文件归一，正值为改善。
- [投影](projection.csv) · [首轮公式](formula.csv) · [首轮验证](chain_total.csv) · [后续公式](fit.csv) · [整数重放](more_total.csv)。最终 Line35 对应 Together_line2，第一级后使用两组 24 维参数及 18 个行号项。
- [实际样例](example.csv) · [投影输入](basis.csv) · [整数边界](limits.csv) · [资源](resources.csv) · [事件次数](path_counts.csv) · [逻辑运算](operations.csv)。次数以常规位为分母。软件计时与硬件关键路径分开分析。
- [开发预检](deployed.csv) · [逐点](fee_select.csv) · [按片](seq_select.csv) · [配置](net_select.csv) · [历史复核](native_check.csv) · [逐点](fee_check.csv) · [按片](seq_check.csv) · [配置](net_check.csv) · [信令反例](final_negative.csv) · [复训](repeat.csv)。
- [开发计时](pilot_roll.csv) · [紧凑布局](flat_roll.csv) · [删轮](sensitivity.csv)。Line35 在首批开发计时使用原始实现。最终冻结应用采用 Front 紧凑实现。未执行完整视频重编码、正式全帧或服务器队列。
'''
assert not any(f.exists()for f in pending)
insert(docs/'README.md','(atg_e10_mixed/sir_d6_34.md)','- 2026-12-30 · [SIR-D6-35　系数路径的联合校准与终点写回](atg_e10_mixed/sir_d6_35.md) · [短窗与复测](results/atg_e10_mixed/sir_d6_35/README.md)')
insert(target/'README.md','(sir_d6_34.md)','2026-12-30 · [SIR-D6-35　系数路径的联合校准](sir_d6_35.md) · [码量和效率](../results/atg_e10_mixed/sir_d6_35/README.md)')
insert(docs/'results/README.md','(atg_e10_mixed/sir_d6_34/README.md)','- 2026-12-30 · [SIR-D6-35　Pool35、End35、Line35](atg_e10_mixed/sir_d6_35/README.md)')
insert(directory/'README.md','(sir_d6_34/README.md)','2026-12-30 · [SIR-D6-35　路径校准、直接比较和反序计时](sir_d6_35/README.md)')
insert(docs/'TS_Predictor_Experiment_Log.md','## 2026-12-30 · SIR-D6-34','''## 2026-12-30 · SIR-D6-35　联合幅值校准与终点写回

[实现与依据](atg_e10_mixed/sir_d6_35.md) · [结果索引](results/atg_e10_mixed/sir_d6_35/README.md)。保留显著性单独更新，将幅值误差沿实际访问路径合并。Pool35 固定权值来自 Radius34，共同标定减少 48 B。相对 Radius34 直接积分，LB、RA 改善 0.00417%、0.00527%，11 条曲线均改善。两批六点解码顺序相反，合并后 Pool35 为 106.399%，Radius34 为 106.385%。同轮与单程序中位数比均不支持稳定提速。Line35 复用入口投影，收回 End35 的部分损失。两版均作为机制对照保留。''')
tab=table('曲线|范围|Y %|U %|V %|6∶1∶1 %',[(x['label'],x['scope'],*[format(float(x[k]),'.5f')for k in ('bd_y_pct','bd_u_pct','bd_v_pct','bd_611_pct')])for x in tab35('bd_summary')if x['ref']=='Current'and x['scope']in ('LB7','RAC')and x['label']in ('Pool35','End35','Line35')])
insert(docs/'TS_Predictor_Results_Ledger.md','## 2026-12-30 · SIR-D6-34','''## 2026-12-30 · SIR-D6-35　系数路径短窗结果

相对重训练 Current。LB_HIGH 七片 C/E 各 32 帧、RA_HIGH 同名四片 C 各 33 帧，QP 22、27、32、37。固定编码决策，整数算术写入和独立原生解码，三版各 44 点，合计 4,272 帧次哈希一致。无补点。另有 BVI 预检和历史复核 8、35 流，共 3,084 帧次。无 BVI 四点 BD-rate 和正式全帧结果。

'''+tab+'''

[身份](results/atg_e10_mixed/sir_d6_35/catalog.csv) · [逐点码量及 PSNR](results/atg_e10_mixed/sir_d6_35/ctc.csv) · [逐片](results/atg_e10_mixed/sir_d6_35/bd.csv) · [逐 QP](results/atg_e10_mixed/sir_d6_35/qp.csv) · [复核](results/atg_e10_mixed/sir_d6_35/native_check.csv)''')
for f,v in pending.items():
 if f==name or f.parent==z:assert not re.search(r'(/home/|/mnt/|/tmp/|password|api[_-]?key|secret)',v,re.I),f
 for url in re.findall(r'\]\(([^)]+)\)',v):
  if url.startswith('https://'):continue
  if f==name or f.parent==z or 'sir_d6_35'in url:assert (f.parent/url).resolve().is_file()or (f.parent/url).resolve()in pending,url
for f,v in pending.items():f.parent.mkdir(exist_ok=True,parents=True);put(f,v)
put(work35/'allow',''.join(v+'\n'for v in sorted(str(f.relative_to(m))for f in pending)))
print('documents',len(pending))
