import csv,json,os,sys,statistics
from pathlib import Path as P
from hashlib import sha256
D=P('../../docs/experiments')
V=P('verify')
T=D/'results/atg_e10_light_20261219'
dest=D/'atg_e10/07_light.md'
T.mkdir(parents=True,exist_ok=True)
def sha(f):return sha256(P(f).read_bytes()).hexdigest()
def read(f):return list(csv.DictReader(P(f).open()))
def export(f,data):
 with P(f).open('w',newline='')as file:
  w=csv.DictWriter(file,fieldnames=list(data[0]),lineterminator='\n')
  w.writeheader();w.writerows(data)
def once(p,t):
 if p.exists() and p.read_text()==t:return
 p.write_text(t)
def tab(header,rows):
 return '\n| '+' | '.join(header)+' |\n|'+''.join('---|' for a in header)+'\n'+''.join('| '+' | '.join(str(x)for x in row)+' |\n' for row in rows)+'\n'
s=P('report-start.md').read_text().strip()+'\n\n'+P('report-scope.md').read_text().strip()+'\n'
labels=dict(cur='Current',old1='旧组 1',old2='旧组 2',old3='旧组 3',g0='宏 0',g1='VRM-L',g2='W1',g3='U3p deep')
idx='atg_e10_light_20261219'
raw=read(V/'means.csv')
def pc(x):return f'{float(x):+.5f}%'.replace('-','−')
means={(r['reference'],r['method'],r['category']):r for r in raw}
def result(ref,m,j='CE'):
 return means[ref,m,j]['bd_611_pct']
def mt(ref,m):
 u=means[ref,m,'CE']
 return [labels[m],labels[ref],*[pc(result(ref,m,k)) for k in ['C','E']],*[pc(u['bd_'+k+'_pct']) for k in ['y','u','v','611']],str(u['wins'])+'/7']
head=['候选','参考','C 加权','E 加权','七片 Y','七片 U','七片 V','七片加权','获益片数']
main=tab(head,[mt('cur',m)for m in ('old1','g1','old2','g2','old3','g3')])
direct=tab(head,[mt('old1','g1'),mt('old2','g2'),mt('old3','g3'),mt('g2','g3')])
s+="""
## 5　LB_HIGH 七片四点对照

各自相对原始重训练 Current。百分数为 BD-rate。旧组使用上一版 LB 保留的原 A0 模型。
"""+main+"""
直接以各参考四点重算。正值代表相同质量下码率增加。
"""+direct+"""
组 1 的主要取舍是显著压缩模型和减少判据，保留旧组 1 平均节省幅度的约 93.47%。组 2 采用 W1，组 3 采用 U3p deep。三组作为三个工程方案独立比较。若要公平消融输入来源，仍保留原 A0 包做同架构对照。特别是组 3 相对组 2 的 −0.97184% 是两个可运行方案之间的直接对照，不能全部归为纯时域贡献。
"""
seq=read(V/'curves.csv')
s+=tab(['片名','起点','VRM-L / Current','W1 / Current','U3p / Current','U3p / W1'],[
 [name,next(v['start']for v in seq if v['title']==name)]+[pc(next(v['bd_611_pct']for v in seq if v['reference']==ref and v['method']==m and v['title']==name))for ref,m in [('cur','g1'),('cur','g2'),('cur','g3'),('g2','g3')]]
 for name in ['BasketballDrill','BQMall','PartyScene','RaceHorsesC','FourPeople','Johnny','KristenAndSara']])
basefiles={'detail':'逐片逐 QP 与参考点','curves':'四点分量和加权值','means':'分类和七片等权汇总','qp':'单 QP 替换诊断','ce_g1_g2_g3':'84 条完整码流的原生核验','ra':'RA 原生与重建指纹','lb':'LB Class B 原生与重建指纹','probe':'原生对重放逐字节比对','group1_activity':'时域模型各语法族访问统计'}
for f in basefiles:
 x=read(V/(f+'.csv'));export(T/(f+'.csv'),x)
print('prepared',len(read(T/'detail.csv')),len(read(T/'curves.csv')),len(read(T/'qp.csv')))
if 'draft' in sys.argv:
 P('draft.md').write_text(s)
 sys.exit()
