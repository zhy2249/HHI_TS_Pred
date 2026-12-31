from data import *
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
 note='以原始文件比特作分母。567 一列为总节省，其余模型数值为相对 567 的增量。正数有利，均为离线名义费用。'
 page('复核汇总','S16 冻结后复核 · BVI-DVC',note,'配置 片源 点数 567 Q4 Q8 自适应 固定 无历史 A4 D4 跨方向边际 正边际点','cfg #titles #n %baseline +four +shift +main +fix +static4 +A4 +D4 +cross #wins',load('transfer_check'),1)
 for key,n in [('check','复核'),('select','选型')]:
  page(n+'逐点','按片源检查增量',note,'片名 配置 QP 帧 567 Q4 Q8 浮点 固定 无历史 跨方向边际 同方向边际 交互','seq cfg #qp #frames %baseline +four +shift +main +fix +static4 +cross +within +interaction',load('transfer_points_'+key))
 page('量化','附加参数的整数表示','总节省相对 Current。损失为浮点与整数方案的节省差。概率行不同并不要求真值不同。','方案 配置 点数 正增量点 567 总节省 增量 浮点增量 量化损失 最差增量 最好增量 改行率 活跃率','label cfg #points #pos %baseline %total +gain +origin %loss %lo %hi %drift %active',load('quant_summary_check'))
 page('跨方向','10 个方向的状态分解','同向和其他方向在相同完整遗忘过程中计费，不直接相加。仅计新增向量的读出作用。','片名 配置 QP 仅公开项 同向加公开 其他加公开 完整贡献 跨方向边际 同向边际 交互','seq cfg #qp %terms %own %other %main +cross +within +interaction',load('transfer_points_check'))
 page('分项','接收任务的费用分摊','各接收项的贡献可加，解释读出位置。不能据此推断单项独立启用或重训收益。','配置 子项 名称 567 A4 D4 Q4 Q8 Q8相对A4','cfg key title %base +A4 +D4 +four +shift +delta',load('destinations'))
 page('CPU','附加概率内核计时 · ns/事件','使用八个选型点。统计固定逻辑核上预热后的三轮中位数，不含原 567 和完整解码过程。','片名 配置 QP 事件 A4 Q4 Q8 Q4最短 Q4最长 Q8最短 Q8最长','seq cfg #qp #n ~A4 ~four ~shift ~four_min ~four_max ~shift_min ~shift_max',load('timings'))
 page('路径对照','相同局部活跃度的三假设模型','CTU、CU 均使用真实入口，每个作用域开始时重置。按片源等权的理想概率费用。','范围 配置 强度 共同 反转系数 分开 共同减分开','area cfg ~scale +joint +negative +solo +vs_solo',[dict(r,area='CTU' if r['span']=='-2' else 'CU') for r in load('aligned_summary')])
 page('系数统计','系数特征逐项交叉分析','detail 1 为保留原上下文，0 为按幅值层级。仅使用 19 个探索源。','条件 detail 配置 全部 显著性 幅值 阈值1 阈值2 阈值3','metric #detail cfg +total +sig +amp +g1 +g2 +g3',sorted(load('coeff_summary'),key=lambda r:-float(r['total'])))
 page('阶段选择','状态设计的重训对照','S16_0 无历史，_1 固定保留，_2 自适应。R16 对应有符号、逐事件轮换与按系数轮换。末位为轮次。','版本 配置 缩放 片源 正增量点 增量 旁路 普通 显著性 幅值','label cfg ~scale #sources #pos +extra +EP +reg +r31 +amp',[x for a in ['S16','R16']for x in load(a+'_select_total') if x['scale']=='0.75'])
 page('数据','已有 BVI-DVC 流的角色和观测核验','train 探索拟合，select 四源选择，check 六源复核。没有使用 CTC 训练。','片名 用途 配置 QP 帧 码流比特 常规 旁路 SHA256','seq part cfg #qp #frames #bits #regular #ep source',load('cohort'))
 cc.save()
 with ZipFile(cc.F)as z:
  assert z.testzip()is None
  for n in z.namelist():
   if n.endswith('.xml'):ET.fromstring(z.read(n))
  for i,n in enumerate(sizes,1):
   sh=ET.fromstring(z.read(f'xl/worksheets/sheet{i}.xml'));arr=sh.findall('.//{*}row')[3:];assert len(arr)==n
   if i==1:assert abs(float(arr[0].findall('{*}c')[5].find('{*}v').text)*100-float(load('transfer_check')[0]['shift']))<1e-9
if __name__=='__main__':build()
