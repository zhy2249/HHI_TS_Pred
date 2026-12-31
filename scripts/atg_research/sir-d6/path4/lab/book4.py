from four import *
import style4 as cc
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
 order={'P128':0,'L128':1,'R38':2,'R10':3,'A4':4,'567':5}
 main=sorted([z for z in take('bd_summary')if z['ref']=='Current'],key=lambda x:(order[x['label']],['LB7','RAC','LBC','LBE'].index(x['scope'])))
 columns='Y U V 6∶1∶1';bd='%bd_y_pct %bd_u_pct %bd_v_pct %bd_611_pct'
 page('整体结果','相对重训练 Current 的短窗 BD-rate',notice,'方案 范围 片数 '+columns+' 获益片数 达3%片数 最差片 不计新增信令','label scope #clips '+bd+' #wins #target3 %worst %before_sps',main)
 page('直接对照','逐项重算基线差异','直接积分各自曲线。A4 为效率对照，567 为原工程对照。','方案 参考 范围 片数 '+columns+' 获益片数 最差片','label ref scope #clips '+bd+' #wins %worst',[z for z in take('bd_summary')if z['ref']!='Current'])
 page('逐片','每片独立四点 BD-rate',notice,'片名 配置 方案 参考 '+columns+' 获益点数','seq cfg label ref '+bd+' #wins',take('bd'))
 page('逐点','计费码量及参考质量','位数不含 SEI，计入模型信令。PSNR 沿用哈希已核对的 Current 重建。','片名 配置 方案 起点 帧 QP 帧率 总比特 kbps Current比特 Y_dB U_dB V_dB 载荷比特 额外信令 通过帧数','seq cfg label #start #frames #qp #fps #bits ~rate #ref_bits ~y ~u ~v #payload #header #checked',take('ctc'))
 page('QP分析','逐 QP 替换的 BD-rate','每行仅替换相应 QP 点。其它三点沿用参考。各行不可相加。','方案 参考 范围 QP 片数 '+columns,'label ref scope #qp #clips '+bd,take('qp_summary'))
 page('逐片QP','逐片、逐 QP 替换','仅替换一个实测点，完整曲线另见逐片页。','片名 配置 方案 参考 QP '+columns,'seq cfg label ref #qp '+bd,take('qp'))
 page('解码时间','6 个短窗的解码 CPU 时间','每点固定同核，预热后平衡顺序交替测量五轮。以中位数计算时间比。','片名 配置 QP 方案 CPU秒 最短 最长 对Current 对567 对R38 墙钟秒 每百万事件对567新增秒','seq cfg #qp label ~seconds ~minimum ~maximum %timepct %vs567 %vsR38 ~wall ~perM',take('time_points'))
 page('时间汇总','逐点时间比等权','时间比 100% 表示和参考等时。汇总时间相除按原 CPU 时间隐式加权。','范围 方案 点数 对Current 对567 对R38 墙钟比 汇总时间相除 最差点','cfg label #n %timepct %vs567 %vsR38 %wallpct %pooled %worst',take('time_summary'))
 page('计时原值','六点同核五轮和预热','cycle=0 仅预热，CPU 秒包括启动和载入模型。','配置 片名 QP 版本 CPU核 cycle 顺位 CPU秒 墙钟秒 通过帧数','cfg seq #qp label #core #cycle #order ~cpu ~wall #checked',take('times'))
 page('等概率通路','旁路事件转为概率行的实际比例','converted 为该位从常规旁路转入概率行的次数。','配置 片名 QP 版本 全部事件 旁路位 converted 转入比例','cfg seq #qp label #events #ep #converted %pct',take('ep'))
 page('BVI整数重放','BVI 35 条历史复核流的实际码量','按片源等权。正值表示多节省的百分点，分母为含 SEI 的原流比特。','方案 配置 片源 点数 对Current 对567 对R38 名义对R38 对A4 胜R38点 胜A4点','label cfg #clips #n %total %vs567 %vsR38 %ideal %vsA4 #beatR38 #beatA4',take('bvi_charges'))
 page('BVI整数明细','BVI 冻结路径重新封装','正值有利。各项均以 BVI 原流比特为分母，不能外推到 BD-rate。','配置 序列 QP 方案 比特 载荷 对Current 对567 对R38 名义对R38 对A4','cfg seq #qp label #bits #payload %total %vs567 %vsR38 %ideal %vsA4',take('bvi_bits'))
 page('消融与预算','名义费用和持久状态随预算的变化','正值为比 R38 更多的节省。train 为拟合，select 为选型，check 为历史复核。A128 八位对应 P128，F128 四位对应 L128。','范围 配置 版本 位宽 校准组 计数器 点数 对R38 对Current 系数位置 其他常规 旁路 持久B 胜点 最差点','part cfg label #width #base #slots #n %extra %total %site %rest %ep #state #wins %lo',take('comparison'))
 page('频率单项','单独按频率更新的名义费用增量','四源选型，正数表示有利。raw 和 peak 分别以 Current 和 567 的系数部分为基础，其他以 R38 为基础。','方案 配置 点数 额外节省 显著性 幅值1 幅值2 幅值3及以上 胜点 最差点','label cfg #n %gain %r0 %r1 %r2 %r3 #wins %worst',take('grid_select_roll'))
 page('地址分配','P128 和 L128 共用一个地址方案','任务 48 为系数路径，其他行来自原有任务与旁路分组。id 表示原条件索引的投影方式。','分配策略 任务 id 布局 移位 首地址 状态数','version #task #id #layout #shift #start #size',[r for r in take('assign')if r['version']=='Map128'])
 page('存储','相对 567 的新增模型和持久状态','模型文件不含校准常数及路由。对象包括模型、临时状态和对齐。','版本 权值文件 模型B 校准常数B 路由B 每子流持久B 缓存B 对象B 计数器','label base #params #cal_rom #model_delta #history #cache #live #shared',take('memory'))
 page('计算复用','相同系数后续判断可共用十项输入','读取数只计每个激活事件原有的 12 个条件与 4 个读出向量，不包括权值更新、校准统计及传统 CABAC。','来源 配置 点数 激活 免算 系数位置 重用事件 额外读取 额外更新 原向量读取 新向量读取 降低比例','part cfg #points #active #skip #sites #repeat #reads #writes #vector_before #vector_after %loadpct',take('traffic'))
 page('旁路符号研究','拟合组训练，四源选型的名义节省','只作定量诊断，没有叠加到 P128 或 L128。coverage 按可计价事件数除以原流比特归一，取值定义随诊断变化。','诊断 方案 配置 点数 coverage 额外节省 预测区外节省 胜点','test shape cfg #n %coverage %gain %outside #wins',take('sign'))
 page('同预算训练','16 维模型读出结构的六轮对照','同一训练批次，读出尺度取 1。正数为相对 567 的额外名义节省。','版本 配置 数量 对567 567对Current 整体','label cfg #n %extra %baseline %total',take('short_Q16_select_summary'))
 page('核验','版本身份及完整码流 SHA-256','每个点均由 DecoderApp 或独立解码原型实际读取。','片名 配置 QP 方案 标识 帧数 通过帧数 原流SHA256 当前流SHA256 解码程序SHA256','seq cfg #qp label identity #frames #checked source stream decoder',take('ctc'))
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
