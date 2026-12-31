from results import *
data=d/'results/atg_e10_mixed/nx'
docs=d/'atg_e10_mixed'
keys='overview models catalog_models training bvi_sources fit_count audit trace programs sources points curves summary qp qp_mean effects direct direct_curves pairs symbols resources banks clock_summary clock_points clock_rounds clock_jitter single_check single_times recon native reject'.split()
def links(items):
 return ' · '.join('['+n+']('+n+'.csv)'for n in items.split())
def add(dest,at,obj):
 f=d/dest;src=f.read_text()
 if obj in src:return
 i=src.index(at);put(f,src[:i]+obj+'\n\n'+src[i:])
def storefile(f,buf):
 if f.exists():assert f.read_text()==buf,f
 else:put(f,buf)
def publish():
 assert stage==pub
 data.mkdir(exist_ok=True,parents=True)
 storefile(docs/'nx_method.md',(report/'method.md').read_text())
 storefile(docs/'nx_results.md',(report/'results.md').read_text())
 storefile(data/'catalog.csv',(meta/'catalog.csv').read_text())
 for key in keys:storefile(data/(key+'.csv'),(tables/(key+'.csv')).read_text())
 all0=[]
 for g in order:
  for c in cfs:
   m=mx(g)
   all0.append([f'N{g}',c,name(g,m),*[fmt(core(g,c,m)[k])for k in led.BD],tshow(timing(g,c,m))])
 main0=md(['任务','配置','全开组合','Y','U','V','6∶1∶1','解码时间比'],all0)
 scope='2026-12-26　BQMall 与 Johnny，LB_HIGH 32 帧，RA_HIGH 33 帧，QP22/27/32/37，两片等权。重训练 Current。五项分别拟合，123 个非空组合、5 个公共对照及 2 个根标志对照。各 16 个候选点，2,080 点按固定路径整数重放与普通解码核验。无补点，无正式全帧。'
 info=['# NX-R1　独立重构结果与证据',scope,'[方法与掩码](../../../atg_e10_mixed/nx_method.md) · [分析](../../../atg_e10_mixed/nx_results.md) · [原模型对照](../ma1_cross/README.md)','## 各项全开对 Current',main0,
 '## 索引',
 '模型和身份　'+links('catalog catalog_models models overview programs sources'),
 '训练与执行　'+links('training bvi_sources fit_count trace audit banks'),
 '实际结果　'+links('points curves summary qp qp_mean'),
 '条件与对照　'+links('effects direct direct_curves pairs symbols resources'),
 '解码时间　'+links('clock_summary clock_points clock_rounds clock_jitter single_check single_times'),
 '重建与边界　'+links('native recon reject'),
 '## 字段与口径',
 'group 为 N 后的任务号，mask 为组内掩码。相同字母在不同任务的含义见方法文档。候选号 0 在各任务下是同一条原始记录，实验 SPS 为 0x7000 加 100×任务号再加掩码。单一解码程序按合法标识选取权值，宏 0 拒绝实验标识。overview 中 symbol 是宏值。实际输入身份按 catalog 的 case 关联。完整历史对照点位于 [MA1](../ma1/points.csv) 与 [三组合并任务](../ma1_cross/points.csv)。',
 'points 计入对齐、防竞争和实验身份，排除校验 SEI。Y、U、V 为共同重建的 dB，码率为 kb/s。summary / curves 中 base 0 表示 Current，其他数字为重训子集。kind 为 add 时比较该分支加入前后。header_free 只去实验标识。qp 表中的 delta_pct 是实际单点变化，四个分量栏为只替换该 QP 的积分结果。direct 中 legacy 0 指公共条件 B，对旧组 1、2、3 的结果单列。symbols 的局部节省以正值为有利，不能替代 BD-rate。',
 '时间比以 Current 的 100% 为基准，负编号 −1 为实验程序读取 Current，−2 为独立宏 0。rounds 是交替轮数，Current 每轮取三次，完整时间按各点中位数求和后相除。single_check 另列依据主计时选择的最慢点复核，不回填主表。']
 storefile(data/'README.md','\n\n'.join(info)+'\n')
 add('README.md','- 2026-12-26 · [N1-R2 BVI-DVC','- 2026-12-26 · [NX-R1 五任务重构](atg_e10_mixed/nx_results.md) · [方法](atg_e10_mixed/nx_method.md) · [数据](results/atg_e10_mixed/nx/README.md)')
 add('atg_e10_mixed/README.md','2026-12-26 · [N1 五分支','2026-12-26 · [NX-R1 合并、末位置、跳过、幅值与残差标志](nx_results.md) · [方法与复现](nx_method.md)')
 add('results/README.md','- [N1-R2 BVI-DVC','- [NX-R1 五任务 130 个模型与对照](atg_e10_mixed/nx/README.md) · [逐点](atg_e10_mixed/nx/points.csv)')
 add('results/atg_e10_mixed/README.md','2026-12-26 · [N1 划分','2026-12-26 · [NX-R1 五项独立重构](nx/README.md)')
 add('TS_Predictor_Experiment_Log.md','## 2026-12-26 · N1-R2','## 2026-12-26 · NX-R1 五任务独立重构\n\n[实现](atg_e10_mixed/nx_method.md) · [报告](atg_e10_mixed/nx_results.md) · [数据](results/atg_e10_mixed/nx/README.md)。以 BVI-DVC 的 137 条已验证训练码流扩大抽样。N6、N4、N2、N5、N3 依次拟合、重放和验证。保留候选相对 Current、条件加入及旧版直接比较。主计时 8,096 次，另对各任务全开的最慢点独立复查。未扩大到正式全帧。')
 add('TS_Predictor_Results_Ledger.md','## 2026-12-26 · N1-R2','## 2026-12-26 · NX-R1 五项任务\n\n'+scope+'\n\n[数据索引](results/atg_e10_mixed/nx/README.md) · [逐片](results/atg_e10_mixed/nx/curves.csv) · [逐点](results/atg_e10_mixed/nx/points.csv) · [按 QP 替换](results/atg_e10_mixed/nx/qp.csv) · [计时](results/atg_e10_mixed/nx/clock_summary.csv)\n\n'+main0)
 allowed=[data/(key+'.csv')for key in keys+['catalog']]+[data/'README.md',docs/'nx_method.md',docs/'nx_results.md']+[d/k for k in ('README.md','atg_e10_mixed/README.md','results/README.md','results/atg_e10_mixed/README.md','TS_Predictor_Experiment_Log.md','TS_Predictor_Results_Ledger.md')]
 names0=sorted(f.relative_to(d.parent.parent).as_posix() for f in allowed)
 put(meta/'docs.json',names0)
 log('files',len(names0))
if __name__=='__main__':publish()
