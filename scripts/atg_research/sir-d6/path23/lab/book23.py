from twentythree import *
wk=work21;dist=pub21;srcdir=lab21;take=tab21;export=save21;tb=tb21
import style23 as cc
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


 names=['Pulse23','Trim23','Small23','Mini23','Split21','Share21','Thin21','Wave18','A4','567']
 main=[v for v in tab23('bd_summary')if v['label']in names and v['ref']=='Current']
 main.sort(key=lambda q:(names.index(q['label']),['LB7','RAC','LBC','LBE'].index(q['scope'])))
 bd='%bd_y_pct %bd_u_pct %bd_v_pct %bd_611_pct'
 page('总览','短窗四点 BD-rate','以重训练 Current 为基线，负数表示节省。各序列等权，LB 七片，RA 四片 C。','实现 范围 片数 Y U V 6∶1∶1 改善片数 达3%片数','label scope #clips '+bd+' #wins #target3',main)
 page('六点耗时','原生解码时间','按点取 CPU 中位数再等权。七程序平衡轮换。后两列是相对 Fuse22 删去任一轮的范围。','配置 实现 点数 对Current 对Fuse22 对567 最坏点 较快配对数 下界 上界','cfg label #n %time %vs22 %vs567 %worst #wins %low %high',tab23('time_summary'))
 page('资源效率','与同批 567 的单位收益比较','收益取正，存储单位为 B。单位时间按超出 Current 的部分。','配置 实现 编码收益 解码时间 固定模型 单位额外时间 单位存储 追平时间 追平存储','cfg label %gain %time #rom %unitTime %unitROM %goalTime ~goalROM',tab23('unit'))
 page('存储','固定与动态资源','单位 B。对象含一部分固定和动态结构。567 只列总体固定基准，未分项列出的字段用 0 占位。','实现 基础表 其它权值 刻度 边界 路径 基础分组 固定总计 路径计数 其它历史 上边界 主对象','label #base #weights #cal #border #selector #signs #fixed #counters #other_history #upper #object_extra',tab23('memory'))
 page('曲线直比','与现有版本直接计价','按相同重建曲线积分，正数为新增码量。','版本 参考 范围 片数 Y U V 6∶1∶1 改善片数','label ref scope #clips '+bd+' #wins',[v for v in tab23('bd_summary')if v['label']in names[:4]and v['scope']in ('LB7','RAC')])
 page('逐片','逐片四点 BD-rate','各候选直接对 Current、567、Split21 计算。','配置 片名 实现 参考 Y U V 6∶1∶1','cfg seq label ref '+bd,[v for v in tab23('bd')if v['label']in names[:4]and v['ref']in ['Current','567','Split21']])
 page('码率','实际码量和重建质量','剔除 SEI，保留标识增量。固定重建。','配置 片名 QP 起始 帧数 实现 比特 kbps Y U V 校验帧数','cfg seq #qp #start #frames label #bits ~rate ~y ~u ~v #checked',tab23('ctc'))
 page('单点替换','在完整曲线上仅替换一个 QP','直接相对 Current。四个结果不可相加。','配置 序列 QP 实现 Y U V 6∶1∶1','cfg seq #qp label '+bd,[v for v in tab23('qp')if v['label']in names[:4]and v['ref']=='Current'])
 page('分段','相对 Split21 新增的节码贡献','按实际计费字节，单位百分点。首尾按编码顺序。正数更好。','版本 配置 首帧 第二帧 前两帧 其它帧 帧内图像 其它图像 头部 整流','label cfg ~first ~second ~start2 ~later ~intra ~other ~headers ~file',tab23('frame_summary'))
 page('逐点时间','六点解码','每点七轮中位数，已剔除预热。','配置 序列 QP 起始 帧数 核 实现 CPU秒 对Current 对Fuse22 对567 峰值KiB','cfg seq #qp #start #frames #core label ~seconds %time %vs22 %vs567 #peak',tab23('time_points'))
 page('状态分配','同一方向的记忆选择','每个位置分配一个输入和一种遗忘率。上界为连续局部判据。','宽度 槽号 任务 快位置 慢位置 非零数 最大缩放 稳定性上界',' #width #slot #task #fast #slow #nz #gain ~stability',tab23('bounds'))
 page('算例','BVI 流 30 的第 17 个反馈事件','同一个缩放输入既形成概率也写回状态，整数执行。','通道 输入编号 值 缩放 原点 参与值 历史 读出权重 保留整数 新状态 总分 输出行 真值',' #lane #coord #value #gain #prior #input #state #weight #decay #after #inner #row #y',tab23('example'))
 page('反馈消融','开发集重新进入自身反馈','相对 Split21 新增节省，单位百分点。按原文件比特归一。','阶段 实现 配置 点数 片源 名义费用 首帧 后续 带符号整数节省','stage tag cfg #n #clips ~cost ~first ~later ~payload',tab23('effects'))
 page('基础表交叉','完整路径重放','0、10、18 对应 325、266、168 张表。same 指相对该规模上的原末级。','结构 表方案 配置 固定B 反馈对象B 名义 整数 同表整数','tag base cfg #fixed #adapt ~cost ~payload ~same',tab23('cross_summary'))
 page('历史验证','BVI 复核流','六片源 35 条历史流，实际文件节省百分比。没有在复核流上拟合。','实现 配置 点数 片源 对Current 对567 对Split21 对A4','label cfg #n #clips %total %vs567 %vs21 %vsA4',tab23('bvi_summary'))
 page('删片','稳定性','逐次排除一个片源后，重新计算四点均值。','实现 基线 配置 片源 均值 最好 最差 删片最低 删片最高','label ref cfg #clips %avg %best %worst %low %high',[v for v in tab23('stability')if v['ref']in ['Current','Split21']])
 page('模型','冻结身份','原型统一绑定对应标识，运行时无配置选择。','版本 标识 基础表数 反馈位置 模型B 主体SHA256 末级SHA256 条件SHA256','name code #tables #width #fixed sha feedback syntax',tab23('cards'))
 page('原始计时','336 条核验记录','每点第 0 轮为预热，另外七轮用于统计。','配置 片名 QP 版本 轮次 位置 核 CPU秒 墙钟秒 峰值KiB 核验帧数','cfg seq #qp label #cycle #order #core ~cpu ~wall #kib #checked',tab23('times'))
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