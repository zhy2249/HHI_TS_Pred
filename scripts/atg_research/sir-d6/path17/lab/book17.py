from seventeen import *
wk=work17;dist=pub17;srcdir=lab17;take=tab17;export=save17;tb=tb17
import style17 as cc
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
 notice='固定决策整数重放，逐点原生解码哈希一致。负数表示节省，按片名等权。'
 order={'Pair17':0,'Lean17':1,'One17':2,'Sum384':3,'Sum512':4,'A4':5,'567':6}
 main=sorted([z for z in take('bd_summary')if z['ref']=='Current'],key=lambda x:(order[x['label']],['LB7','RAC','LBC','LBE'].index(x['scope'])))
 columns='Y U V 6∶1∶1';bd='%bd_y_pct %bd_u_pct %bd_v_pct %bd_611_pct'
 page('整体结果','相对重训练 Current 的短窗 BD-rate',notice,'方案 范围 片数 '+columns+' 获益片数 达3%片数 最差片 不计新增信令','label scope #clips '+bd+' #wins #target3 %worst %before_sps',main)
 page('直接对照','逐项重算基线差异','直接积分各自曲线。A4 为效率对照，567 为原工程对照。','方案 参考 范围 片数 '+columns+' 获益片数 最差片','label ref scope #clips '+bd+' #wins %worst',[z for z in take('bd_summary')if z['ref']!='Current'])
 page('逐片','每片独立四点 BD-rate',notice,'片名 配置 方案 参考 '+columns+' 获益点数','seq cfg label ref '+bd+' #wins',take('bd'))
 page('逐点','计费码量及参考质量','位数不含 SEI，计入模型信令。PSNR 沿用哈希已核对的 Current 重建。','片名 配置 方案 起点 帧 QP 帧率 总比特 kbps Current比特 Y_dB U_dB V_dB 载荷比特 额外信令 通过帧数','seq cfg label #start #frames #qp #fps #bits ~rate #ref_bits ~y ~u ~v #payload #header #checked',take('ctc'))
 page('QP分析','逐 QP 替换的 BD-rate','每行仅替换相应 QP 点。其它三点沿用参考。各行不可相加。','方案 参考 范围 QP 片数 '+columns,'label ref scope #qp #clips '+bd,take('qp_summary'))
 page('逐片QP','逐片、逐 QP 替换','仅替换一个实测点，完整曲线另见逐片页。','片名 配置 方案 参考 QP '+columns,'seq cfg label ref #qp '+bd,take('qp'))
 page('解码时间','6 个短窗的解码 CPU 时间','每点固定同核，预热后平衡顺序交替测量六轮。以中位数计算时间比。','片名 配置 QP 方案 CPU秒 最短 最长 对Current 对567 对Sum384 墙钟秒 每百万事件对567新增秒','seq cfg #qp label ~seconds ~minimum ~maximum %timepct %vs567 %vsSum384 ~wall ~perM',take('time_points'))
 page('时间汇总','逐点时间比等权','时间比 100% 表示和参考等时。汇总时间相除按原 CPU 时间隐式加权。','范围 方案 点数 对Current 对567 对Sum384 墙钟比 汇总时间相除 最差点','cfg label #n %timepct %vs567 %vsSum384 %wallpct %pooled %worst',take('time_summary'))
 page('计时原值','六点同核六轮和预热','cycle=0 仅预热，CPU 秒包括启动和载入模型。','配置 片名 QP 版本 CPU核 cycle 顺位 CPU秒 墙钟秒 通过帧数','cfg seq #qp label #core #cycle #order ~cpu ~wall #checked',take('times'))
 page('等概率通路','旁路事件转为概率行的实际比例','converted 为该位从常规旁路转入概率行的次数。','配置 片名 QP 版本 全部事件 旁路位 converted 转入比例','cfg seq #qp label #events #ep #converted %pct',take('ep'))
 page('BVI整数重放','BVI 35 条历史复核流的实际码量','按片源等权。正值表示多节省的百分点，分母为含 SEI 的原流比特。','方案 配置 片源 点数 对Current 对567 对Sum384 对Sum512 名义对Sum384 对A4 胜Sum384点 胜A4点','label cfg #clips #n %total %vs567 %vsSum384 %vsSum512 %ideal %vsA4 #beatSum384 #beatA4',take('bvi_charges'))
 page('BVI整数明细','BVI 冻结路径重新封装','正值有利。各项均以 BVI 原流比特为分母，不能外推到 BD-rate。','配置 序列 QP 方案 比特 载荷 对Current 对567 对Sum384 对Sum512 名义对Sum384 对A4','cfg seq #qp label #bits #payload %total %vs567 %vsSum384 %vsSum512 %ideal %vsA4',take('bvi_bits'))


 page('资源效率','相对同期 567 的收益效率','按 LB7 和 RAC 各自归一。额外时间以 Current 的 100% 为零点。参考包为统一紧凑估计。','配置 方案 BD率 解码时间 模型字节 单位时间效率 单位存储效率 3%等效解码 3%等效存储','cfg label %rate %time #model %value_time %value_fixed %limit3_time ~limit3_bytes',take('value567'))

 page('内存','统一固定存储估算与实际运行对象','单位为字节。模型总量含 567 紧凑基数。上边界单独分配，运行对象与模型不要相加。','方案 基数 核心模型 校准 空间参数 路由 总固定 路径状态 其余历史 上边界 对象','label #base #weights #cal #border #selector #fixed #counters #other_history #upper #object_extra',take('memory'))
 page('敏感性','每次删去一片后复算 BD-rate','每条曲线与指定参考直接积分，负值有利。','版本 配置 参考 片数 均值 最小 最大 获益片','label cfg ref #n %avg %lo %hi #win',take('stability'))
 page('逐点码量差','相对不同基线的实际单点码量','实际相对变化使用每行的参考比特数为分母。节省为参考减新方案。','片名 配置 QP 方案 参考 参考比特 测试比特 节省比特 相对变化','seq cfg #qp variant ref #ref_bits #new_bits #saved %pct',take('point_differences'))
 page('核验','版本身份及完整码流 SHA-256','每个点均由 DecoderApp 或独立解码原型实际读取。','片名 配置 QP 方案 标识 帧数 通过帧数 原流SHA256 当前流SHA256 解码程序SHA256','seq cfg #qp label identity #frames #checked source stream decoder',take('ctc'))


 page('程序布局','编译后可执行程序','各实现分别链接同一 567 研究宿主和 Sum384 基础模型。','标识 总字节 指令段 只读段 SHA256','label #bytes #text #rodata sha',take('sections'))
 page('在线状态','持久状态、临时量及模型参数','单位为字节。逻辑字段和实际运行对象的统计范围不同。','方案 时钟数 任务数 通道 参数 原参数 在线状态 原在线状态 任务校准 原任务校准 编号均值 原编号均值 状态减少 运行对象','label #clocks #rows #width #controller #prev_controller #online #prev_online #bank #prev_bank #center #prev_center #saved #object',take('states'))
 page('分层稳定性','平滑模型的局部反馈界','peak 为所有实测四事件批次中最大的充分条件判据，最坏上界按各特征可取满幅计算。边界命中仅统计状态值。','集合 方案 事件 批次 未通过界 状态一触边 状态二触边 均值 峰值 最坏上界 上界超限任务','sample label #events #batches #unproved #clip1 #clip2 ~avg ~peak ~bound #worst_tasks',take('bounds'))
 page('实际增量','相对 Sum384 的新增贡献','正数为节省，分母为 Current。BVI 计 SEI，CTC 不计。','集合 配置 方案 参考 点数 名义 首帧 后续 常规 旁路 载荷 文件 胜点','sample cfg label ref #n %gain %first %later %reg %ep %payload %file #win',take('fee_total'))
 page('逐点增量','相对 Sum384 的实测差异','正数为节省。分母为 Current 计费量。','集合 片名 配置 QP 方案 名义 载荷 文件 节省比特','sample seq cfg #qp label %gain %payload %file #delta',take('fee_points'))
 page('能力参考','同一批短窗的名义费用节省','正为节省，仅为概率费用。D4 沿用历史同窗结果。','配置 片数 点数 567 A4 D4 Sum384 Sum512 Pair17 Lean17 One17','cfg #clips #n %567 %A4 %D4 %Sum384 %Sum512 %Pair17 %Lean17 %One17',take('capacity'))
 page('关停对照','按原参数独立关闭各机制','BVI 开发集。损失为正表示比 Sum384 多付的码量，按 Current 文件比特归一化。','关闭掩码 配置 点数 片源 名义损失 首帧 后续 常规 旁路','id cfg #n #clips %loss %first %later %regular %ep',take('ablated'))
 page('误差来源','合并前后的目标选择','开发集，损失为正表示增加。r 以原均值行为参照，a 以静态预测行为参照。','设置 编号 方向 正则 精度 时钟 配置 名义损失 载荷损失 最差片','code #num feature ~reg #prec #clocks cfg %loss %byte %high',take('score'))
 page('衰减对照','事件次数与信息量更新','BVI 开发集。仅比较同一预测通路中的更新。最终模型独立学习每个通道的衰减。','设置 编号 方向 正则 精度 时钟 配置 名义损失 载荷损失 最差片','code #num feature ~reg #prec #clocks cfg %loss %byte %high',take('clocks'))
 page('最终概率反馈','静态、真实误差及非负约束','0 静态，1 有符号最终反馈，2 非负最终反馈，3 两种误差平均。速度列为整数移位参数，强度以 64 为单位。','编号 预选 反馈 速度 强度 配置 名义损失 载荷损失 最差片','arm #num #feedback #speed #gain cfg %loss %byte %worst',take('feed_avg'))
 for key,name in [('17a16','Pair17'),('19a16','Lean17'),('19aL','One17')]:
  page(name+'训练',name+' 反馈训练与量化','开发集。负值表示相对 Sum384 减少。模式 0 固定衰减，1 两时钟可学，2 单时钟可学。','编号 模式 轮次 精度 自由衰减 配置 名义损失 载荷损失 首帧 后续 胜片数','arm #mode #epoch #precision #freerate cfg %loss %byte %first %later #wins',take(key+'_score'))
 page('预测计时','仅计预测部分的实际访问与成本','BVI 八个开发点。相对时间以 Sum384 为 100%。本页不含完整解码。','方案 存储 布局 运行对象B ns每事件 平均比 最差比','label method layout #bytes ~time %vsSum %worst',take('cost_summary'))
 page('顺序敏感性','逐轮配对与逐次剔除','分母为 Sum384 的同核时间。每行逐次剔除一轮。','片名 配置 QP 版本 比例 均次中位 最低单轮 最高单轮 剔除最低 剔除最高','seq cfg #qp label %ratio %median_ratio %min_ratio %max_ratio %min_loo %max_loo',take('sensitivity'))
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