from portable33 import *
import style33 as cc
from xml.etree import ElementTree as ET
from zipfile import ZipFile
def build():
 cc.F=pub33/'SIR-D6-33.xlsx';cc.sheets.clear();sizes=[]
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



 main=[v for v in tab33('bd_summary')if v['ref']=='Current']
 bd='%bd_y_pct %bd_u_pct %bd_v_pct %bd_611_pct'
 page('短窗收益','D6-30 三版等价简化  ·  旧流直接积分','参考为重训练 Current。负值为节省。原版与 Small 共用曲线，短窗不代表正式全帧。','版本 范围 片数 Y U V 6∶1∶1 改善片数','label scope #clips '+bd+' #wins',main)
 page('解码效率','增加的 CPU 时间与固定存储','以同配置 567 为 100%。时间效率和存储效率越高越好。删除一轮的最小和最大值为敏感性分析。','配置 版本 节省 CPU 固定B 时间效率 删轮最低 删轮最高 存储效率 持平CPU 持平B','cfg label %gain %time #rom %unitTime %lo %hi %unitROM %goalTime ~goalROM',tab33('unit'))
 page('计时汇总','同核、位置平衡的八轮解码','对原版指相同模型的原实现，越低越快。更快点数按中位数比较，更快轮数按同一轮号比较。','配置 版本 点数 对Current 对原版 对567 删轮最低 删轮最高 最差点 更快点 更快轮 墙钟','cfg label #n %time %vsOld %vs567 %oldLo %oldHi %worst #better #wins %wall',tab33('time_summary'))
 page('资源','有效固定模型与软件布局','单位 B。缓存增加计入子流，以前的控制数据照计。逻辑读取只统计变化的观测字，不含公共表。','版本 观测 映射 固定合计 文件参数 对象 对齐 状态 含原扩展 刷新读取 其他位 系数位','label #vectors #remap #fixed #bookBytes #objectBytes #padding #state #allState #perNode #nonCoeffBytes #coeffBytes',tab33('layout'),1)
 page('读表复用','BVI 开发流  ·  诊断版的实际命中','旧版与新版同时读取，逐位核对。读取节省是观测表逻辑字节变化。','版本 流 配置 QP 刷新 系数位 其他位 复用次数 零次使用 原字节 新字节 复用率 节省','label #i cfg #qp #refresh #coeff #nonCoeff #hits #empty #oldBytes #newBytes %reuse %saving',tab33('audit'))
 page('六点计时','每点八轮中位数','最右两列分别为相对 Current 的墙钟和程序时间。','版本 配置 片名 QP 起点 帧数 CPU秒 对Current 对567 对原版 胜轮 墙钟比 程序比','label cfg seq #qp #start #frames ~seconds %time %vs567 %vsOld #wins %wall %application',tab33('time_points'))
 page('对照收益','逐片四点曲线','相同曲线相对 Current 和原始 567 直接积分。','版本 参考 配置 片名 Y U V 6∶1∶1','label ref cfg seq '+bd,tab33('bd'))
 page('逐点贡献','在参考曲线中仅替换一个 QP','每行是一次完整积分。不能简单相加，不代表单点码率差。','版本 参考 配置 片名 QP Y U V 6∶1∶1','label ref cfg seq #qp '+bd,tab33('qp'))
 page('源点','原版冻结码流和分量 PSNR','编码决策固定。新实现复用原流，每个原生应用逐帧验哈希。','版本 配置 片名 起点 帧数 QP 总比特 kbps Y U V 帧次','label cfg seq #start #frames #qp #bits ~rate ~y ~u ~v #checked',tab33('source'))
 page('逐轮','包括预热的全部解码记录','第 0 轮为预热，不计入汇总。','配置 片名 QP 核号 轮次 顺位 程序 CPU秒 墙钟秒 程序秒 核验帧','cfg seq #qp #core #cycle #order label ~cpu ~wall ~secs #checked',tab33('timing'))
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