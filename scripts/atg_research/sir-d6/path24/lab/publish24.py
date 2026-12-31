from twentyfour import *
def git(*args):return subprocess.check_output(['git','-C',m,*args],text=True).strip()
assert git('rev-parse','HEAD')=='7cc00b0988b55a7ab1c171877d5560b696b179c7'
assert git('branch','--show-current')=='codex/atg-e10-mixed'
assert not git('diff','--cached','--name-only')and not git('diff','--name-only')
pending={};target=docs/'atg_e10_mixed'
z=directory/'sir_d6_24';name=target/'sir_d6_24.md'
def insert(f,token,text):
 v=f.read_text();i=v.rfind('\n',0,v.index(token))+1;pending[f]=v[:i]+text+'\n\n'+v[i:]
h,rest=(pub24/'SIR-D6-24.md').read_text().split('\n',1)
pending[name]=h+'\n\n[验证索引](../results/atg_e10_mixed/sir_d6_24/README.md) · [四点结果](../results/atg_e10_mixed/sir_d6_24/bd_summary.csv) · [软件时间](../results/atg_e10_mixed/sir_d6_24/time_summary.csv) · [Pulse23](sir_d6_23.md)\n'+rest
for key in 'catalog cards checks packets panel ctc bd bd_summary qp qp_summary raw_rate time_points time_summary times drop unit stability memory negative frame_summary frame_points ready ready_negative compared rom effects state arithmetic division exact_native_summary exact_native gram_select gram_train linear usage probe_summary scores plane_cards plane_fits addr_summary flat_summary common rank supply post_summary packed bvi_summary bvi_points bvi_clips pre path_counts'.split():
 if key!='state':pending[z/(key+'.csv')]=(tb24/(key+'.csv')).read_text()
pending[z/'README.md']='''# SIR-D6-24　直接概率方向与路径强度

[研究报告](../../../atg_e10_mixed/sir_d6_24.md) · [初次程序](catalog.csv) · [冻结模型](cards.csv) · [去重构建](compared.csv) · [上一轮](../sir_d6_23/README.md)

## 冻结的短窗

- [窗口与输入](panel.csv) · [实际码量及分量](ctc.csv) · [同 QP](raw_rate.csv) · [逐片](bd.csv) · [四点汇总](bd_summary.csv) · [替换单点](qp.csv) · [替换汇总](qp_summary.csv) · [删片范围](stability.csv)。四个新候选共 176 点，复用参考 616 点。负 BD-rate 表示节省。QP 替换不能相加。
- [算术读写](packets.csv) · [重建哈希](checks.csv) · [R1 拒绝错误身份](negative.csv) · [R2 再次核验](ready.csv) · [R2 拒绝错误身份](ready_negative.csv)。R1、R2 仅赔率常量复用方式不同，对应同一套码流，不重复统计 BD-rate。
- [时间](time_summary.csv) · [六点](time_points.csv) · [轮换明细](times.csv) · [删轮](drop.csv) · [单位收益](unit.csv)。每点七个程序，cycle 0 预热，正式轮次为 1 到 7。新程序时间采用 R2。Current、567、Pulse23 为同批对照。
- [模型](memory.csv) · [两版只读数据](rom.csv) · [图像贡献](frame_summary.csv) · [逐点分解](frame_points.csv)。按实际文件计费，正数为比 Pulse23 多节省的百分点。total 为相对 Current 的节省。

## 机制证据与独立数据

- [中间行干预](probe_summary.csv) · [基础分数](scores.csv)。mask 的位值 1、2、4、8、16、32 分别对应主方向差分等级、主方向分档、入口、对数几率差、终点写回、路径统计。64 表示用分数近似对数几率差。mode 0 用原始行代替，1 为一阶，2 为二阶。额外费用为正时退步。
- [方向拟合](plane_fits.csv) · [整数模型](plane_cards.csv) · [整段重放](flat_summary.csv) · [地址及写回](addr_summary.csv)。kind 0 直接生成全部方向，1 保留原始行分档，2 为保留中间行分档的对照。fields 中 0、1、2、3 是常数、总分、原始行及差分。整数重放的正数表示新增节省。
- [拟合轨迹](gram_train.csv) · [开发轨迹](gram_select.csv) · [按阈值](usage.csv) · [线性对照](linear.csv) · [共享秩](rank.csv) · [共同尺度](common.csv) · [入口选择](supply.csv)。局部二次近似按整个分区总比特归一，正数表示估计可节省的百分点。
- [消融](effects.csv) · [组合](post_summary.csv) · [压紧版](packed.csv) · [复用次数](path_counts.csv)。整数节省相对 Pulse23，add 为相对同方向但未用强度的对照。short 和 wide 分别用八和十六个输入。
- [赔率穷举](division.csv) · [成对方向穷举](arithmetic.csv) · [主映射无除法对照](exact_native_summary.csv) · [其原始计时](exact_native.csv)。无除法对照属于 Pulse23 等价试验，不与本轮最终新版本混合。
- [BVI 预检](pre.csv) · [历史复核](bvi_summary.csv) · [逐流](bvi_points.csv) · [逐源](bvi_clips.csv)。BVI 只用历史可用点，不计算正式 BD-rate。

没有使用 CTC 训练、调参或选模型。未测视频重新编码时间，未开展正式全帧、服务器测试或 RTL 综合。'''
assert not any(f.exists()for f in pending)
insert(docs/'README.md','(atg_e10_mixed/sir_d6_23.md)','- 2026-12-30 · [SIR-D6-24　直接生成概率方向与共享系数路径强度](atg_e10_mixed/sir_d6_24.md) · [实验与分量](results/atg_e10_mixed/sir_d6_24/README.md)')
insert(target/'README.md','(sir_d6_23.md)','2026-12-30 · [SIR-D6-24　直接方向与路径共享](sir_d6_24.md) · [两次独立解码核验](../results/atg_e10_mixed/sir_d6_24/README.md)')
insert(docs/'results/README.md','(atg_e10_mixed/sir_d6_23/README.md)','- 2026-12-30 · [SIR-D6-24　四种直接方向与系数路径](atg_e10_mixed/sir_d6_24/README.md)')
insert(directory/'README.md','(sir_d6_23/README.md)','2026-12-30 · [SIR-D6-24　Axis24、Fold24、Band24、Joint24](sir_d6_24/README.md)')
insert(docs/'TS_Predictor_Experiment_Log.md','## 2026-12-30 · SIR-D6-23','''## 2026-12-30 · SIR-D6-24 直接方向与共同路径强度

[算法与分析](atg_e10_mixed/sir_d6_24.md) · [表格与验证](results/atg_e10_mixed/sir_d6_24/README.md)。主方向不再依赖完整中间概率行。由曲率投影和路径共用拟合得到 1/16 的整数温度修正，入口强度按路径构造。R2 共享普通与专用符号的赔率表并验证 R1 的同一码流。四版的 LB 七片保住 3%，Joint24 和 Pulse23 的增量很小。RA 及单位资源收益未达到目标。''')
def entry(n,s):
 r,=[v for v in tab24('bd_summary')if (v['label'],v['ref'],v['scope'])==(n,'Current',s)]
 return ' / '.join(f"{float(r['bd_'+c+'_pct']):.5f}"for c in ('y','u','v','611')).replace('-','−')
