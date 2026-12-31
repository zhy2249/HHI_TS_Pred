from twentynine import *
wk=work21;dist=pub21;srcdir=lab21;take=tab21;export=save21;tb=tb21
import style28 as cc
from xml.etree import ElementTree as ET
from zipfile import ZipFile
def build():
 cc.F=pub29/'SIR-D6-29.xlsx';cc.sheets.clear();sizes=[]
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



 names=['Lean29','Core29','Duo29','Lite28','Joint27','A4','567']
 main=[v for v in tab29('bd_summary')if v['label']in names and v['ref']=='Current']
 main.sort(key=lambda q:(names.index(q['label']),['LB7','RAC','LBC','LBE'].index(q['scope'])))
 bd='%bd_y_pct %bd_u_pct %bd_v_pct %bd_611_pct'
 new=names[:3]
 page('总览','固定编码路径的短窗 BD-rate','以重训练 Current 为参考，负数为节省。LB 七片 32 帧，RA 四片 C 33 帧。','实现 范围 片数 Y U V 6∶1∶1 改善片数 达3%片数','label scope #clips '+bd+' #wins #target3',main)
 page('拟合敏感性','更换反馈训练片源','只重训 Lean29 的反馈增益。25 条既有开发流，额外节省为正，单位为 Current 文件百分点。','分组 配置 片源 流数 额外节省 相对Full 平均绝对差 最小差 最大差 保留率 正收益流 改变权值数','name cfg #clips #streams ~absolute ~vsFull ~meanDiff ~minDiff ~maxDiff %per #positive #modified',tab29('sensitivity'))
 page('训练分组','按来源划分','A 与 B 的片源无交集。OnlyLB、OnlyRA 匹配片名及 QP。增益计算只用开发集。','分组 片源 流数 训练轮数 更新批次 LB常规位 RA常规位 每轮次数','name #clips #streams #epochs #updates #LB #RA #repeat',tab29('split_plan'))
 page('分片敏感性','不同片源对权值的影响','相对 Lite28 的增量以原始文件百分点计，Full 为同一批 77 条训练流。','分组 配置 片名 流数 额外节省 相对Full 保留率','name cfg seq #n ~gain ~delta %keep',tab29('source_effect'))
 page('样本分布','原训练集的常规位数量','占比为实际常规位数，不能替代各片对更新的权重。','配置 排名 片源 流数 常规位数 占比 累计占比','cfg #rank seq #n #regular %share %cumulative',tab29('source_counts'))
 page('直接比较','对同窗其他参考直接积分','6∶1∶1 为三项 BD-rate 加权平均。负数表示节省。','版本 参考 样本 片数 Y U V 6∶1∶1 胜片数','label ref scope #clips '+bd+' #wins',[r for r in tab29('bd_summary')if r['label']in new and r['ref']in names+['Current']])
 page('逐片','实测四点短窗','固定编码决策，分量沿用相同重建的参考点。','版本 参考 配置 片名 Y U V 6∶1∶1 胜点数','label ref cfg seq '+bd+' #wins',[r for r in tab29('bd')if r['label']in new and r['ref']in ('Current','567','Lite28')])
 page('逐QP','短窗实际计费点','码率为 kbit/s。记录真实封装比特和排除 SEI 后的计费位数，包含实验标识。','版本 配置 片名 起点 帧数 QP 计费位 文件位 码率 Y U V 核验帧','label cfg seq #start #frames #qp #bits #file_bits ~rate ~y ~u ~v #checked',[r for r in tab29('ctc')if r['label']in names+['Current']])
 page('时间','同批七程序实测','每点用七轮 CPU 时间中位数求比，再按点等权。','配置 版本 点数 对Current 对Lite28 对567 对Joint27 墙钟 最好点 最差点','cfg label #n %time %vsLite %vs567 %vs27 %wall %best %worst',tab29('time_summary'))
 page('时间明细','代表点与核号','分配置轮换。CPU 时间为进程用户态和内核态之和。','版本 配置 片名 起点 帧数 QP 核号 秒数 对Current 对Lite28 对567 对Joint27','label cfg seq #start #frames #qp #core ~seconds %time %vsLite %vs567 %vs27',tab29('time_points'))
 page('单位开销','单位额外时间与单位固定存储的收益','以 567 为 100%。删轮最低值小于 100% 代表本批点估计对某轮敏感。','版本 配置 CPU 时间效率 删轮最低 删轮最高 固定效率','label cfg %time %unit %minimum %maximum %unitB',[r for r in tab29('effect')if r['cfg']!='all'])
 page('存储','固定和动态存储','单位 B。共享原有模型包括固定赔率常量。新增子流状态包含 Lite28 的 16 B。','版本 模型 共享原有 逻辑参数 实体对象 对齐 分组索引 新增子流 总状态 方向数','label #model #previous #params #bank #pad #selector #active #dynamic #terms',tab29('layout'))
 page('跨内容复核','六个历史 BVI 片源的冻结后复核','按 Current 全文件比特归一，节省为正。胜点相对 Lite28。','实现 配置 流 片源 对Current 对567 对Lite28 对Joint27 胜点数','label cfg #n #clips ~total ~vs567 ~vsLite ~vs27 #wins',tab29('bvi_summary'))
 page('语法差距','Lite28 相对 Joint24 的名义损失','开发流按原文件比特归一，正差表示 Lite28 支付更多。','语法号 语法 配置 片源 事件数均值 计费份额 Lite28 Joint24 差距 首帧','g syntax cfg #clips ~count ~fee ~active ~teacher ~gap ~first',[z for z in tab29('role') if z['part']=='select'])
 page('单项条件','单独给定一个条件后的作用','BVI 开发流。以原文件百分点计算。最强项按开发结果列出。','配置 编号 条件 多省 最强项 语法 最大贡献 系数贡献','cfg #id field ~net #top syntax ~peak ~coef',tab29('conditional'))
 page('路径与反馈','旧模型可见信息的诊断','A 为当前可见量，其他字母定义见报告第三节。仅用于定位能力差异。','组合 配置 流 胜点数 整数 名义 首帧 其后 教师拟合','code cfg #n #wins ~net ~gross ~first ~later ~recover',tab29('front_summary'))
 page('编码端选择','逐帧传递修正','轴 0 为截距、1 为斜率。分组 0 至 4 对应全帧、语法族、任务、槽、上下文。单位为原文件百分点。','轴 分组 配置 流 名义最优 载荷节省 传参费用 净收益 按字节收费','axis mode cfg #n ~ideal ~gross ~charged ~net ~padded',tab29('summary'))
 page('参数簿','隐式分类和显式聚类对照','每套 160 个增量，隐式从帧类型等确定，显式传索引。','分类 机制 轴 套数 正则 配置 流 估计项 净收益 按字节收费','method policy #axis #K ~penalty cfg #n ~ideal ~net ~padded',tab29('book_summary'))
 for key,title,note in [('coupled','联合优化','P0 到 P3 为递推读出、基础表、当步联合、完整联合。'),('pace','反馈训练','R0 完整，R1 当前，R2 历史，R3 停止反馈梯度。')]:
  page(title,'相对 Lite28 的额外节省',note+'单位是原文件百分点，正值表示节省。','版本 配置 流数 胜点数 连续 名义 整数 首帧 其后','name cfg #n #wins ~continuous ~nominal ~net ~first ~'+('following'if key=='coupled'else 'later'),tab29(key+'_summary'))
 page('取整消融','权值提前合并','V160 为 Lean29，V161 为 Core29，V261 为 Duo29。均采用定点读出。','变体 配置 流数 胜点数 整数增量 名义增量 首帧 最小 最大','name cfg #n #wins ~net ~nominal ~first ~least ~most',tab29('merge_summary'))
 page('示例','Lean29 显著性读出','输入为第 30 号开发流，首幅图像的第 121 号事件，索引从 0 开始。','维 输入 原权值 历史 历史权值 增益 写前 预加 方向 零支 一支 写后','#lane #x #w #h #r #gain #before #add #direction #w0 #w1 #after',tab29('lanes'))
 page('负例','错误标识拒绝','每版应在第一幅图像前拒绝旧身份和未知标识。','读者 来源 解码帧 退出值 原因','app source #frames #code reason',tab29('negative'))
 page('逐轮','含预热的全部计时','第 0 轮为预热，正式统计不使用。','配置 片名 QP 核号 轮次 顺位 程序 CPU秒 墙钟秒 程序秒 核验帧','cfg seq #qp #core #cycle #order label ~cpu ~wall ~secs #checked',tab29('times'))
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