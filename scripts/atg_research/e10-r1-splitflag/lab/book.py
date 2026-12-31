from assemble import *
import cells as cx
from cells import sheet,impact,pct,qfloat
from xml.etree import ElementTree as ET
cx.F=release/'SF1-R1.xlsx'
def make():
 cx.sheets.clear()
 tag=lambda t:(str(t),5)
 asint=lambda n:int(n)if n!=''else'—'
 tm=lambda n:pct(n)if n!=''else '—'
 sec=lambda n:round(float(n),3)
 desc={'main':'主窗','hold':'补窗','extra':'追加窗'}
 timing=idx(get('timing'),'part','id','ref','cfg');data=get('catalog');m=idx(data,'short')
 direct=idx(get('rd_direct'),'trial','ref','window','cfg')
 def cpu(s,u,ref,c):return tm(timing.get((s,u,ref,c),{}).get('pct',''))
 def pairs(z,f=''):return [impact(z[d+'_'+c+f])for d in windows0 for c in countries]
 def add(label,note,title,head,rows0,w,n=1,h=26):sheet(label,note,title,head.split(),rows0,w,n,h)
 order=['C','T9','U6','U5','U1','T7','T8','T11','A','B']
 main=[]
 for u in order:
  z=m[u,];mtd='ext'if u in ('C','T9','U6','U5','U1')else'more'
  main.append([tag(u),int(z['mode']),*[int(z[k])for k in ('a','b','c','tables','weight_B')],*pairs(z),*[cpu(mtd,u,'Current',c)for c in countries],mtd])
 add('01 选型','SplitFlag 独立收益 · 固定 R1 权值','负数节码。每格为两片四点的 6∶1∶1 等权平均，均对重训练 Current。主窗与补窗参与了 U 系列设计。追加窗单列。时间是主窗同核解码 CPU 百分比。U6 的十轮结论见第 13 页。','方法 模式 A B C 总表 权值B 主LB 主RA 补LB 补RA 追加LB 追加RA LB时间 RA时间 批次',main,[12,9,7,7,7,8,11]+[14]*6+[15,15,11],2,30)
 add('02 对C增量','把原组三的 30 张 SplitFlag 表作为参考','每项均对原版 C 直接重算 BD-rate。主窗、补窗和追加窗各自的两片内容不同。新增表与移除表都是原模型的零起点表号。','版本 模式 表数 权值B 主LB 主RA 补LB 补RA 追加LB 追加RA 换入 移除',[[tag(z['short']),int(z['mode']),int(z['tables']),int(z['weight_B']),*pairs(z,'_delta'),z['plus'],z['minus']]for z in data if z['scope']=='SF' and z['role']in ('replace','posthoc','single')],[15,9,9,11]+[14]*6+[37,39],2,48)
 fact=idx(get('factor_direct'),'trial','ref','window','cfg')
 out=[]
 for u in ('U6','T9'):
  for title,x,b in [('留存 C 单开',u+'-K','Current'),('原移出部分单开',u+'-O','Current'),('新换入部分单开',u+'-A','Current'),('原表加回留存表','C',u+'-K'),('新表加到留存表',u,u+'-K'),('联合对 Current',u,'Current'),('净换表收益',u,'C')]:
   out.append([tag(u),title,x,b,*[impact(fact[x,b,a,c]['bd_611_pct'])for a in windows0 for c in countries]])
 add('03 收益分解','同一批留存表上直接比较','K 是保留的联合表，O 是原组移出的联合表，A 是换入的时域表。T9 保留 26 张，U6 保留 27 张。最后一行是替换后对原版的直接比较。','候选 对比含义 测试 参考 主LB 主RA 补LB 补RA 追加LB 追加RA',out,[10,26,14,14]+[15]*6,2,29)
 add('04 放回整模','仅替换 SplitFlag，保持其余事件原样','独立收益按同一范围的旧方案作直接参考。N1 为整个划分族，Six 为 6 项，Full 包含 Q。整模总收益不能归给换表。','版本 参考 模式 主LB总 主RA总 主LB增 主RA增 补LB增 补RA增 追LB增 追RA增',[[tag(q['short']),q['ref'],int(q['mode']),impact(q['main_LB']),impact(q['main_RA']),*pairs(q,'_delta')]for q in data if q['scope']!='SF'and q['short'].split('-')[-1]in ('T7','T9','U1','U5','U6','U7')],[18,15,9]+[14]*8,2)
 out=[]
 for q in get('rd_increments'):
  if q['context']!='ABC' or q['trial']==q['ref']or q['block']=='Current':continue
  out.append([tag(q['name']),q['component'],q['block'],desc[q['window']],q['cfg'],impact(q['alone']),q['trial'],q['ref'],impact(q['bd_611_pct']),int(q['wins'])])
 add('05 跨来源消融','首批 16 套组合的独立与末加贡献','每个来源只统计该方案真正用到的表。相同集合复用先登记的模式，例如 T7 的 A 部分也被 T6 使用。胜点为 8 个点中计费比特更少的点数。','组合 来源 独开模式 窗口 配置 独开收益 联合 缺项参考 最后加入 胜点',out,[12,10,17,14,12,16,14,17,18,10],2)
 add('06 逐表归因','T9 换入和移出的八张表','全部以同一组 26 张表为起点。末加对缺该表的版本直接积分。Shapley 列按加入顺序平均分配对 Current 的 BD-rate 差值，单位为百分点。','表号 方向 窗口 配置 单开 对26张 末加 改善背景数 共计 Shapley百分点',[[tag(t['table']),'换入'if t['series']=='in'else'换出',desc[t['window']],t['cfg'],*[impact(t[k])for k in ['alone','on26','added_last']],int(t['wins']),8,round(float(t['shapley_pp']),6)]for t in get('diag_attribution')],[11,12,14,12,16,16,16,15,9,21],2)
 add('07 解码计时','同点同核交替计时','head 首版 6 轮，more 与 scope 首版两轮。ext 为扩展构建四轮。C 为同程序原三组中的联合表，FD2 为原程序直接解码相同 C 流。比值低于 100% 意味着耗时更短。','批次 候选 参考 配置 轮数 CPU比 轮间低 轮间高 更快点数 最慢比 最慢点 候选秒 参考秒',[[q['part'],tag(q['id']),q['ref'],q['cfg'],int(q['rounds']),*[tm(q[z])for z in ['pct','low','high']],int(q['wins']),tm(q['peak']),q['worst'],sec(q['time']),sec(q['anchor'])] for q in get('timing')],[11,16,17,10,9,16,16,16,12,16,38,12,12],3)
 add('08 查表量','SplitFlag 实际查表负担','平均每 bin 的分母是全部常规 bin。事件读取按选定路径逻辑计数。列出 SplitFlag 作用域的成本，未计通用程序中其它常驻表和参考图存储。','版本 窗口 配置 表数 权值B 事件数 读取数 平均每事件 平均每bin 最多每事件 改变概率次数',[[tag(q['short']),desc[q['window']],q['cfg'],int(q['base_n']),int(q['weight_B']),int(q['split']),int(q['loads']),qfloat(q['per_flag']),qfloat(q['per_bin']),int(q['peak']),int(q['changed'])]for q in get('rd_summary') if q['scope']=='SF'],[15,12,11,10,11,15,16,16,15,15,17],2)
 add('09 全部模式','214 种可切换版本','TypeDef.h 只改 JVET_BJUT_SF1_MODE，0 恢复 Current。模式 17 默认为 T9，207 为 U6。完整代码与模式表见配套工程。各表数量均只计 SplitFlag。','编号 版本 模式 SPS 范围 角色 A B C 权值B 主LB 主RA 补LB 补RA 追LB 追RA 原表号',[[q['number'],tag(q['short']),int(q['mode']),q['sps'],q['scope'],q['role'],*[int(q[c])for c in ('a','b','c','weight_B')],*pairs(q),q['tables_on']] for q in data],[17,17,9,12,10,17,7,7,7,10]+[14]*6+[58],2,48)
 t0=[q for q in get('rd_curves')if q['ref']=='Current']
 add('10 分片曲线','每片对 Current 的四点分量曲线','先按每片 Y、U、V 的 PSNR 与对数码率计算分量 PCHIP，再按 6∶1∶1 加权。逐点及全部直接对照可在数据包复算。','版本 窗口 配置 序列 Y U V 加权 胜点',[[tag(q['trial']),desc[q['window']],q['cfg'],q['seq'],*[impact(q[z])for z in rate.led.BD],sum(int(z0['bits'])<int(z0['ref_bits'])for z0 in byseq[q['trial'],q['window'],q['cfg'],q['seq']])]for q in t0],[18,15,12,27,17,17,17,17,12],3)
 add('11 原始表号','82 张冻结查找表的地址与步长','A 为 VRM-L，B 为 W1，C 为 J3-Add。offset 是由固定单元均值与原截距分摊得到的值。历史依赖列仅指 W1 额外历史。','表号 位宽 步长 适用路径 历史依赖 分摊偏置 原始地址表达式',[[tag(q['code']),int(q['bits']),int(q['step']),q['conditional'],int(q['trail']),float(q['offset']),q['address']] for q in get('inventory')],[11,9,9,16,14,16,107],1,47)
 add('12 单表替换','1,560 种单表交叉的名义费用','单位为每百万个 SplitFlag 的估计增减比特，仅 BVI-DVC。每点先归一，再按样本量平方根加权。负数改善，不能视为 BD-rate。','换入 换出 选型LB 选型RA 检查LB 检查RA 历史依赖',[[tag(r['enter']),r['drop'],*[sec(r[k])for k in ('pick_LB_sqrt','pick_RA_sqrt','check_LB_sqrt','check_RA_sqrt')],int(r['trail'])]for r in sorted(get('swaps'),key=lambda r:float(r['robust']))],[16,16,20,20,20,20,15],2)
 add('13 十轮复核','U6 解码时间复核 · 三者六种顺序','ext 为四轮原始数据，balance 为独立六轮，combined 在每点合并全部十轮。对 FD2 使用原程序，对 C 使用 SF1 同程序。删除单个工作点只做敏感性分析。','批次 配置 基准 轮数 U6时间比 分轮低 分轮高 更快点数 最差点比值 去一点最低 去一点最高',[[tag(z['stage']),z['cfg'],z['ref'],int(z['rounds']),*[tm(z[k])for k in ('pct','low','high')],int(z['faster']),*[tm(z[k])for k in ('worst','leave_low','leave_high')]]for z in get('precision')],[18,12,12,9,17,16,16,14,16,16,16],2)
 cx.save()
 with zipfile.ZipFile(cx.F)as z:
  assert not z.testzip()
  for i in range(1,len(cx.sheets)+1):
   tree=ET.fromstring(z.read('xl/worksheets/sheet%d.xml'%i));a=tree.find('{*}sheetData');assert len(set(len(y) for y in a[2:]))==1 and not list(tree.iterfind('.//{*}f'))
if __name__=='__main__':
 byseq=cc.defaultdict(list)
 for q in get('rd'):byseq[q['short'],q['window'],q['cfg'],q['seq']].append(q)
 make()