clocks=read(V/'clock.csv')
modes=['cur','g1','g2','g3']
pressure=read(V/'time.csv')
t={(q['group'],q['method']):q for q in pressure}
keyed={(a['case'],a['method'],int(a['round'])):a for a in clocks}
assert len(keyed)==len(clocks)==240
base={a['case']:a for a in read(V/'points.csv')if a['name']=='cur'}
bitstreams={(a['case'],a['name']):a['sha256'] for a in read(V/'points.csv')}
assert len(base)==28
# Check hashes, timing workload and reverse counterbalancing before publishing.
for a in clocks:
 k=a['case'];m=a['method']
 assert int(a['core'])==4 and a['frames']==a['md5']=='32'
 assert a['stream']==bitstreams[k,'cur' if m=='g0'else m]
 assert float(a['cpu'])>0
for k in base:
 rows=[i for i in clocks if i['case']==k]
 for cycle in [0,1]:
  sub=sorted([r for r in rows if int(r['round'])==cycle],key=lambda r:int(r['slot']))
  q=[r['method'] for r in sub]
  if not cycle:order=q
  else:assert order==q[::-1]
for g,name in t:
 q=t[g,name]
 ks=[a['case']for a in read(V/'perpoint.csv') if a['method']==name and a['group']==g]
 assert len(set(ks))==len(ks)==int(q['points'])==(28 if g=='all' else 4)
 sec=lambda n:sum(float(keyed[k,n,i]['cpu'])for k in ks for i in (0,1))
 assert abs(float(q['percent'])-100*sec(name)/sec('cur'))<1e-7
for f,nm in [('clock','计时原始记录'),('perpoint','逐点正反两轮时间'),('time','计时汇总')]:
 basefiles[f]=nm;export(T/(f+'.csv'),read(V/(f+'.csv')))
def fmt(a,n=2):return f'{float(a):.{n}f}%'
def timing_row(panel,m):
 a=t[panel,m]
 return [labels[m],f"{float(a['seconds']):.3f}",*[fmt(a[prop]) for prop in ['percent','round0','round1','worst']]]
def pct(panel,m):return float(t[panel,m]['percent'])
def cpu(panel,m):return float(t[panel,m]['seconds'])
time_head=['方法','CPU 合计秒','对 Current','正序','反序','单点最大']
time_main=tab(time_head,[timing_row('all',m)for m in modes])
time_stress=tab(time_head,[timing_row('pressure',m)for m in ['cur','g0','old1','g1','g2','g3']])
def ratio(ms,ks):
 return fmt(100*sum(float(keyed[k,ms,i]['cpu'])for k in ks for i in [0,1])/sum(float(keyed[k,'cur',i]['cpu'])for k in ks for i in [0,1]))
seqrows=[]
for tag in ['C','E','22','27','32','37',*list(dict.fromkeys(r['title'] for r in base.values()))]:
 ks=[k for k,vv in base.items()if tag in (vv['category'],vv['title'],vv['qp'])]
 seqrows.append([tag,len(ks),*[ratio(m,ks)for m in modes[1:]]])
