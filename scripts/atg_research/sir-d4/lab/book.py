from metrics import *
import cells as cc
from xml.etree import ElementTree as ET
from zipfile import ZipFile
def build():
 cc.sheets.clear();sizes=[]
 def page(title,desc,note,keys,names,rows,lock=2):
  h=keys.split();z=names.split();assert len(h)==len(z),(title,len(h),len(z))
  def cv(r,k):
   p=k[0];v=r[k[1:]]if p in '#%~+'else r[k]
   if v=='':return '—'
   if p=='#':assert float(v).is_integer();return int(float(v))
   if p=='~':return round(float(v),6)
   if p=='%':return cc.pct(float(v))
   if p=='+':return cc.pct(float(v),12 if float(v)>.019999 else 7 if float(v)>0 else 6 if float(v)<0 else 13)
   return v
  arr=[[cv(r,key)for key in z]for r in rows];sizes.append(len(arr));ln=lambda x:sum(2 if ord(t)>127 else 1 for t in x)
  widths=[max(13,min(42,max(ln(str(x[i]))if isinstance(x[i],str)else 12 for x in arr)+3),ln(k)+2)for i,k in enumerate(h)]
  cc.sheet(title,desc,note,h,arr,widths,lock,24)
 picks=['B8','H16','L4','D8','S4','LiteOnly']
 def role(v):return v['model']in picks
 def pick(v):return v['model']=='B8'
 def cn(rows):
  return [{k:{'audit':'留出','build':'开发轮换','pooled':'折外汇总','LiteOnly':'P4','first':'首段','later':'其余'}.get(v,v)for k,v in r.items()} for r in rows]
 best=sorted([z for z in get('overall')if z['scope']=='audit'and role(z)],key=lambda z:(picks.index(z['model']),z['cfg']))
 page('01 留出结果','五个留出片名 · 一套冻结参数','LB 和 RA 各 12 点。主列为 567 费用减候选费用，除以 Current 整点比特。换分母列改用旧 567 整点比特。正值为名义节省，尚未实测 BD-rate。','版本 配置 点数 改善点 过0.20% 567原收益 新增节省 换567分母 合计估计 最低新增 最高新增 读数每bin','model cfg #n #wins #over20 %base %gain %host_share %total %min %max ~avg_reads',cn(best))
 page('02 全部范围','固定留出与交叉验证分列','开发集每个片源使用未包含该片名的模型。LB7 和 RAC 复用折外预测，不能当成一份参数的独立盲测。','版本 配置 范围 片数 点数 567原收益 新增节省 合计 按片等权 改善点 改行率','model cfg scope #sequences #n %base %gain %total %by_title #wins %different',cn([r for r in get('overall')if role(r)and r['scope']in ['build','audit','pooled','LB7','RAC']]))
 page('03 共享归因','相同读取次数下的联合增量','均按 Current 比特计费。同读数对照的 net 等于共享减独立。其余列是主版 B8 的再优化或消融差值，不可与 net 相加。','组别 配置 点数 同读次数 独立 共享 共享净增量 胜出点 仅状态共享差 具名来源差 联合拟合差 两项交互 延迟影响','split cfg #n ~reads %within %cross %net #better %adapt %residual %joint_fit %interaction %delay',cn(get('contrast')))
 page('04 九方向','按接收方计费的九个方向','各行均以整条码量为分母。同一组内可按方向相加。micro 是该方向内部事件的汇聚费用降幅。','模型 范围 配置 方向 常规事件 方向原收益 额外节省 方向合计 方向内降幅 读取每事件','model scope cfg part #n %base %increment %after %micro ~reads',cn([x for x in get('nine')if x['model']in ['B8','L4','H16']]),3)
 page('05 全子任务','B8 的 37 个接收任务','每组按目标事件归属，贡献之和等于全体常规事件的节省。相同信息可能用于多个接收方。','配置 范围 方向 任务 含义 常规bin 原费用bit 新费用bit 原节省 增量 读取 改善点 样本点','cfg scope part role task #n ~old ~new %old_gain %gain ~reads #wins #points',cn([x for x in get('all_tasks')if pick(x)]))
 page('06 传递关系','逐条关闭指定来源 · 按净损失排序','冻结 B8 权值，不重训。移除一条指定来源后节省量下降为正。未指名的短历史仍保留。单条移除值不可相加。','配置 序号 提供方 接收方 节省损失 覆盖点 事件数 静态非零 动态非零 改变概率行','cfg #rank source reader %drop #cases #events #named_static #named_dynamic #changed',get('direction'))
 page('07 机制对照','全部预登记的 31 种读出或消融','Static 和 State 共用 B8 标尺。Prior 是独立拟合后相加，NoLag1 只延迟动态误差更新，仍有短历史。','版本 配置 范围 整体增量 N04及N05及显著性 其余合计 单独显著性 旧354表覆盖项 附加读数 最小 最大 费用KL','model cfg scope %gain %triangle %rest %uncovered %active ~avg_reads %min %max %kl',cn([x for x in get('overall')if x['scope']in ['audit','build']]))
 page('08 逐片','每个片段四点等权','同序列在不同起点拆分显示。阅读时先看五个留出片名，再查看开发期轮换的条件稳定性。','范围 配置 片名 起点 567节省 新增节省 合计 改善点 最小 最大 N01 N02 N03 N04 N05 N06 N07 N08 N09','split cfg seq #start %base %gain %total #wins %min %max %N01 %N02 %N03 %N04 %N05 %N06 %N07 %N08 %N09',cn([r for r in get('by_window')if pick(r)]))
 page('09 逐QP','按同一 QP 的工作点平均','数值为相应 QP 的实际事件概率费用。没有新 RD 曲线。','版本 配置 范围 QP 点数 原节省 新增节省 合计 改善点 最小 最大','model cfg scope #qp #n %base %gain %total #wins %min %max',cn([r for r in get('qp')if role(r)]))
 page('10 全部64点','所有历史窗口 · 按点复核','后四列分列高收益、轻量、纯状态版本及同读数共享增量。所有新增费用来自固定路径。','范围 配置 序列 起点 QP 帧数 原567 B8新增 B8合计 H16新增 L4新增 P4新增 同读数净增量','split cfg seq #start #qp #frames %base %gain %total %high %light %mini %diff',cn(get('short')))
 page('11 首段贡献','首个算术重置段与其余段分别计费','每条历史记录的段数和帧数匹配。分母仍为整点比特，两行贡献可以相加。','范围 配置 位置 常规bin B8 L4 H16','split cfg when #n %increment %reduced %high',cn(get('epochs')))
 page('12 实现代价','冻结部署参数 · 额外资源','紧凑参数文件不含旧 567、程序和动态缓存。状态列按 C++ 实际整数及历史结构计算，不含容器开销。读取与更新按常规事件加权。','版本 配置 参数B 寄存值数 最紧寄存B 数组B 其他历史B 合计状态B 查表 动态读取 更新 峰值更新','model cfg #bytes #values #state_low #bank_bytes #history #state_bytes ~lookups ~read ~writes #peak',get('resources'))
 page('13 条件与更新','冻结模型的每个接收任务','静态读和动态读是预测成本。写入按当次事件需要维护的有效统计单元计数。','方案 任务 标号 静态读 动态读 更新','mode key #id #static #dynamic #updated',get('gates'))
 page('14 数值示例','FourPeople · 留出 · QP27 · B8','当前真值只在费用和后续更新中使用。A 为条件读出和，B 为移位后的有符号状态和。','事件号 段号 接收编号 上下文 旧原始行 567行 真值 A B 修正档 新行 旧费用 新费用','event frame role c u q y lookup residual tick row ~loss_before ~loss_after',get('example'))
 page('15 移植复核','独立整数读出 · 逐任务汇总','每组复核项数为复核点数乘 37。全部工作点 B8 还核对了两部分整数和。','版本 范围 核对数 常规bin 改变行数 费用最大差','model scope #checks #n #changed ~delta',cn(get('checked_models')))
 cc.save()
 with ZipFile(cc.F)as z:
  assert z.testzip() is None
  for f in z.namelist():
   if f.endswith('.xml'):ET.fromstring(z.read(f))
  for i,n in enumerate(sizes,1):
   sh=ET.fromstring(z.read(f'xl/worksheets/sheet{i}.xml'));rows=sh.findall('.//{*}row')[3:]
   assert len(rows)==n and not sh.findall('.//{*}f')
   if i==1:
    for r,y in zip(rows,best):assert abs(float(r.findall('{*}c')[6].find('{*}v').text)*100-float(y['gain']))<1.e-9
if __name__=='__main__':build()
