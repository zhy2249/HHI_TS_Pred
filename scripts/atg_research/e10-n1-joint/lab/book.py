from catalog import *
from rate import led
import cells as x
from cells import sheet,impact,pct,qfloat
from xml.etree import ElementTree as ET
x.F=release/'NJ1-R1.xlsx'
def make():
 x.sheets.clear()
 def tag(t):return(t,5)
 def add(name,title,note,h,data,w,lock=2,height=29):sheet(name,title,note,h.split(),data,w,lock,height)
 def pp(a):return '—'if not a else pct(a)
 cats=get('catalog');by=idx(cats,'name');joint=get('complete');d=idx(get('direct'),'trial','ref','window','cfg')
 task=idx(get('per_task'),'family','window','cfg','task')
 time=get('timing')if(tables/'timing.csv').exists()else get('timing_main')
 def dual(r,tag):return [pp(r[c+'_'+tag])for c in cfgs]
 def two(r,tag):return [impact(r[tag+c])for c in cfgs]
 rows0=[]
 for f in ['R','SF','H','B','L','Pr','B56','H56','L28','L27','L40','H78','A','W','BX','CX','UX','X32','X28']:
  q=next(t for t in joint if t['family']==f)
  rows0.append([tag(f),q['title'],int(q['mode']),q['allocated'],int(q['distinct']),int(q['weight_B']),*dual(q,'bd'),*dual(q,'increment'),*dual(q,'cpu'),*two(q,'hold'),*two(q,'extra'),q['number']])
 add('01 合并总览','四个子项合并后的完整 N1','主窗均对重训练 Current。增量直接对 R（原组三完整 N1）重新积分。H、B、L 是独选后直接合并，Pr、B56、L28 等在总表数限制下另做组合。去重表数与权值量只计 N1。','方案 技术范围 模式 四项配额 去重表数 权值B 主LB 主RA LB增量 RA增量 LB时间 RA时间 补LB 补RA 追LB 追RA 统一编号',rows0,[12,25,9,18,11,11]+[14]*10+[16])
 def parts(fs):
  ret=[]
  for j in range(4):
   for f in fs:
    a,b=(task[f,'main',c,str(j+1)]for c in cfgs)
    ret.append([tag(f'N1.{j+1} '+zh[j]),f,a['solo'],int(a['mode']),int(a['n']),int(a['bytes']),*[impact(z[u])for u in ('alone','vs_old','last','in_original')for z in (a,b)],pp(a['LB_cpu']),pp(a['RA_cpu']),a['number']])
  return ret
 hx='语法 方案 实际单开 模式 表数 权值B LB独立 RA独立 LB对原单项 RA对原单项 LB末加 RA末加 LB放回原版 RA放回原版 LB时间 RA时间 统一编号'
 width=[24,10,16,9,9,11]+[15]*10+[16]
 add('02 各项三档','四个任务的独立选表 · 原版与三档','表数为该项静态可用表数。独立对 Current。对原单项以同语法的 R 为基线。末加为联合版对关闭本项的联合版。放回原版只替换本项后对原 R。相同模式已合并。',hx,parts(['R','H','B','L']),width)
 add('03 分配后单项','全局预算分配后，各项还有多少收益','每个任务可用不同的表子集，也可以共同访问同一张表。去重总量见第 6 页。无实测计时显示横线。',hx,parts(['Pr','H56','B56','L28','L27','L40','H78','UX']),width)
 add('04 条件增量','单开、末加与在原版上替换','独立、末加均包含实验信令。无标识列只诊断短窗成本，不作为实际收益。若有四项的全部子集，按全部排列分配对 Current 的差值，给出百分点归因。','版本 语法 窗口 配置 单开 对原单项 末加 去一 放回原版 无标识 归因百分点 有利背景数 单开代号 去一代号 替换代号',[[tag(z['family']),zh[int(z['task'])-1],panel[z['window']],z['cfg'],*[impact(z[k])for k in ('alone','vs_old','last','drop','in_original','without_header')],round(float(z['shapley_pp']),6)if z['shapley_pp']else'—',int(z['wins_of_8'])if z['wins_of_8']else'—',z['solo'],z['less'],z['swap']]for z in get('per_task')],[11,16,12,10]+[15]*6+[16,14,15,17,17])
 add('05 跨窗口','以原组三的相同开关为直接参照','每个配置两片等权。每格为同作用范围直接重算结果，win 表示该配置 8 个 QP 点中节码的数量，tie 表示等码。补窗与追加窗单列。','候选 参照 窗口 配置 Y U V 加权 win tie 序列1 结果1 序列2 结果2',[[tag(r['trial']),r['ref'],panel[r['window']],r['cfg'],*[impact(r[z])for z in led.BD],int(r['wins']),int(r['ties']),r['seq1'],impact(r['first']),r['seq2'],impact(r['second'])]for r in get('direct')if r['trial'].endswith('-ALL')and r['ref']in ['R-ALL','SF-ALL','H-ALL','B-ALL','L-ALL','Current'] and r['ref']!=r['trial']],[16,15,13,10]+[14]*4+[9,9,22,15,22,15])
 add('06 表共享','每张物理表仅计一次','配额为四项分别可用的表数。共享表计至少两个子项共同使用的表。重复计数是直接相加多算的张数。每事件与每 bin 的分母分别是 N1 事件及所有常规 bin。','方案 配额 静态和 去重 共享表 三项共用 重复计数 权值B W1额外历史 LB每事件 RA每事件 LB每bin RA每bin LB峰值 RA峰值',[[tag(z['family']),z['allocated'],*[int(z[k])for k in ('summed','distinct','shared','triple','duplicate','weight_B','history')],*[qfloat(z[c+'_'+k])for k in ('avg_per_n1','avg_per_regular','peak')for c in cfgs]]for z in joint],[12,18,10,10,10,12,12,12,14,14,14,13,13,10,10])
 add('07 回到整模','在原六项和含 Q 的原组三中仅替换 N1','Six 对原 N1～N6。Full 对含 Q 的完整组三。总收益对 Current，增量直接对同范围的参考。程序计时只覆盖代表方案。','方案 模式 参考范围 LB总 RA总 LB增量 RA增量 补LB增量 补RA增量 追LB增量 追RA增量 LB时间 RA时间',[[tag(q['name']),int(q['id']),'R-'+q['part'],*two(q,'main_'),*[impact(q[w+'_'+c+'_gain'])for w in sets for c in cfgs],*dual(q,'cpu')]for q in cats if q['role']=='merge'],[18,10,15]+[15]*10)
 add('08 主窗解码','同一测试点固定核心交替解码','百分数为候选 CPU 秒与所列参考的比。ER1 为原组三 R1 对应程序，FD2 为上轮通用解码程序，R-ALL 为本程序中的同权值复现。各轮比值范围不构成置信区间。','批次 候选 参考 配置 轮数 时间比 轮间低 轮间高 更快点数 去一点低 去一点高 最慢比 最慢点 候选秒 基准秒',[[q['block'],tag(q['trial']),q['ref'],q['cfg'],int(q['n']),*[pp(q[k])for k in ('pct','low','high')],int(q['faster']),*[pp(q[k])for k in ('leave_low','leave_high','peak')],q['worst'],qfloat(q['seconds']),qfloat(q['anchor'])]for q in time],[14,17,16,10,8]+[15]*3+[12]+[15]*3+[36,12,12],3)
 add('09 运行模式','完整工程的 290 个编码模式','以 TypeDef.h 内 JVET_BJUT_NJ1_MODE 选取。0 恢复 Current。四个内核编号见第 12 页。权值规模按 N1 本体计。旧流标识只在逐点一致时保留。','编号 名称 模式 SPS 范围 配额 表数 权值B LB RA LB对照 RA对照 LB时间 RA时间 内核 旧版身份 全部表号',[[tag(q['number']),q['name'],int(q['id']),q['sps'],q['profile'],q['sizes'],int(q['tables']),int(q['weight_B']),*two(q,'main_'),*[impact(q['main_'+c+'_gain'])for c in cfgs],*dual(q,'cpu'),q['units'],q['parent'],q['keys']]for q in cats],[21,18,9,13,15,15,9,11]+[14]*6+[20,19,93],3,69)
 add('10 别名与消融','完整方案与子实验对应','不同代号可能对应完全相同的四项取表方式。运行时只需切换到实际模式。1～4 为四个独立子项，minus 为删项，swap 为只替换该项。','系列 对照名 说明 实际运行名 模式 SPS 编号',[[z['family'],tag(z['alias']),scope[z['role']],z['name'],int(z['mode']),z['sps'],z['number']]for z in get('links')],[13,22,20,21,11,14,20])
 add('11 表的归属','逐表检查跨任务共享','A 表源自 VRM-L，B 源自 W1，C 源自 J3-Add。编号从 0 起，任务编号 1～4 对应是否划分、四叉、方向、二叉或三叉。','方案 表号 归属项 使用次数 位宽',[[z['family'],tag(z['table']),z['tasks'],int(z['multiplicity']),int(z['bits'])]for z in get('membership')],[18,20,23,19,16])
 add('12 内核','冻结权值表集合与固定截距','类型 0 表示关闭，1～3 对应原 A、B、C，4 表示子集或交叉。三个偏置分别是 B 公共段、B 的扩展段、C 的全段。','内核 任务 类型 表数 A B C 权值B 额外历史 偏置0 偏置1 偏置C 所有表号',[[int(r['index']),tag(roles[int(r['task'])]),*[int(r[k])for k in ('kind','n','a','b','c','wbytes','history','bias0','bias1','biasC')],r['keys']]for r in get('banks')],[10,19,9,9,8,8,8,10,11,9,9,9,89],2,53)
 add('13 逐片结果','对 Current 的四点 BD-rate','固定编码决策实际整数码流重放。逐 QP 码率、PSNR、原始参考及哈希记录在配套 points.csv。','模式 版本 窗口 配置 片名 Y U V 加权 节码点数 等码点数',[[int(by[r['trial'],]['id']),tag(r['trial']),panel[r['window']],r['cfg'],r['seq'],*[impact(r[k])for k in led.BD],int(r['wins']),int(r['ties'])] for r in get('curves') if r['ref']=='Current'],[10,19,14,11,24]+[15]*4+[13,13],2)
 x.save()
 with zipfile.ZipFile(x.F)as zipf:
  assert not zipf.testzip()
  for i in range(1,len(x.sheets)+1):
   w=ET.fromstring(zipf.read('xl/worksheets/sheet%d.xml'%i));t=w.find('{*}sheetData')
   assert len(set(len(y)for y in t[2:]))==1 and not list(w.iterfind('.//{*}f'))
if __name__=='__main__':make()
