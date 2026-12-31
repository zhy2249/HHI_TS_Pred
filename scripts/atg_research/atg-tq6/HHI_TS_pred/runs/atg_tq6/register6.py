from base6 import *
import shutil
p=W6/'docs/experiments';r=p/'results/atg_tq6';r.mkdir(exist_ok=True)
tables='''changes check_all choice clique cross_parts duplicate exhaust frames frames6 freq_summary inputs joint native paired_conditional paired_frames paired_points pre programs qp_means shadow shadow_summary signals times times_summary tq6_curves tq6_points tq6_qps tq6_results transfer transfer_compare transfer_frames workload'''.split()
for x in tables:shutil.copy(F/(x+'.csv'),r)
for name in ('version.json','freeze.md'):shutil.copy(F/name,r)
for f,name in [(F/'joint_native'/dev[1]/'ok.json','joint_repeat'),(F/'repeat'/dev[1]/'ok.json','published_repeat'),(F/'fallback/receipt.json','fallback')]:shutil.copy(f,r/f'{name}.json')
cat=csvread('catalog.csv')
cat+=[dict(channel='LB_HIGH',start='137 / 333',frames='3',titles='BQMall / Johnny',qp='32',ref='Current',model=arm,n='2',source='transfer.csv',points='transfer.csv',status='single QP only')for arm in ['S1','S2']]
cat+=[dict(channel='LB_HIGH',start='160 / 448',frames='3',titles='RaceHorsesC / FourPeople',qp='22 27 32 37',ref='guide 2',model='guide 1 on '+arm,n='8',source='paired_points.csv',points='paired_conditional.csv',status='fixed path output diagnostic')for arm in ['S1','S2']]
write(r/'catalog.csv',cat)
tq=csvread('tq6_results.csv');cv=csvread('tq6_curves.csv')
summary=['| 方案 | 对照 | RaceHorsesC | FourPeople | Y | U | V | 6:1:1 |','|---|---|---:|---:|---:|---:|---:|---:|']
for v in tq:
 x=[next(t['bd_611_pct']for t in cv if t['sequence']==name and t['model']==v['model']and t['ref']==v['ref'])for name in ['RaceHorsesC','FourPeople']]+[v['bd_'+c+'_pct']for c in ['y','u','v','611']]
 summary.append('| '+' | '.join([v['model'],v['ref']]+['%+.5f%%'%float(z)for z in x])+' |')