insert(docs/'TS_Predictor_Results_Ledger.md','## 2026-12-30 · SIR-D6-23','''## 2026-12-30 · SIR-D6-24 冻结短窗

重训练 Current 参考，固定决策整数重放，QP 22、27、32、37。复用 616 个参考点，新四版 176 个点。R1、R2 分别核验同一批 5,696 帧，无补点。单位为 %，按 Y / U / V / 6∶1∶1 排列。

|候选|LB_HIGH 七片 32 帧|RA_HIGH 四片 C 33 帧|
|---|---|---|
'''+''.join('|'+k+'|'+entry(k,'LB7')+'|'+entry(k,'RAC')+'|\n'for k in ('Axis24','Fold24','Band24','Joint24'))+'''
[版本](results/atg_e10_mixed/sir_d6_24/catalog.csv) · [R2](results/atg_e10_mixed/sir_d6_24/ready.csv) · [逐点](results/atg_e10_mixed/sir_d6_24/ctc.csv) · [逐片](results/atg_e10_mixed/sir_d6_24/bd.csv) · [逐 QP 替换](results/atg_e10_mixed/sir_d6_24/qp.csv) · [六点计时](results/atg_e10_mixed/sir_d6_24/time_summary.csv)。无正式全帧、重新编码时间或 BVI 独立四点。''')
for f,v in pending.items():
 if f==name or f.parent==z:assert not re.search(r'(/home/|/mnt/|/tmp/|password|api[_-]?key|secret)',v,re.I),f
 for url in re.findall(r'\]\(([^)]+)\)',v):
  if url.startswith('https://'):continue
  if f==name or f.parent==z or 'sir_d6_24'in url:assert (f.parent/url).resolve().is_file()or (f.parent/url).resolve() in pending,url
for f,v in pending.items():f.parent.mkdir(exist_ok=True,parents=True);put(f,v)
put(work24/'allow',''.join(v+'\n'for v in sorted(str(f.relative_to(m))for f in pending)))
print('documents',len(pending))