incremental=100*(cpu('all','g3')/cpu('all','g2')-1)
unit=incremental/abs(float(result('g2','g3')))
speed=100*(1-cpu('pressure','g1')/cpu('pressure','old1'))
compress=[(labels[m],fmt(pct('all',m)),pc(result('cur',m)),f"{(pct('all',m)-100)/abs(float(result('cur',m))):.2f}")for m in modes[1:]]
s+="""
## 6　解码时间

同一台 i7-12700KF 的 WSL2，逻辑核 4。GCC 11.4 Release，O3，关闭 LTO 与无关公共优化。编译、原生编码和额外核验结束后单进程顺序测试，使用各方法对应的短码流。开启 MD5 校验，不写 YUV。每点两轮，轮换方法次序，第二轮反转顺序。每个子进程取用户和系统 CPU 秒之和。以合计秒数的比值为主，逐点最大值按该点两轮合计计算。

### 七片 28 点

"""+time_main+tab(['范围','点数','VRM-L','W1','U3p deep'],seqrows)+"""
### 与原组 1 对齐的四点

RaceHorsesC 起点 32、FourPeople 起点 96，各 QP22、37，32 帧。在这四点加入旧组 1 和宏 0。七片汇总直接复用本轮这四点的测量。主程序比较均以原始重训练 Current 为分母。
"""+time_stress+f"""
组 1 在上述相同四点上比旧组 1 少用 {speed:.2f}% CPU。该值没有将不同批次的旧计时作为本轮分母。旧组 1 和宏 0 未补跑其余 24 点。本轮观察到的窗口最大值不能当作所有内容的最坏情况上限。

### 每节省 1% 码率对应的解码时间增量

按同一主组，计算相对 Current 的新增 CPU 百分比除以相对 Current 的加权 BD-rate 绝对值。该指标只用于当前短窗的取舍。
"""+tab(['候选','解码时间','加权 BD-rate','CPU 增幅 / 节码幅度'],compress)+f"""
以 W1 为直接参考，U3p deep 的增量 BD-rate 为 {pc(result('g2','g3'))}，相对解码时间增幅为 {incremental:+.2f}%，对应 {unit:.2f}。该比较定位联合版相对可部署非时域版的代价，不能用整个联合收益给新增计算记账。高码率工作点需单看明细。原生编码在并发环境下进行，未将其耗时作为受控速度对比。

## 7　交付与后续

推荐首先从组 1 和组 2 观察独立取舍，组 3 作为多源联合性能参照。RA_HIGH 的正式收益和跨分辨率稳定性仍待单独验证。若下一轮继续降低成本，优先检查高密度系数和参考纹理采样的访问预算。原 A0、RA1 继续保留。

[数据、指纹与复核项](../results/{idx}/README.md)

## 8　脚本需求交接单

1. 轮次与源码　E10_Light，独立分支 codex/atg-e10-light 的本报告。软件交付使用本轮 source.zip，指纹见数据页。
2. 方法与顺序　同一 TypeDef.h，唯一宏 JVET_BJUT_ATG_E10 取 0、1、2、3，按第 1 节核对模型和 SPS。
3. 对照与通道　原始重训练 Current，旧组 1 另作同点开销对照。本轮为本地验证，未安排服务器通道。
4. 测试矩阵　见第 4 节，LB_HIGH 32 帧 C/E 四点、RA_HIGH 裁剪 41 帧、LB_HIGH Class B 两帧及 C 类三帧原生点。正式测试未授权。
5. 程序和产物　EncoderApp、DecoderApp、DecoderAnalyserApp，独立构建，保留输入身份、宏、程序哈希、重建、码率与计时。
6. 写表与回传　按分量和 6∶1∶1，直接比较；固定路径、原生及不同窗口分表。小规模结果已随文档归档。
7. 本轮验收　交付可构建源码。无需另行提交队列，后续正式测试由用户决定。
""".replace('直接比较；固定路径','直接比较。固定路径')
once(dest,s)
package=P('../../../source.zip')
assert sha(package)=='04d90d39b5d6b6775bc0309fc4753a6e0148f0cbf8d38a47f90e96cbd93cd7eb'
binaries={}
for prog in ['cur','old1','g0','g1','g2','g3','release']:
 folder=P('/home/zhy/HHI/HHI_TS_pred/build/retrained-cabac-20261211-verified/reference-bin') if prog=='cur' else P(prog,'bin/release')
 binaries[prog]={app:sha(folder/app)for app in ('EncoderApp','DecoderApp','DecoderAnalyserApp')if (folder/app).is_file()}
for z in clocks:assert z['decoder']==binaries[z['method']]['DecoderApp']
for key in ('g0','g1','g2','release'):
 assert set(binaries[key])=={'DecoderApp','EncoderApp','DecoderAnalyserApp'}
manifest=dict(revision='E10-Light',source_sha256=sha(package),archive_bytes=package.stat().st_size,file_count=323,
 source_origin='A0-RA1',original_sha256='4bf12da8e5cafaee89ab4bef9a550122d558ecdc3fb4a09ac81c2dcfc7c2b787',
 group1_frozen_members_sha256=sha('frozen.txt'),host=dict(CC='GCC 11.4',cmake='3.22.1',config='Release -O3, LTO OFF',cpu=4),
 common={f:sha(P('release',f))for f in ['cfg/encoder_randomaccess_nx2High.cfg','cfg/encoder_lowdelay_nx2High.cfg','cfg/per-sequence/BasketballDrive.cfg','cfg/per-sequence/RaceHorsesC.cfg','source/Lib/CommonLib/Contexts.cpp','source/Lib/CommonLib/TypeDef.h','CMakeLists.txt','Makefile']},
 binaries=binaries,tables={f.name:dict(rows=len(read(f)),sha256=sha(f))for f in sorted(T.glob('*.csv'))})
