from twentyfour import *
wk=work21;dist=pub21;srcdir=lab21;take=tab21;export=save21;tb=tb21
import style24 as cc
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



 names=['Joint24','Axis24','Band24','Fold24','Pulse23','Trim23','Small23','Mini23','Split21','Share21','A4','567']
 main=[v for v in tab24('bd_summary')if v['label']in names and v['ref']=='Current']
 main.sort(key=lambda q:(names.index(q['label']),['LB7','RAC','LBC','LBE'].index(q['scope'])))
 bd='%bd_y_pct %bd_u_pct %bd_v_pct %bd_611_pct'
 page('总览','固定编码路径的短窗 BD-rate','以重训练 Current 为参考，负数为节省。LB 七片 32 帧，RA 四片 C 33 帧。','实现 范围 片数 Y U V 6∶1∶1 改善片数 达3%片数','label scope #clips '+bd+' #wins #target3',main)
 page('耗时','同批七程序原生计时','四个新程序为 R2。独立同核轮换，剔除预热后按点取中位数。范围为删除一轮后与 Pulse23 的比值。','配置 实现 点数 对Current 对Pulse23 对567 最慢点 较快配对数 下界 上界','cfg label #n %time %vs23 %vs567 %worst #wins %low %high',tab24('time_summary'))
 page('单位收益','以实验 567 为基准','按超出 Current 的时间和有效固定存储分别计算，单位存储为 B。','配置 实现 节省 解码时间 总固定 单位时间收益 单位存储收益 追平时间 追平存储','cfg label %gain %time #rom %unitTime %unitROM %goalTime ~goalROM',tab24('unit'))
 page('直接比较','新方案与已有曲线比较','每行均重新进行四点积分。负数表示相对所列参考更优。','候选 参考 范围 片数 Y U V 6∶1∶1 改善片数','label ref scope #clips '+bd+' #wins',[r for r in tab24('bd_summary')if r['label']in names[:4]and r['scope']in ('LB7','RAC')])
 page('逐片','逐片 BD-rate','按四个 QP 直接比较。','配置 序列 候选 参考 Y U V 6∶1∶1','cfg seq label ref '+bd,[r for r in tab24('bd')if r['label']in names[:4]and r['ref']in ('Current','567','Pulse23')])
 page('实际码率','计费比特和 PSNR','保留实验信令，剔除 SEI。未改变编码决策。','配置 片名 QP 起始 帧数 方案 比特 kbps Y U V 校验帧数','cfg seq #qp #start #frames label #bits ~rate ~y ~u ~v #checked',tab24('ctc'))
 page('逐点替换','完整四点曲线上只替换一个 QP','对照为 Current。不同 QP 的结果不能相加。','配置 序列 候选 QP Y U V 6∶1∶1','cfg seq label #qp '+bd,[u for u in tab24('qp')if u['label']in names[:4]and u['ref']=='Current'])
 page('六点计时','原生解码时间明细','不含预热，每个程序在每个顺序分别出现一次。','配置 序列 QP 帧数 起始 核 实现 CPU秒 对Current 对567 对Pulse23 峰值KiB','cfg seq #qp #frames #start #core label ~seconds %time %vs567 %vs23 #peak',tab24('time_points'))
 page('赔率存储','同一码流的两种程序','R2 合并专用符号映射。固定模型不等于可执行文件大小，表中单位为 B。','实现 构建 赔率表 旧表 有效固定 程序大小 指令段 只读段 计算对象text 程序SHA256','label edition #main #legacy #fixed #file #text #ro #objectText app',tab24('compared'))
 page('存储明细','R2 模型和软件对象','单位 B。运行对象不能与全部固定常量相加。567 仅计有效总量。','版本 基础部分 其它参数 刻度 边界 路径 分组 固定总量 计数 其它历史 上边界 运行对象','label #base #weights #cal #border #selector #signs #fixed #counters #other_history #upper #object_extra',tab24('memory'))
 page('逐段码量','按图像和编码位置分解','同 QP 文件相对 Pulse23 新增节省，以 Current 计费码量归一。正数更优。单位百分点。','候选 配置 首帧 第二帧 前两帧 后续 帧内 其它图像 整流','label cfg ~first ~second ~start2 ~later ~intra ~other ~file',tab24('frame_summary'))
 page('概率行用途','BVI 开发集的单项替换','整数与名义两列为相对 Pulse23 的额外费用，单位百分点，正数代表损失。掩码释义见报告与程序。','方案 模式 掩码 配置 名义 整数 首帧 开销行变化 概率分档变化 幅值等级变化',' #id #mode #mask cfg ~cost ~payload ~first %moved %band %grade',tab24('probe_summary'))
 page('路径共享','对照直接比较','BVI 的整数载荷与名义费用。正数为新增节省。最后两列仅对同方向未加路径强度的方案。','候选 条件 配置 名义 整数 首帧 系数 显著性 新增整数 新增名义','name part cfg ~cost ~payload ~first ~coeff ~opening ~add ~direct',tab24('effects'))
 page('共享秩','低秩路径投影的局部预测','教师轨迹上的二次近似。正数为估计可节省百分点。','来源 控制 秩 坐标数 拟合 开发 前两阈值 其余阈值','source control #rank #n ~t ~v ~low ~high',tab24('rank'))
 page('共同尺度','共享强度与原始证据的相对系数','fit 为自由拟合。使用移位的版本独立重算其它参数。','来源 形式 约束 系数 入口维数 拟合 开发 前两阈值 后续','source key policy ~theta #n ~train ~dev ~low ~high',tab24('common'))
 page('路径计数','入口信息复用','仅计新增强度，相对每阈值重复计算同一分数的减少比例。','配置 点数 总事件 幅值阈值 入口数 少计算次数 节省比例','cfg #points #events #total #first #avoided %fraction',tab24('path_counts'))
 page('整除验证','赔率映射的整数验证','每个偏移穷举全部普通行。fix 为一次校正的次数。线性和二次只用作研究对照。','偏移 输入数 校正次数 整除点 线性误差数 二次误差数 最大二次行差','#k #tests #fix #rem0 #linearWrong #quadWrong #maxAbs',tab24('division'))
 page('方向验证','标量与向量实现比较','覆盖所有任务、原始行和合并总分。','实现 输入数 分量数 最大绝对值 差异数 主体参数B 运行对象B','label #points #components #worst #disagree #fixed #object',tab24('arithmetic'))
 page('无除法计时','Pulse23 主赔率换算等价实现','八条旧流，配对六轮。专用符号仍走原路径。','配置 片源 QP 原版秒 新版秒 相对时间 较快次数 删轮下界 删轮上界','cfg seq #qp ~old ~new %ratio #fast %low %high',tab24('exact_native_summary'))
 page('BVI复核','35 条历史验证流','实际文件节省取正，不作 BD-rate 推断。','方案 配置 点数 片源 对Current 对567 对Pulse23 对A4 比Pulse23节码点','label cfg #n #clips %total %vs567 %vs23 %vsA4 #wins',tab24('bvi_summary'))
 page('稳定性','逐次去掉一条序列','以 Current 和 Pulse23 为各自基线。','方案 对照 配置 片数 较好片数 平均 单片最好 单片最差 去一最低 去一最高','label ref cfg #n #wins %mean %best %worst %low %high',[v for v in tab24('stability')if v['ref']in ['Current','Pulse23']])
 page('R2校验','共享赔率映射后的原生解码','复用同一批码流，逐帧核对。','配置 序列 QP 版本 帧数 核验帧数 码流SHA256 程序SHA256','cfg seq #qp label #frames #checked stream app',tab24('ready'))
 page('计时原始值','336 条轮换','第 0 轮是预热。','配置 序列 QP 程序 轮次 顺位 核 CPU秒 墙钟秒 峰值KiB 校验帧','cfg seq #qp label #cycle #order #core ~cpu ~wall #kib #checked',tab24('times'))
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