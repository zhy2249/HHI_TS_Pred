from thirty import *
wk=work21;dist=pub21;srcdir=lab21;take=tab21;export=save21;tb=tb21
import style28 as cc
from xml.etree import ElementTree as ET
from zipfile import ZipFile
def build():
 cc.F=pub30/'SIR-D6-30.xlsx';cc.sheets.clear();sizes=[]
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



 names=['Slim30','Byte30','Open30','Lean29','Joint27','A4','567']
 main=[v for v in tab30('bd_summary')if v['label']in names and v['ref']=='Current']
 main.sort(key=lambda q:(names.index(q['label']),['LB7','RAC','LBC','LBE'].index(q['scope'])))
 bd='%bd_y_pct %bd_u_pct %bd_v_pct %bd_611_pct'
 new=names[:3]
 page('总览','固定编码路径的短窗 BD-rate','以重训练 Current 为参考，负数为节省。LB 七片 32 帧，RA 四片 C 33 帧。','实现 范围 片数 Y U V 6∶1∶1 改善片数 达3%片数','label scope #clips '+bd+' #wins #target3',main)
 page('直接比较','对同窗其他参考直接积分','6∶1∶1 为三项 BD-rate 加权平均。负数表示节省。','版本 参考 样本 片数 Y U V 6∶1∶1 胜片数','label ref scope #clips '+bd+' #wins',[r for r in tab30('bd_summary')if r['label']in new and r['ref']in names+['Current']])
 page('逐片','实测四点短窗','固定编码决策，分量沿用相同重建的参考点。','版本 参考 配置 片名 Y U V 6∶1∶1 胜点数','label ref cfg seq '+bd+' #wins',[r for r in tab30('bd')if r['label']in new and r['ref']in ('Current','567','Lean29')])
 page('逐QP','短窗实际计费点','码率为 kbit/s。记录真实封装比特和排除 SEI 后的计费位数，包含实验标识。','版本 配置 片名 起点 帧数 QP 计费位 文件位 码率 Y U V 核验帧','label cfg seq #start #frames #qp #bits #file_bits ~rate ~y ~u ~v #checked',[r for r in tab30('ctc')if r['label']in names+['Current']])
 page('时间','同批七程序实测','每点用七轮 CPU 时间中位数求比，再按点等权。','配置 版本 点数 对Current 对Lean29 对567 对Joint27 墙钟 最好点 最差点','cfg label #n %time %vsLean %vs567 %vs27 %wall %best %worst',tab30('time_summary'))
 page('时间明细','代表点与核号','分配置轮换。CPU 时间为进程用户态和内核态之和。','版本 配置 片名 起点 帧数 QP 核号 秒数 对Current 对Lean29 对567 对Joint27','label cfg seq #start #frames #qp #core ~seconds %time %vsLean %vs567 %vs27',tab30('time_points'))
 page('单位开销','单位额外时间与单位固定存储的收益','以 567 为 100%。删轮最低值小于 100% 代表本批点估计对某轮敏感。','版本 配置 CPU 时间效率 删轮最低 删轮最高 固定效率','label cfg %time %unit %minimum %maximum %unitB',[r for r in tab30('effect')if r['cfg']!='all'])
 page('跨内容复核','六个历史 BVI 片源的冻结后复核','按 Current 全文件比特归一，节省为正。胜点相对 Lean29。','实现 配置 流 片源 对Current 对567 对Lean29 对Joint27 胜点数','label cfg #n #clips ~total ~vs567 ~vsLean ~vs27 #wins',tab30('bvi_summary'))
 page('存储','常驻存储和访存','有效模型含共同基础表、映射与分派。新增读取按每个常规位相对 Lean29 的逻辑字节计。','版本 观测表 方向 写入 固定B 实体参数B 对齐B 新状态B 总状态B 新增读B','label #book #direction #gate #model #bank #pad #active #dynamic #read',tab30('layout'))
 page('分帧','按真实图像类型和先后位置拆分','按 Current 总文件计费位归一，节码为正，单位百分点。两个划分维度不能堆加。','版本 配置 区段 占比 局部节省 相对Current增量 相对Lean29增量 相对Joint27增量','label cfg segment %pct %local ~gain ~vsLean ~vs27',tab30('frame_summary'))
 page('条件投影','相反方向的作用是否宜一起表达','目标为训练二次近似，不代表实测节码。','已控制列 相关系数 H F 差值 和值 联合 两项保留率','#remove ~corr ~H ~F ~HminusF ~HplusF ~separate %fraction',tab30('cancellation'))
 page('写入规则','BVI 开发分区','有适应对 Lean29，无适应对 Lite28。原文件百分点，正数为节省。','版本 配置 适应 方案 掩码 整数 名义 首帧 后续 胜点','label cfg #feedback #version #mask ~increment ~nominal ~first ~later #wins',tab30('early_summary'))
 for k,w in [('flex','方向调制'),('qat','权值取整')]:
  page(w,'BVI 开发分区的增量','单位为原文件百分点，0 列以 Lite28 为参考，1 列以 Lean29 为参考。','版本 输入 位宽 观测表B 写入B 方向B 固定B LB0 RA0 LB1 RA1 LB胜点 RA胜点','name #banks #bit_depth #vectors #gate #variable #total ~gain0LB ~gain0RA ~gain1LB ~gain1RA #wins1LB #wins1RA',tab30(k+'_cards'))
 page('开发试跑','BVI 四点解码诊断','与新短窗计时分别统计。每程序每点预热一次、正式六次。','配置 版本 点数 对Current 对567 对Lean29 较快次数','cfg label #n %time %vs567 %vsLean #pair',tab30('pilot_roll'))
 page('定点验证','标量和两种紧凑求和','三个版本共核对 78,078,147 个常规事件。','编号 方案 核对数 算术载荷 概率摘要 观测绝对峰值 更新绝对峰值 适应绝对峰值 状态B','i label #n #payload digest #peakF #peakTemp #peakD #state',tab30('integer'))
 page('数值示例','Slim30 首幅图像第 115 号事件','从零起算。地址为 97、208、335、461，算术行 130。','维 X D H 表0 表1 表2 表3 和 方向 分项 新H 新D','#j #x #D #H #F0 #F1 #F2 #F3 #F #W #term #after #Dafter',tab30('lanes'))
 page('负例','错误标识拒绝','每版应在第一幅图像前拒绝旧身份和未知标识。','读者 来源 解码帧 退出值 原因','app source #frames #code reason',tab30('negative'))
 page('逐轮','含预热的全部计时','第 0 轮为预热，正式统计不使用。','配置 片名 QP 核号 轮次 顺位 程序 CPU秒 墙钟秒 程序秒 核验帧','cfg seq #qp #core #cycle #order label ~cpu ~wall ~secs #checked',tab30('times'))
 cc.save()
 with ZipFile(cc.F)as h:
  assert h.testzip()is None
  for f in h.namelist():
   if f.endswith('.xml'):ET.fromstring(h.read(f))
  for j,n in enumerate(sizes,1):
   x=ET.fromstring(h.read(f'xl/worksheets/sheet{j}.xml'));rr=x.findall('.//{*}row')[3:];assert len(rr)==n
   if j==1:
    for r,src in zip(rr,main):assert abs(float(r.findall('{*}c')[6].find('{*}v').text)*100-float(src['bd_611_pct']))<1.e-8
if __name__=='__main__':build()