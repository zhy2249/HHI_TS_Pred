from twentythree import *
def git(*args):return subprocess.check_output(['git','-C',m,*args],text=True).strip()
assert git('rev-parse','HEAD')=='3217f7eeeea6cf48b2585566b485c70571e434cc'
assert git('branch','--show-current')=='codex/atg-e10-mixed'
assert not git('diff','--cached','--name-only')and not git('diff','--name-only')
pending={};target=docs/'atg_e10_mixed'
z=directory/'sir_d6_23';name=target/'sir_d6_23.md'
def insert(f,token,text):
 v=f.read_text();i=v.rfind('\n',0,v.index(token))+1;pending[f]=v[:i]+text+'\n\n'+v[i:]
h,rest=(pub23/'SIR-D6-23.md').read_text().split('\n',1)
pending[name]=h+'\n\n[验证索引](../results/atg_e10_mixed/sir_d6_23/README.md) · [四点汇总](../results/atg_e10_mixed/sir_d6_23/bd_summary.csv) · [六点耗时](../results/atg_e10_mixed/sir_d6_23/time_summary.csv) · [上轮](sir_d6_22.md)\n'+rest
for key in 'catalog cards checks packets panel ctc bd bd_summary qp qp_summary raw_rate time_points time_summary times drop unit stability memory binaries negative frame_summary frame_points effects cross_summary cross_points state bounds scalar example bvi_summary bvi_points pre axes_variable axes_eight search_variable search_eight gradcheck'.split():
 pending[z/(key+'.csv')]=(tb23/(key+'.csv')).read_text()
pending[z/'README.md']='''# SIR-D6-23　同一组观测的读出和更新

[数学推导和实现](../../../atg_e10_mixed/sir_d6_23.md) · [实验身份](catalog.csv) · [固定参数](cards.csv) · [前一轮](../sir_d6_22/README.md)

## 冻结后四点与原生验证

- [窗口](panel.csv) · [实际计费与重建](ctc.csv) · [单点](raw_rate.csv) · [逐片](bd.csv) · [汇总](bd_summary.csv) · [单 QP 替换](qp.csv) · [单 QP 汇总](qp_summary.csv) · [删片敏感性](stability.csv)。无补点。负 BD-rate 表示节码。单点替换不相加。
- [逐帧一致性指纹](checks.csv) · [写出器与回读器](packets.csv) · [错标输入](negative.csv)。总共 616 点，其中新增 176 点，原解码验证与本轮新增分开标记。Split21 和 Fuse22 共用同一码流，使用 Fuse22 做同批对照计时。
- [CPU 时间](time_summary.csv) · [六点分解](time_points.csv) · [336 次轮换](times.csv) · [逐轮剔除](drop.csv) · [相对 567 的单位收益](unit.csv) · [资源](memory.csv) · [代码与只读段](binaries.csv)。计时第 0 轮预热，其余 7 轮使用相同设备及配对输入。
- [码量分段](frame_summary.csv) · [逐点分段](frame_points.csv)。相对 Split21 正值表示新增节省，分母为 Current 计费比特。另列 total 相对 Current 的总节省。未经视频重编码。

## 独立 BVI 证据与公式

- [预检](pre.csv) · [历史复核](bvi_summary.csv) · [逐流](bvi_points.csv)。真实文件节省按片源等权。未作 BVI BD-rate 推断。
- [机制消融](effects.csv) · [基础表和末级交叉](cross_summary.csv) · [交叉逐流](cross_points.csv)。正值表示比 Split21 多省的百分点。基础表编号 0、10、18 对应 325、266、168 张多条件表。结构标签首段为候选号，r 是发布间隔，m 是编号均值开关，p 是 12 位地址开关。same 为在相同规模基础表上对旧末级的差额。obj 是含验证包装的测试对象大小。
- [快慢选择](axes_variable.csv) · [八位置](axes_eight.csv) · [主版初始化](search_variable.csv) · [轻量初始化](search_eight.csv)。原子编号除以 32 的商为速度，余数为坐标，任务映射见 [界限](bounds.csv)。初值评分只用于研究教师轨迹的条件近似。
- [独立标量核对](scalar.csv) · [状态汇总](state.csv) · [算例](example.csv) · [数值梯度](gradcheck.csv)。动态字节数区分逻辑长期向量和带对齐及常量的运行对象。稳定界只对报告所述的平滑近似成立。

未使用 CTC 拟合或筛选。没有正式全帧、服务器任务、原生重新编码或硬件综合。'''
assert not any(f.exists()for f in pending)
insert(docs/'README.md','(atg_e10_mixed/sir_d6_22.md)','- 2026-12-30 · [SIR-D6-23　共享读写向量和稀疏反馈记忆](atg_e10_mixed/sir_d6_23.md) · [四版对照](results/atg_e10_mixed/sir_d6_23/README.md)')
insert(target/'README.md','(sir_d6_22.md)','2026-12-30 · [SIR-D6-23　同一观测用于概率读出及误差写入](sir_d6_23.md) · [结果及公式核验](../results/atg_e10_mixed/sir_d6_23/README.md)')
insert(docs/'results/README.md','(atg_e10_mixed/sir_d6_22/README.md)','- 2026-12-30 · [SIR-D6-23　四个冻结版本、解码时间与按任务状态](atg_e10_mixed/sir_d6_23/README.md)')
insert(directory/'README.md','(sir_d6_22/README.md)','2026-12-30 · [SIR-D6-23　Pulse23、Trim23、Small23 与 Mini23](sir_d6_23/README.md)')
insert(docs/'TS_Predictor_Experiment_Log.md','## 2026-12-30 · SIR-D6-22','''## 2026-12-30 · SIR-D6-23 共享读写与状态分配

[算法和推导](atg_e10_mixed/sir_d6_23.md) · [冻结结果和独立核对](results/atg_e10_mixed/sir_d6_23/README.md)。把增益平方根分配给读和写，固定项映射到状态原点，每任务联合选择位置和速度。Pulse23 末级长期向量由 6,016 B 降至 1,504 B。实际编码收益相对 Split21 略退，平均解码比同批 Fuse22 快约 0.63%。单位额外时间和固定存储收益仍低于 567。没有把状态缩减解释为硬件吞吐率提升。''')
def entry(n,s):
 r,=[v for v in tab23('bd_summary')if (v['label'],v['ref'],v['scope'])==(n,'Current',s)]
 return ' / '.join(f"{float(r['bd_'+c+'_pct']):.5f}"for c in ('y','u','v','611')).replace('-','−')