once(T/'catalog.json',json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
ds="""# E10 Light · 逐点数据与程序指纹

[返回三组实验说明](../../atg_e10/07_light.md)

本页记录本地短窗。完整测量条件、模型、输入用途和限制见实验说明。归档标签 cur 是原始重训练 Current，old1、old2、old3 是 A0 的 VRM、PHSFAK、PHSFAKVRM。g0 为本包关闭版，g1、g2、g3 为 VRM-L、W1、U3p deep。交付版 source.zip 的 SHA-256 为 """+chr(96)+sha(package)+chr(96)+'。'
ds+="""

编码效率取 LB_HIGH 的 C/E 七片 32 帧固定决策、四 QP 点，计费位含 SPS 扩展以及实际封装差，不计 MD5 SEI。file_bits 保留完整文件长度。Current 为历史原生参考。三组交付程序均已逐帧核验。A0 对照的 LB 曲线见[原始数据](../atg_e10_20261217/A0/README.md)。没有补点。单 QP 替换为曲线诊断，不代表该 QP 的独立 BD-rate。原生 41 帧、2 帧、3 帧表是单点一致性资料，不混入 32 帧主组。

计时表 all 包含 28 点的两轮结果。pressure 为其中四点，另在该四点同时测量 old1、g0。不要重复计算子集。CPU 时间单位为秒。group1_activity 中的 price_saving 是按实际区间变化计算的价格收益，不能当作整个文件的实测位差。只按活动频率作解释。

"""
ds+=tab(['查询文件','内容','行数'],[(f'[{nm}.csv]({nm}.csv)',title,manifest['tables'][nm+'.csv']['rows']) for nm,title in basefiles.items()])
ds+='[输入、可执行文件与逐表 SHA-256](catalog.json)\n'
once(T/'README.md',ds)
def link(fn,needle,val):
 path=D/fn;src=path.read_text()
 if 'atg_e10_light_20261219' in src or '07_light.md' in src: return
 assert needle in src,fn
 once(path,src.replace(needle,val+'\n\n'+needle,1))
item='[E10 Light 三组源码与原生复核](atg_e10/07_light.md) · [逐点与计时](results/'+idx+'/README.md)'
link('README.md','- [E10 A0 / RA1','- 2026-12-19 · '+item)
link('atg_e10/README.md','## 约定','- [E10 Light　三组轻量化和 RA 适配](07_light.md) · [数据](../results/'+idx+'/README.md)')
link('results/README.md','[返回总结果台账]','- [E10 Light　32 帧 LB 曲线、原生短码流和计时复核]('+idx+'/README.md)')
title='## 2026-12-19 · E10 Light 三组交付'
link('TS_Predictor_Experiment_Log.md','## 2026-12-19 · E10 A0 / RA1',title+'\n\n'+item+'。组 1 独立拟合时域六比较表，组 2 沿用 W1，组 3 固定 U3p deep。保留原有重训练基准和 A0 三组。宏 0 恢复、SPS 错配、CRA 起解与重建检查完成。全帧和服务器作业未启动。')
link('TS_Predictor_Results_Ledger.md','## 2026-12-19 · E10 A0 / RA1',title+'\n\n原始重训练 Current。LB_HIGH，NumSignPred 4，步长 1，C/E 七片，32 帧，QP 22、27、32、37。七片等权，固定决策整数重放加原生解码，三组各 28 点，未补点。RA_HIGH 裁剪 41 帧和 LB 两个原生短窗只作一致性核验。无全帧数据。\n'+tab(head,[mt("cur",m) for m in modes[1:]])+'[来源、各分量与各 QP](results/'+idx+'/README.md)')
print(time_main,time_stress,'vrm CPU speed',speed,'incremental',incremental,unit)
