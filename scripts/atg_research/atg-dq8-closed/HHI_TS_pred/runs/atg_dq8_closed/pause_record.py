from jobs import *
from pathlib import Path
from shutil import copyfile
sys.path.insert(0,str(W/'scripts'))
import ts_results_ledger as ledger
pause=jsonfile(R/'PAUSED.json')
dc=W/'docs/experiments/atg_dq8_closed'
res=W/'docs/experiments/results/atg_dq8_closed'
assert pause['verified']==8 and len(pause['suspended'])==6 and len(pause['queued'])==18
def put(path,txt):
    with path.open('w')as f:
        f.write(txt.rstrip()+'\n')
        f.flush();os.fsync(f.fileno())
def table(a,b):return '\n'.join(ledger.markdown_table(a,b)).strip()
def md(path,pattern,txt):
    x=path.read_text();assert x.count(pattern)==1
    if 'atg_dq8_closed/' not in x:put(path,x.replace(pattern,txt.rstrip()+'\n\n'+pattern,1))
def out(k,z):put(res/(k+'.csv'),ledger.csv_text(z))
points=read(R/'tables/points.csv');assert len(points)==2
rows=[];g=[];ff=[];ct=[]
for job in jobs:
    k=key(job)
    for s in ('Current','DQ8'):
        p=work/s/k
        status='verified' if (p/'verify.json').exists() else ('paused'if (p/'run.json').exists()else'not_started')
        ct.append(dict(experiment='DQ8-R1',case=k,config=job[0]+'_HIGH',sequence=job[1],qp=job[2],version=s,status=status))
        if status!='verified':continue
        rr=jsonfile(p/'verify.json'); rows.append(rr)
        assert rr['md5ok']==rr['frames']
        ff.extend([dict(case=k,version=s,**x)for x in read(p/'frames.csv')])
        g.append([job[0],job[1],job[2],s,rr['frames']]+[f"{rr[t]:.5f}"for t in ('kbps','y','u','v')]+[f"{rr['cpu']:.2f}"])
