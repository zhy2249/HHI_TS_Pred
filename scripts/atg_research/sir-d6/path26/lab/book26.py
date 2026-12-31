from twentysix import *
wk=work21;dist=pub21;srcdir=lab21;take=tab21;export=save21;tb=tb21
import style26 as cc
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



 names=['Wide26','Mid26','Slim26','Byte26','Path25','Side25','Entry25','Keep25','Joint24','Axis24','Band24','Fold24','Pulse23','Trim23','Small23','Mini23','Split21','Share21','A4','567']
 main=[v for v in tab26('bd_summary')if v['label']in names and v['ref']=='Current']
 main.sort(key=lambda q:(names.index(q['label']),['LB7','RAC','LBC','LBE'].index(q['scope'])))
 bd='%bd_y_pct %bd_u_pct %bd_v_pct %bd_611_pct'
 page('总览','固定编码路径的短窗 BD-rate','以重训练 Current 为参考，负数为节省。LB 七片 32 帧，RA 四片 C 33 帧。','实现 范围 片数 Y U V 6∶1∶1 改善片数 达3%片数','label scope #clips '+bd+' #wins #target3',main)
 page('耗时','同批七程序原生计时','Joint24 使用 R2。独立同核轮换，剔除预热后按点取中位数。范围为删除一轮后与 Joint24 的比值。','配置 实现 点数 对Current 对Joint24 对567 最慢点 较快配对数 下界 上界','cfg label #n %time %vs24 %vs567 %worst #wins %low %high',tab26('time_summary'))
 page('单位收益','以实验 567 为基准','按超出 Current 的时间和有效固定存储分别计算，单位存储为 B。','配置 实现 节省 解码时间 总固定 单位时间收益 单位存储收益 追平时间 追平存储','cfg label %gain %time #rom %unitTime %unitROM %goalTime ~goalROM',tab26('unit'))
 page('直接比较','新方案与已有曲线比较','每行均重新进行四点积分。负数表示相对所列参考更优。','候选 参考 范围 片数 Y U V 6∶1∶1 改善片数','label ref scope #clips '+bd+' #wins',[r for r in tab26('bd_summary')if r['label']in names[:4]and r['scope']in ('LB7','RAC')])
 page('逐片','逐片 BD-rate','按四个 QP 直接比较。','配置 序列 候选 参考 Y U V 6∶1∶1','cfg seq label ref '+bd,[r for r in tab26('bd')if r['label']in names[:4]and r['ref']in ('Current','567','Joint24')])
 page('实际码率','计费比特和 PSNR','保留实验信令，剔除 SEI。未改变编码决策。','配置 片名 QP 起始 帧数 方案 比特 kbps Y U V 校验帧数','cfg seq #qp #start #frames label #bits ~rate ~y ~u ~v #checked',tab26('ctc'))
 page('逐点替换','完整四点曲线上只替换一个 QP','对照为 Current。不同 QP 的结果不能相加。','配置 序列 候选 QP Y U V 6∶1∶1','cfg seq label #qp '+bd,[u for u in tab26('qp')if u['label']in names[:4]and u['ref']=='Current'])
 page('六点计时','原生解码时间明细','不含预热，每个程序在每个顺序分别出现一次。','配置 序列 QP 帧数 起始 核 实现 CPU秒 对Current 对567 对Joint24 峰值KiB','cfg seq #qp #frames #start #core label ~seconds %time %vs567 %vs24 #peak',tab26('time_points'))
 page('资源对照','模型与索引窗口','单位 B。两窗口在字典中间重叠，共用行的存储只计一次。','版本 信令 向量数 左窗 右窗 重合 最小和 最大和 输入字节 主包字节 总固定字节 摘要','name code #rows #left #right #common #minimum #maximum #input #bank #fixed digest',tab26('cards'))
 page('软件布局','实际程序段大小','Joint24 使用 R2 时间参考。−1 表示当前表未核算。','版本 整个文件 指令段 只读段 BSS 赔率表 旧赔率表 指纹','label #size #code #rodata #bss #new_odds #old_odds program',tab26('sections'))
 page('存储明细','固定与动态的不同口径','单位 B。完整软件对象含对齐、工作区和参数，不能再和总参数相加。567 仅给出固定总量。','版本 基础 其它权值 刻度 边界 路径 专用符号 固定总量 计数 其它历史 上边界 对象','label #base #weights #cal #border #selector #signs #fixed #counters #other_history #upper #object_extra',tab26('memory'))
 page('稳定性','各删一片的敏感性','只作稳定性诊断。片数较少，不能解释为独立置信区间。','候选 参考 配置 片数 改善片数 均值 最佳 最差 删片最小 删片最大','label ref cfg #n #wins %mean %best %worst %low %high',[u for u in tab26('stability')if u['ref']in ('Current','567','Joint24')])
 page('图像码量','图像位置和图像类型','相对 Joint24 新增同 QP 节省，Current 比特归一，单位为百分点。两个分组互有重叠。','候选 配置 首帧 第二帧 前两帧 后续 帧内 其它图像 头部 整流','label cfg ~first ~second ~start2 ~later ~intra ~other ~headers ~file',tab26('frame_summary'))
 page('维度压缩','局部曲率代价','数值为预测器近似损失百分点。全局投影与语法类别投影分开。','层 宽度 方式 全局LB 全局RA 分组LB 分组RA 衰减不封闭度','layer #n kind ~globalL ~globalR ~conditionalL ~conditionalR ~leak',tab26('merges'))
 page('历史与读出','完整开发流的低秩对照','正值为损失百分点。style 0 保留历史，1 协同投影历史，2 以输入为中心，4 和 5 同时改末级读入。','编号 通道数 方法 分组 style 配置 载荷损失 名义代价 首帧 其余','model #width kind groups style cfg ~payload ~cost ~first ~rest',tab26('sweep_summary'))
 page('精度','不同位数的完整重放','掩码 1 为历史，2 为输入与历史之和，4 为主方向。正值为损失百分点。','位数 掩码 配置 流数 片源 载荷损失 名义代价 首帧 其余','bits mode cfg #n #clips ~payload ~cost ~first ~rest',tab26('fixed_summary'))
 page('字典拟合','四位码的共享整数值','这里先按普通 8 位或 9 位索引计，最终窗口结构见资源对照。','编号 向量数 初始表 带偏移 原布局B 改动次数 唯一行 训练代理 整数值','id #rows init offset #bytes #edits #unique ~loss alphabet',tab26('palette'))
 page('字典开发','四位查表的实际重放','相对 Joint24 的整数净荷损失百分点，正值更差。','编号 配置 流数 片源 载荷损失 名义代价 首帧 其余','model cfg #n #clips ~payload ~cost ~first ~rest',tab26('pal_roll'))
 page('范围检查','字节累加的有符号恢复','允许范围为 −128 到 127。可达数按每个字段独立任选地址计算。','版本 语法类 通道 最小和 最大和 跨度 可达数','label kind #channel #low #high #span #actual',tab26('ranges'))
 page('历史复核','BVI-DVC 留出片源','按片源等权。正数更优，单位为 Current 文件百分点。未做 BD-rate 积分。','版本 配置 流数 片源 总节省 相对567 相对Joint24 整数净荷 名义费用 优于Joint24流数','label cfg #n #clips ~total ~vs567 ~vs24 ~payload ~fee #wins',tab26('bvi_summary'))
 page('整数实例','BVI 开发流 030 的第 23 号事件','Wide26 逐字段复算。前六项基址为 0，后六项为 128。','事件 字段 地址 键 低字节 实际行 通道 值 累加','event #field #address #key #byte #row #channel #value #total',tab26('example'))
 page('完整性','44 个窗口及逐帧重建','只列本轮新增版本。校验流包含模型标识。','配置 序列 QP 版本 帧数 核验帧数 码流SHA256 程序SHA256','cfg seq #qp label #frames #checked stream decoder',[u for u in tab26('ctc')if u['label']in names[:4]])
 page('计时原始值','336 条轮换','第 0 轮是预热。','配置 序列 QP 程序 轮次 顺位 核 CPU秒 墙钟秒 峰值KiB 校验帧','cfg seq #qp label #cycle #order #core ~cpu ~wall #kib #checked',tab26('times'))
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