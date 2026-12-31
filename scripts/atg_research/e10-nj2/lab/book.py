from catalog import *
from rate import led
import cells as x
from cells import sheet,pct,impact,qfloat
from xml.etree import ElementTree as ET
x.F=release/'NJ2.xlsx'
def build():
 x.sheets.clear();res=get('resources');tier=idx(res,'family')
 pairs=idx(get('direct'),'trial','ref','window','cfg')
 codes0=idx(get('catalog'),'name');traces=idx(get('activity'),'family','part','window','cfg')
 core=idx(get('attribution'),'family','window','cfg','task');times=get('timing')if(tables/'timing.csv').exists()else get('timing_main')
 def tag(s):return (s,5)
 def add(name,title,details,h,rows,width,l=2,height=28):sheet(name,title,details,h.split(),rows,width,l,height)
 def duo(z,label):return [impact(z[label+c])for c in cfgs]
 def task(n,part):return aliases[n+'-'+part]
 def value(n,part='ALL',ref='Current',wd='main'):
  a=task(n,part);b=task(ref,part)if ref!='Current'else'Current'
  return [impact(pairs.get((a,b,wd,c),{}).get('bd_611_pct',''))for c in cfgs]
 def cpu(n,pt):
  a=codes0[task(n,pt),];return [pct(a[g+'_cpu'])for g in cfgs]
 def template(n,pt):
  a=codes0[task(n,pt),]
  return [tag(n),int(a['id']),int(a['tables']),int(a['weight_B']),*value(n,pt),*value(n,pt,'R'),*value(n,pt,'H'),*cpu(n,pt),*[value(n,pt,'H',w)[i] for w in ('hold','extra')for i in range(2)]]
 scope=['R','H','Pr','M34','M30','PrM','M32','M36','M28','M26','Hist','Equal','Private','Mask','Pooled','Solo','C0','C1','C2','Focus','Rear','RefU','Wide','Tight','Fast']
 cols='方案 模式 表数 权值B 主LB 主RA LB对R RA对R LB对H RA对H LB耗时 RA耗时 补LB对H 补RA对H 追LB对H 追RA对H'
 w0=[16,10,9,11]+[14]*12
 add('01 完整N1','总表数限制下的 N1 对照','主窗各两片，分量 BD-rate 采用 6∶1∶1。负数节码。耗时相对独立 Current。R 为原组三，H 是 NJ1 的 78 表对照。M 后为首项表数，后三项共享剩余容量。',cols,[template(n,'ALL')for n in scope],w0)
 add('02 仅后三项','关掉 SplitFlag，单独验证后三项','先看 M30。它只用 26 张共享表。其余表不参与本页测试。PrM 与 M30 的后三项完全相同，重用相同模式。空白耗时表示没有单独计时。',cols,[template(n,'minus1')for n in scope],w0)
 v=[]
 for s in ('minus1','ALL'):
  for n in ('R','H','M30','M34','PrM','Mask','Equal','Private','Pooled','Solo','C0','C1'):
   for w in sets:
    a=codes0[task(n,s),];v.append([tag(n),'完整'if s=='ALL'else'后三项',panel[w],a['name'],int(a['id']),*value(n,s,'Current',w),*value(n,s,'H',w),*value(n,s,'R',w)])
 add('03 跨窗验证','主窗、补窗和追加窗分别核算','每格都是以指定版本为参考，按逐片四点重新积分。主、补、追加各自的两片不同，表内不把三套窗口混合平均。','方案 范围 窗口 实际开关 模式 LB对Current RA对Current LB对H RA对H LB对R RA对R',v,[14,12,12,21,10]+[16]*6)
 v=[]
 for j in range(1,5):
  for n in ('R','H','M34','M30','PrM','Equal','Mask','Private','Pooled','Solo'):
   a,b=(core[n,'main',c,str(j)]for c in cfgs)
   v.append([tag(topic[j-1]),n,a['solo'],int(a['mode']),int(a['n']),*[impact(t[k])for k in ('alone','last','vs_old','without_header')for t in (a,b)],*cpu(n,str(j))])
 add('04 子项与增量','独立、最后加入和同范围比较','末加为四项合开直接对关掉本项的方案。单开与末加均计身份信令。扣标识列仅诊断短窗开销，不能代替实测码率。','任务 方案 实际单开 模式 表数 LB独立 RA独立 LB末加 RA末加 LB对原项 RA对原项 LB扣标识 RA扣标识 LB时间 RA时间',v,[18,13,19,9,8]+[14]*10)
 rows0=[]
 for n in ['M30','M34','PrM','Rear','Focus']:
  for s in ('ALL','minus1'):
   for ref in ['R','H','Pr','Private','Equal','Mask','Solo','Pooled','M30','M34']:
    if n==ref:continue
    rec=[pairs[task(n,s),task(ref,s),w,c]for w in sets for c in cfgs]
    rows0.append([tag(n),ref,'完整'if s=='ALL'else'后三项',*[impact(q['bd_611_pct'])for q in rec],sum(int(q['wins'])for q in rec),sum(int(q['ties'])for q in rec)])
 add('05 机制对比','控制首项、表结构与共享方式','M30、Private、Equal、Mask 使用相同的 30 张首项表和相同的 26 个次级地址。Solo 与 Pooled 可重新选地址。胜点、等码点按三个历史窗口共 48 点统计。','候选 参考 范围 主LB 主RA 补LB 补RA 追加LB 追加RA 胜点 平点',rows0,[15,16,12]+[14]*6+[9,9])
 add('06 放回整模','仅替换 N1，其余事件仍用原联合模型','Six 与 Full 的对照范围分别为六项与含 Q 的完整方案。总收益为对 Current，增量均以同一范围的 R 或 H 为基准。表数仅计算 N1。','范围 '+cols,[[part,*template(n,part)]for part in ('Six','Full')for n in scope],[10]+w0)
 v=[]
 for r in res:
  q=r['family'];a=traces[q,'minus1','main','LB'];b=traces[q,'minus1','main','RA']
  v.append([tag(q),int(r['mode']),int(r['first']),int(r['secondary']),int(r['n']),int(r['shared']),int(r['triple']),r['per_task'],int(r['weight_B']),int(r['control_est_B'])if r['control_est_B']else'—',int(r['history']),qfloat(a['per_active']),qfloat(b['per_active']),qfloat(r['LB_avg_per_n1']),qfloat(r['RA_avg_per_n1']),int(r['LB_peak']),int(r['RA_peak'])])
 add('07 存储与访问','逻辑表数、权值与任务访问','共享计至少两项，三项共用为其子集。控制估算以地址 ID、步长、零点和任务系数单独计，未含地址生成电路。访问量按当前范围的常规事件为分母。','方案 模式 首项 后三项 并集 共享 三项共用 各项表数 权值B 控制估B 额外历史 LB次级均值 RA次级均值 LB四项均值 RA四项均值 LB峰值 RA峰值',v,[14,9,9,10,9,9,12,20,10,12,11]+[15]*4+[10,10])
 add('08 共享系数','物理表与三个任务的关系','K06 对应 M30 的 26 张共享表，K10 对应 M34 的 22 张。任务系数乘以步长与四位值减零点之差。0 不读取。S 表只有首项使用第一个系数。','字典 表号 地址函数 步长 零点 四叉或首项 方向 二叉三叉 使用任务数 含反向 非空级数 历史',[[tag(r['tag']),r['key'],r['source'],*[int(r[k])for k in ['step','zero','q','hv','bt','active','opposite','levels','trail']]]for r in get('trained_tables')],[12,14,15,9,9,14,10,13,14,12,12,10])
 add('09 解码时间','同核交替 CPU 计时','main 为六轮，其余为两轮筛查。回退比较以同一条 R 码流分别用 ER1 老程序和本工程解码。逐点最慢和去一点范围单独报告。','批次 候选 参考 配置 轮数 时间比 轮间低 轮间高 更快点数 去一点低 去一点高 峰值 峰值点 候选秒 参考秒',[[q['block'],tag(q['trial']),q['ref'],q['cfg'],int(q['n']),*[pct(q[k])for k in ('pct','low','high')],int(q['faster']),*[pct(q[k])for k in ('leave_low','leave_high','peak')],q['worst'],qfloat(q['seconds']),qfloat(q['anchor'])]for q in times],[13,22,22,10,9]+[14]*3+[12]+[14]*3+[35,12,12],3)
 add('10 全部模式','350 个编码模式与训练身份','使用 JVET_BJUT_NJ2_MODE 选择，0 恢复 Current。id 与 NJ1 的模式号相互独立。启动后核对身份。相同别名引用同一个模式。','编号 实际名称 模式 SPS 范围 角色 作用字典 任务表数 表数 权值B LB RA LB对R RA对R LB时间 RA时间 批次',[[t['number'],tag(t['name']),int(t['id']),t['sps'],t['scope'],t['role'],t['banks'],t['sizes'],int(t['tables']),int(t['weight_B']),impact(t['mainLB']),impact(t['mainRA']),impact(t['mainLB_R']),impact(t['mainRA_R']),pct(t['LB_cpu']),pct(t['RA_cpu']),t['timing']]for t in codes0.values()],[18,22,9,12,8,14,25,18,9,9]+[14]*6+[12],2,34)
 add('11 别名','方法简称与实际开关','1 至 4 是四项单开，minus1 是后三项。swap 是单项放回原模型且不突破预算的对照。Full 包含所有其它原始联合表。','系列 名称 角色 实际运行名 模式 SPS 统一编号',[[t['family'],tag(t['alias']),t['role'],t['name'],int(t['mode']),t['sps'],t['number']]for t in get('links')],[15,24,14,23,12,16,24])
 a=get('frontier')
 add('12 训练筛选','BVI 预算分配的开发费用','只用于筛选。单位是每百万 N1 事件相对原 R 的名义比特变化，不能当作实测 BD-rate。fast 不启用额外 W1 历史。R 以前见过这些开发片源。','字段池 首项字典 次级字典 首项数 次级数 总数 额外历史 开发LB 开发RA 加权目标',[[r['pool'],r['s'],r['m'],int(r['ns']),int(r['nm']),int(r['n']),int(r['trail']),*[qfloat(r[k])for k in ('LB','RA','loss')]]for r in a],[12,18,18,10,10,10,12,16,16,16])
 add('13 逐片结果','每个片段的分量与加权结果','固定决策整数重放对 Current。各片在四个实测 QP 上计算。逐点码率、PSNR 和文件指纹见 points.csv。','版本 窗口 配置 序列 Y U V 加权 胜点 平点',[[tag(r['trial']),panel[r['window']],r['cfg'],r['seq'],*[impact(r[k])for k in led.BD],int(r['wins']),int(r['ties'])]for r in get('curves')if r['ref']=='Current'],[21,14,11,24]+[15]*4+[10,10])
 if (tables/'later_summary.csv').exists():
  add('14 扩展复核','七片 LB 与四片 C 类 RA · 分开统计','LB7 每条 C/E 取一段，RAC 仅取四条 C 类。newLB 是补齐的三段 LB，newD 是单片 BQSquare。与表 3 有重复使用的片段。','集合 候选 直接基准 片数 Y U V 加权 胜点 平点',[[r['group'],tag(r['trial']),r['ref'],int(r['count']),*[impact(r[k])for k in led.BD],int(r['wins']),int(r['ties'])]for r in get('later_summary')if r['ref']in ['Current','H-ALL','H-minus1','R-ALL','R-minus1']],[13,22,20,10]+[15]*4+[10,10])
 if (tables/'factor_direct.csv').exists():
  add('15 方向与尺度','固定地址与开关的二乘二对照','on 只保留是否启用，abs 保留幅度，sign 只保留方向，both 同时保留两者。四组均从零另拟合，使用同一分支支持。分析用重放，不是新工程模式。','原方案 作用范围 实验 参考 窗口 配置 Y U V 加权',[[r['pair'],r['part'],r['factor'],r['ref'],panel[r['window']],r['cfg'],*[impact(r[k])for k in led.BD]]for r in get('factor_direct')if r['part']in ('minus1','ALL')],[12,13,13,27,13,9]+[15]*4)
 if (tables/'support.csv').exists():
  add('16 实际共用','跨任务访问同一个表单元','只计实际命中且四位值不同于零点的单元。反向指同一单元同时被正、负系数任务访问。读取占比的分母是这些非零读取。','字典 窗口 配置 活跃单元 共享单元 反向单元 非零读取 反向共用读取 占比',[[tag(r['dictionary']),r['window'],r['cfg'],*[int(r[k])for k in ('active_cells','shared_cells','opposite_cells','active_reads','opposite_reads')],pct(r['opposite_pct'])]for r in get('support')],[13,14,12,13,13,13,17,17,15])
 x.save()
 with zipfile.ZipFile(x.F)as z:
  assert not z.testzip()
  for i in range(1,len(x.sheets)+1):
   w=ET.fromstring(z.read('xl/worksheets/sheet%d.xml'%i));assert len(set(len(r)for r in w.find('{*}sheetData')[2:]))==1 and not list(w.iterfind('.//{*}f'))
if __name__=='__main__':build()