assert len(ff)==258 and len(rows)==8
out('catalog',ct);out('inputs',rows);out('points',points);out('frames',ff)
out('activity',read(R/'tables/activity.csv'));out('changes',read(R/'DQ8-R1-changes.csv'))
put(res/'README.md',f"""# DQ8-R1 短窗数据　暂停快照

2026-12-20。重训练 Current 与 DQ8-R1。BasketballDrill、Johnny，起点 64，连续采样，LB_HIGH 32 帧，RA_HIGH 33 帧。计划 QP22、27、32、37。已核验 8 项、258 帧。6 项暂停、18 项未开始。不补点。Y、U、V 和 6:1:1 BD-rate 均无完整曲线。

{table(['配置','片名','QP','程序','帧数','总码率 kbps','Y dB','U dB','V dB','编码 CPU 秒'],g)}

[任务目录](catalog.csv) · [全部完整点及指纹](inputs.csv) · [已配对的两个点](points.csv) · [逐帧数据](frames.csv) · [两点搜索访问计数](activity.csv) · [源码差异指纹](changes.csv)

数据来自本轮各独立输出目录的编码日志、码流及重建比对。逐帧 reported_ET 为原日志字段，遇重启可能为负，不用于 CPU 汇总。inputs 中 cpu 为各有效进程段 CPU 时间之和扣去可计量的检查点写入时间，process 为未扣除值。七项单侧或配对点以外不作推断。""".replace('七项单侧或配对点以外不作推断。',''))
put(dc/'README.md',"""# DQ8-R1　编码端量化路径复查

2026-12-20，按用户指示暂停。已验证 8/32 个编码任务，其中两个完整配对均为 LB_HIGH，QP27，32 帧。独立 Current 解码器逐帧 MD5 及整段重建均通过。没有四点曲线，不能报告 BD-rate，也不能由 LB 单点推断 RA 的收益。

| 片名 | 码率变化 | ΔY / ΔU / ΔV，dB | Current → DQ8，CPU 秒 | 编码时间增量 |
|---|---:|---|---:|---:|
| BasketballDrill | −0.1578% | +0.0119 / +0.0749 / +0.0620 | 1752.73 → 2983.69 | +70.23% |
| Johnny | −0.4383% | +0.0042 / +0.0158 / +0.0253 | 1416.65 → 1890.61 | +33.46% |

[实现与复现](implementation.md) · [数据及未测项](../results/atg_dq8_closed/README.md)

两个点都节码且三个分量的 PSNR 均提高。每个满足条件的亮度变换搜索都可能追加最多 11 条路径复核，未成为最终编码模式的候选也付出代价。计数覆盖这些试算，尚无分模块时间消融。数据不支持把当前计算代价视为该类算法的必要下限。

**计时边界**　同机同构建条件，单进程固定逻辑核，两个配对各在同一物理核的相邻逻辑核上运行。环境多次重启，任务由 12 路降到 6 路，采用 DMTCP 恢复。只累计保留下来的进程段用户态和系统态 CPU 时间，扣除检查点写入时观测到的 CPU 增量。恢复和机器负载的影响仍会保留。包含检查点写入的增量为 +70.16% 和 +33.49%。两项均为一次短窗观察。BasketballDrill 候选 LB QP22 恢复后有过一次异常退出，原因未定位。该次及调试数据排除，原版候选从头重跑后 32 帧通过原版解码。

## 给脚本窗口的实验需求

1. 轮次与源码　DQ8-R1，文档分支 codex/atg-dq8-closed，独立交付 DQ8-R1-HHI.zip。
2. 方法与顺序　Current 与 DQ8-R1，JVET_BJUT_DQ8 分别为 0 和 1，启动标识详见实现说明。
3. 对照与通道　独立重训练 Current 本轮实测，LB_HIGH 和 RA_HIGH，NumSignPred 4，步长 1。
4. 测试矩阵　两片从 64 开始，LB32、RA33，各 QP22、27、32、37。按任务目录保存暂停状态。
5. 程序与产物　编码器、原版解码器、码流、10 位重建、帧哈希、分量 PSNR、CPU 时间。
6. 写表与回传　仅使用已核验点，未形成四点曲线，不补点。
7. 本轮验收　用户已暂停，不新增、不续跑，不提交服务器或正式全帧测试。
""")
md(dc.parent/'README.md','- 2026-12-20 · [DQ 路径保留与实际失真诊断]', '- 2026-12-20 · [DQ8-R1 编码端闭环短测，已暂停](atg_dq8_closed/README.md) · [核验结果](results/atg_dq8_closed/README.md)')
md(res.parent/'README.md','- [DQ 路径保留诊断，六段影子复核]', '- [DQ8-R1，已核验 8 项，暂停](atg_dq8_closed/README.md)')
md(dc.parent/'TS_Predictor_Results_Ledger.md','## 2026-12-20 · DQ 路径保留诊断','''## 2026-12-20 · DQ8-R1 原生短窗，已暂停

[任务目录与实测点](results/atg_dq8_closed/README.md)。BasketballDrill、Johnny，各从 64 开始，LB_HIGH 32 帧、RA_HIGH 33 帧，计划 QP22、27、32、37。已核验 8/32 项共 258 帧，6 项暂停、18 项未启动。已配对 LB QP27 码率变化依次 −0.1578%、−0.4383%。未补点，Y/U/V 和 6:1:1 BD-rate 均未测。''')
md(dc.parent/'TS_Predictor_Experiment_Log.md','## 2026-12-20 · DQ 原始合并损失与有限保留','''## 2026-12-20 · DQ8-R1 编码端复查

[实现与结果](atg_dq8_closed/README.md) · [已核验数据](results/atg_dq8_closed/README.md)。终态复查加至多八条同状态替换。LB QP27 两片均节码并提升三个分量的 PSNR，编码 CPU 时间分别增加 70.23% 和 33.46%。因编码复杂度偏高，按用户指令暂停。未形成四点曲线。''')
print(len(ct),len(rows),len(ff))
