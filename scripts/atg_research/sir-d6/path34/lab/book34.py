from out34 import *
import style34 as cc
from xml.etree import ElementTree as ET
from zipfile import ZipFile
def build():
 cc.F=pub34/'SIR-D6-34.xlsx';cc.sheets.clear();sizes=[]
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



 main=[v for v in read34('bd_summary')if v['ref']=='Current']
 bd='%bd_y_pct %bd_u_pct %bd_v_pct %bd_611_pct'
 page('短窗总览','末非零位置和相对坐标  ·  固定决策短窗','相对重训练 Current。负值为节省。精简 Slim30 为技术起点，Refit34 为同日程原地址对照。','实现 范围 片数 Y U V 6∶1∶1 改善片数','label scope #clips '+bd+' #wins',main)
 page('直接增量','技术对照的直接积分','负值为相对指定参考的进一步节码。结果来自同一批短窗。','实现 参考 范围 片数 Y U V 6∶1∶1 改善片数','label ref scope #clips '+bd+' #wins',[v for v in read34('bd_summary')if v['ref']!='Current'])
 page('解码效率','时间与固定模型效率  ·  各自对照 567','单位额外解码时间收益与单位固定字节收益分列。100% 为持平。','实现 配置 节省 CPU 固定B 时间效率 删轮最低 删轮最高 存储效率 持平时间 持平B','label cfg %gain %time #rom %unitTime %lo %hi %unitROM %maxTime ~maxROM',read34('unit'))
 page('计时','同核交替  ·  每点预热一次再轮换六轮','按点 CPU 秒中位数求比。删轮上下界为对精简 Slim30。','配置 实现 点数 对Current 对567 对Slim30 对Refit34 删轮最低 删轮最高 最差点 更快轮','cfg label #n %time %vs567 %vsSlim %vsRefit %lo %hi %worst #wins',read34('time_summary'))
 page('六点','六个解码点  ·  Class C','均为实测。核心 2 为 LB，核心 6 为 RA。','实现 配置 片名 QP 起点 帧数 核号 CPU秒 对Current 对567 对Slim30 对Refit34 胜轮','label cfg seq #qp #start #frames #core ~seconds %time %vs567 %vsSlim %vsRefit #wins',read34('time_points'))
 page('BVI复核','35 条 BVI 历史流  ·  文件节省','先按片内平均再按片源等权。正数为节省，分母用 Current 整流文件大小。','版本 配置 片源 流数 对Current 对567 对Slim30 对Refit34 胜点 平点 留片最低 留片最高','label cfg #clips #points %vsCurrent %vs567 %vsSlim30 %vsRefit34 #wins #ties %dropLow %dropHigh',read34('net_check'))
 page('开发对照','九种地址  ·  整数载荷','p0 浮点调整后量化，p1 再做量化感知训练。正数为节省的原文件百分点。','方案 配置 流数 对Slim30 对同轮 名义费用 首帧 显著性 幅值 其余 胜点','label cfg #n %payload %vsControl %cost %first %sig %gt %remaining #wins',read34('orbit_total'))
 page('条件检验','消除原位置两项均值  ·  开发集','控制旧地址后预测剩余对数几率。覆盖仅指一个原地址对应多个新位置。','收缩 配置 阶段 二次估计 覆盖','#ridge cfg stage %gain %coverage',read34('contrast'))
 page('通道实例','BVI 30 的第 115 号事件  ·  逐通道','零基索引。F 为四个有符号权值之和乘 64。','版本 通道 地址0 地址1 地址2 地址3 压紧0 压紧1 压紧2 压紧3 权0 权1 权2 权3 F','label #lane #old0 #old1 #old2 #old3 #packed0 #packed1 #packed2 #packed3 #w0 #w1 #w2 #w3 #F',read34('example'))
 page('逐片','逐序列直接比较  ·  四个 QP','Y、U、V 由参考曲线与候选曲线直接计算。','实验 参考 配置 片名 Y U V 6∶1∶1','label ref cfg seq '+bd,read34('bd'))
 page('逐点差','同一 QP 实际码率变化','负数为节省。当前页直接按对应对照码量求比。','实验 参考 配置 片名 QP 差值比特 计费码率 算术载荷 整流','label ref cfg seq #qp #bits %rate %payload %whole',read34('matched'))
 page('单点替换','一次只替换一个 QP 的 RD 元组','每项独立积分，不能相加。','实验 参考 配置 片名 QP Y U V 6∶1∶1','label ref cfg seq #qp '+bd,read34('qp'))
 page('全部源点','短窗的原始曲线  ·  已验重建','A4、Joint27 复用同条件历史结果。PSNR 来自相同重建。','版本 配置 片名 起点 帧数 QP 载荷 计费位 kbps Y U V 校验帧','label cfg seq #start #frames #qp #payload #bits ~rate ~y ~u ~v #checked',read34('ctc')+read34('historical'))
 page('计时原始值','完整记录  ·  含预热','轮号 0 仅预热。','配置 片名 QP 核号 轮次 顺位 程序 CPU秒 墙钟秒 程序秒 重建帧','cfg seq #qp #core #cycle #order label ~cpu ~wall ~secs #checked',read34('timing'))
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