tbl='\n'.join(summary)
synced(r/'README.md','''# TQ6　短窗四点与条件读出结果

[研究说明](../../atg_tq6/README.md) · [实验清单](catalog.csv) · [开发冻结记录](freeze.md) · [输入与配置指纹](inputs.csv)

LB_HIGH，NumSignPred 4，重训练 Current，输入 8 位、内部及输出 10 位，时间步长 1。主表为 RaceHorsesC 从 160、FourPeople 从 448 分别取 3 帧，QP22、27、32、37。按序列、分量先在共同质量范围内积分对数码率，再作 (6Y+U+V)/8，最后两片等权。无缺失和补点。计费包含参数集和起始码，排除前后缀 SEI。

'''+tbl+'''

## 数据来源

- [56 项信号](signals.csv) · [逐帧质量与 VCL](frames.csv) · [逐序列逐 QP](tq6_points.csv) · [曲线和积分区间](tq6_curves.csv) · [两片汇总](tq6_results.csv)。复用项目 ts_results_ledger 的自检、sequence_result 和 qp_result。
- [单 QP 替换](tq6_qps.csv) · [替换均值](qp_means.csv)。只将目标点换成试验值，保留参考的另外三点。不可直接相加。
- [主原生记录](native.csv) · [逐帧变化](frames6.csv)。S1、S2 各八点，编码器重建与独立解码逐样本比对。复用并回读前轮 Current、F3、F5 及 J3-Add，参见 [TQ5 独立版](../atg_tq5_solo/README.md) 和 [TQ5](../atg_tq5/README.md)。
- [J3 加 S1](joint.csv) 复用 S1 闭环决策，八点整数重写及解码。[组合复编](joint_repeat.json) 和[压紧版复编](published_repeat.json) 各复核 RaceHorsesC QP37。S3 用 S1 同路径，见[解码、身份和分析器核验](duplicate.csv)。
- [迁移单点](transfer.csv) · [两种方向差异](transfer_compare.csv) · [逐帧](transfer_frames.csv)。BQMall 137 和 Johnny 333，各 3 帧 QP32，S1、S2 实编，Current 复用。未测其他 QP，未计算 BD-rate。
- [交叉读出](paired_points.csv) · [历史与读出拆分](cross_parts.csv) · [逐帧路径](paired_frames.csv) · [固定路径条件曲线](paired_conditional.csv)。只改当帧的输出，不用替代输出更新参考。与主表隔离。
- [频域代理](freq_summary.csv) · [分支成本和阈值](choice.csv) · [方向筛选](pre.csv) · [固定路径局部量](shadow.csv) · [等效统计](shadow_summary.csv) · [样本核验](check_all.csv)。局部等效变化以正值表示节省，不是闭环 BD-rate。
- [合法查询穷举](exhaust.csv) · [最小性见证](clique.csv) · [TU 计数](workload.csv) · [逐点 CPU](times.csv) · [汇总 CPU](times_summary.csv)。每点一次预热、五轮交替同核，报告 CPU 时间中位数和上下限。
- [工程版本](version.json) · [改动清单](changes.csv) · [编译身份](programs.csv) · [宏零回退](fallback.json)。未运行大规模、全帧和服务器测试。
''')
def before(filename,anchor,section):
 file=p/filename
 t=file.read_text()
 if section in t:return
 assert t.count(anchor)==1
 synced(file,t.replace(anchor,section+'\n\n'+anchor))
before('README.md','- 2026-12-20 · [TQ5 仅用 Current','- 2026-12-20 · [TQ6 共享信息表示与跨模块重建](atg_tq6/README.md) · [短窗结果及双路径交叉核验](results/atg_tq6/README.md)')
before('results/README.md','- [TQ5 独立 F3 和 F5]','- [TQ6 共享表示、原生短窗与条件曲线](atg_tq6/README.md)')
a='## 2026-12-20 · TQ5 独立 F3 和 F5'
before('TS_Predictor_Results_Ledger.md',a,'''## 2026-12-20 · TQ6 共享信息表示与跨模块重建

[结果来源](results/atg_tq6/README.md) · [逐点](results/atg_tq6/tq6_points.csv) · [逐 QP 替换](results/atg_tq6/tq6_qps.csv)。LB_HIGH，重训练 Current，RaceHorsesC 160 和 FourPeople 448 各 3 帧，QP22、27、32、37，11 对直接比较。S1、S2 原生，F3、F5、J3、J3-S1 为固定对应决策的整数重写和原生解码，部分点另有原生复编。均无补点。BQMall 137、Johnny 333 仅 [QP32 三帧](results/atg_tq6/transfer.csv)。[交叉读出](results/atg_tq6/paired_conditional.csv) 单列。未作正式全帧。

'''+tbl)
before('TS_Predictor_Experiment_Log.md',a,'''## 2026-12-20 · TQ6 共享信息表示与跨模块重建

[报告及方案交接](atg_tq6/README.md) · [结果与来源](results/atg_tq6/README.md)。以已解码末位和量化支撑构造六类动作，对低秩分支复用增强 ALF 残差。先冻结 S1、S2、S3，再做局部、原生及相同输入交叉读出核验。两片三帧四点 S1 对重训练 Current、S2、旧 F5 分别为 −0.27542%、−0.02363%、−0.00306%。两种真实历史下仅换当帧引导的条件曲线平均 −0.00399%。迁移点 Johnny 末帧出现反转。保留 S1 为原型，不据此替换 F5。八点免去 S3 的 12,971 次重复反量化和逆变换，S1 解码 CPU 为 Current 的 103.50%，未确认相对 S3 提速。未开展正式测试。''')
print(len(list(r.iterdir())),sum(u.stat().st_size for u in r.iterdir()))
