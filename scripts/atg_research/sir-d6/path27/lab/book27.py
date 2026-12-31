from twentyseven import *
wk=work21;dist=pub21;srcdir=lab21;take=tab21;export=save21;tb=tb21
import style27 as cc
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



 names=['Joint27','Pair27','Twin27','Cell27','Wide26','Mid26','Slim26','Byte26','Path25','Side25','Entry25','Keep25','Joint24','Axis24','Band24','Fold24','Pulse23','Trim23','Small23','Mini23','Split21','Share21','A4','567']
 main=[v for v in tab27('bd_summary')if v['label']in names and v['ref']=='Current']
 main.sort(key=lambda q:(names.index(q['label']),['LB7','RAC','LBC','LBE'].index(q['scope'])))
 bd='%bd_y_pct %bd_u_pct %bd_v_pct %bd_611_pct'
 page('总览','固定编码路径的短窗 BD-rate','以重训练 Current 为参考，负数为节省。LB 七片 32 帧，RA 四片 C 33 帧。','实现 范围 片数 Y U V 6∶1∶1 改善片数 达3%片数','label scope #clips '+bd+' #wins #target3',main)
 page('耗时','同批七程序原生计时','独立同核轮换，剔除预热后按点取中位数。范围为删除一轮后与 Wide26 的比值。','配置 实现 点数 对Current 对Wide26 对567 最慢点 较快配对数 下界 上界','cfg label #n %time %vs26 %vs567 %worst #wins %low %high',tab27('time_summary'))
 page('单位收益','以实验 567 为基准','按超出 Current 的时间和有效固定存储分别计算，单位存储为 B。','配置 实现 节省 解码时间 总固定 单位时间收益 单位存储收益 追平时间 追平存储','cfg label %gain %time #rom %unitTime %unitROM %goalTime ~goalROM',tab27('unit'))
 page('直接比较','新方案与已有曲线比较','每行均重新进行四点积分。负数表示相对所列参考更优。','候选 参考 范围 片数 Y U V 6∶1∶1 改善片数','label ref scope #clips '+bd+' #wins',[r for r in tab27('bd_summary')if r['label']in names[:4]and r['scope']in ('LB7','RAC')])
 page('逐片','逐片 BD-rate','按四个 QP 直接比较。','配置 序列 候选 参考 Y U V 6∶1∶1','cfg seq label ref '+bd,[r for r in tab27('bd')if r['label']in names[:4]and r['ref']in ('Current','567','Wide26')])
 page('实际码率','计费比特和 PSNR','保留实验信令，剔除 SEI。未改变编码决策。','配置 片名 QP 起始 帧数 方案 比特 kbps Y U V 校验帧数','cfg seq #qp #start #frames label #bits ~rate ~y ~u ~v #checked',tab27('ctc'))
 page('逐点替换','完整四点曲线上只替换一个 QP','对照为 Current。不同 QP 的结果不能相加。','配置 序列 候选 QP Y U V 6∶1∶1','cfg seq label #qp '+bd,[u for u in tab27('qp')if u['label']in names[:4]and u['ref']=='Current'])
 page('六点计时','原生解码时间明细','不含预热，每个程序在每个顺序分别出现一次。','配置 序列 QP 帧数 起始 核 实现 CPU秒 对Current 对567 对Wide26 峰值KiB','cfg seq #qp #frames #start #core label ~seconds %time %vs567 %vs26 #peak',tab27('time_points'))
 page('资源对照','模型与读写区域','单位 B。cells 包括地址、记录、分支控制和读出表。','版本 信令 码本数 读出位数 读写区域B 主包B 有效总B 摘要','name code #K #bits #cells #bank #fixed digest',tab27('cards'))
 page('软件布局','原生解码器程序段','单位 B。当前统计的 196 B 赔率表只出现一次。','版本 整个文件 指令段 只读段 BSS 程序指纹','label #size #code #rodata #bss program',tab27('sections'))
 page('可恢复性','逐地址还原检查','所有 1,424 个地址、16 个通道、两个写回分支都要与训练结果一致。','版本 地址数 行数 左窗 右窗 读出数 写回对数 一致 指纹','label #contexts #rows #left #right #read #writes equal hash',tab27('agreement'))
 page('存储明细','固定与动态的不同口径','单位 B。完整软件对象含对齐、工作区和参数，不能再和总参数相加。567 仅给出固定总量。','版本 基础 其它权值 刻度 边界 路径 专用符号 固定总量 计数 其它历史 上边界 对象','label #base #weights #cal #border #selector #signs #fixed #counters #other_history #upper #object_extra',tab27('memory'))
 page('稳定性','各删一片的敏感性','只作稳定性诊断。片数较少，不能解释为独立置信区间。','候选 参考 配置 片数 改善片数 均值 最佳 最差 删片最小 删片最大','label ref cfg #n #wins %mean %best %worst %low %high',[u for u in tab27('stability')if u['ref']in ('Current','567','Joint24')])
 page('图像码量','图像位置和图像类型','相对 Wide26 新增同 QP 节省，Current 比特归一，单位为百分点。两个分组互有重叠。','候选 配置 首帧 第二帧 前两帧 后续 帧内 其它图像 头部 整流','label cfg ~first ~second ~start2 ~later ~intra ~other ~headers ~file',tab27('frame_summary'))
 page('分支覆盖','按编码事件计数','仅零结束是指真值为一时还有后续幅值判断的事件。','分区 配置 流数 全部事件 活动事件 实际写回 单分支写回 占写回比例','part cfg #count #n #active #writes #single %portion',tab27('coverage'))
 page('传播距离','截断在之前的24次主写回','每一列为导数平方加权的敏感度份额。相同编号与相同任务有重叠。','分区 配置 样本数 最近1次 2至3 4至7 8至15 16至24 同一参数 同一任务 同一上下文','part cfg #samples %p0 %p1 %p2 %p3 %p4 %slot %task %context',tab27('lag'))
 page('状态干预','按语法终点拆分写回','相对 Joint24 的整数载荷与名义代价损失，百分点。','方式 配置 流数 片源 载荷 名义 首帧 其它 裁剪频率','mode cfg #n #clips ~payload ~nominal ~first ~later ~clipped',tab27('factor_summary'))
 page('误差交叉','不同编号的干扰','两列二次代价使用相同目标抽样。比值超过1表示同向累积占优。','分区 实验 独立代价 联合代价 比值 线性项','part variant ~separate ~whole ~ratio ~linear',tab27('coherence'))
 for key,label in [('trial','共享方式'),('refine','读出位数'),('correct','自由参数'),('tune','强校正'),('trust','受限改动'),('reduced','联合方程')]:
  page(label,'BVI-DVC 开发集整数重放','单位为原文件百分点。正数为损失。bytes 为诊断口径局部参数量，0 表示未约束。','编号 方式 码本数 局部B 变体 配置 流数 片源 载荷 名义 首帧 其后','model method #K #bytes desc cfg #n #clips ~payload ~nominal ~first ~later',tab27(key+'_summary'))
 page('输入和写回','相同开发流独立与联合比较','均为相对 Joint24 的载荷差。交叉等于联合损失减两项独立损失。','输入 写回 配置 码本数 输入损失 写回损失 联合损失 交叉','method desc cfg #K ~left ~right ~payload ~cross',tab27('compose'))
 page('历史复核','留出片源复核','正数为相对各参考的同条件节省，以 Current 文件比特为分母，片源等权。','方案 配置 流数 片源 总节省 相对567 相对Joint24 相对Wide26','label cfg #n #clips ~total ~vs567 ~vs24 ~vs26',tab27('bvi_summary'))
 page('整数实例','Cell27 · 开发流030','第474321个事件，从零起算，当前真值为1。','通道 读出选择 方向 移位 码号 零偏置 零门 一偏置 一门 旧值 更新目标 新值','lane #selector #read #shift #symbol #b0 #a0 #b1 #a1 #start #target #finish',tab27('example'))
 page('完整性','44 个窗口及逐帧重建','只列本轮新增版本。校验流包含模型标识。','配置 序列 QP 版本 帧数 核验帧数 码流SHA256 程序SHA256','cfg seq #qp label #frames #checked stream decoder',[u for u in tab27('ctc')if u['label']in names[:4]])
 page('计时原始值','336 条轮换','第 0 轮是预热。','配置 序列 QP 程序 轮次 顺位 核 CPU秒 墙钟秒 峰值KiB 校验帧','cfg seq #qp label #cycle #order #core ~cpu ~wall #kib #checked',tab27('times'))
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