insert(docs/'TS_Predictor_Results_Ledger.md','## 2026-12-30 · SIR-D6-22','''## 2026-12-30 · SIR-D6-23 冻结短窗

重训练 Current 参考，固定决策整数重放和原生解码，QP 22、27、32、37。复用 440 个参考点，新四版 176 个点、5,696 帧。无补点。单位为 %，按 Y / U / V / 6∶1∶1 排列。

|候选|LB_HIGH 七片 32 帧|RA_HIGH 四片 C 33 帧|
|---|---|---|
'''+''.join('|'+k+'|'+entry(k,'LB7')+'|'+entry(k,'RAC')+'|\n'for k in ('Pulse23','Trim23','Small23','Mini23'))+'''
[版本](results/atg_e10_mixed/sir_d6_23/catalog.csv) · [逐 QP 码率和分量](results/atg_e10_mixed/sir_d6_23/ctc.csv) · [逐片](results/atg_e10_mixed/sir_d6_23/bd.csv) · [单点替换](results/atg_e10_mixed/sir_d6_23/qp.csv) · [六点时间](results/atg_e10_mixed/sir_d6_23/time_summary.csv)。未测 BVI 独立 BD-rate、编码器重编码时间或正式全帧。''')
for f,v in pending.items():
 if f==name or f.parent==z:assert not re.search(r'(/home/|/mnt/|/tmp/|password|api[_-]?key|secret)',v,re.I),f
 for url in re.findall(r'\]\(([^)]+)\)',v):
  if url.startswith('https://'):continue
  if f==name or f.parent==z or 'sir_d6_23'in url:assert (f.parent/url).resolve().is_file()or (f.parent/url).resolve() in pending,url
for f,v in pending.items():f.parent.mkdir(exist_ok=True,parents=True);put(f,v)
put(work23/'allow',''.join(v+'\n'for v in sorted(str(f.relative_to(m))for f in pending)))
print('documents',len(pending))
