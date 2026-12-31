from twelve import *
wk=work12;dist=pub12;srcdir=lab12;take=tab12;export=save12;tb=tb12
import style12 as cc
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
 order={'Axis8':0,'Axis4':1,'Pulse8':2,'Pulse4':3,'A4':4,'567':5}
 main=sorted([z for z in take('bd_summary')if z['ref']=='Current'],key=lambda x:(order[x['label']],['LB7','RAC','LBC','LBE'].index(x['scope'])))
 columns='Y U V 6∶1∶1';bd='%bd_y_pct %bd_u_pct %bd_v_pct %bd_611_pct'
 page('整体结果','相对重训练 Current 的短窗 BD-rate',notice,'方案 范围 片数 '+columns+' 获益片数 达3%片数 最差片 不计新增信令','label scope #clips '+bd+' #wins #target3 %worst %before_sps',main)
 page('直接对照','逐项重算基线差异','直接积分各自曲线。A4 为效率对照，567 为原工程对照。','方案 参考 范围 片数 '+columns+' 获益片数 最差片','label ref scope #clips '+bd+' #wins %worst',[z for z in take('bd_summary')if z['ref']!='Current'])
 page('逐片','每片独立四点 BD-rate',notice,'片名 配置 方案 参考 '+columns+' 获益点数','seq cfg label ref '+bd+' #wins',take('bd'))
 page('逐点','计费码量及参考质量','位数不含 SEI，计入模型信令。PSNR 沿用哈希已核对的 Current 重建。','片名 配置 方案 起点 帧 QP 帧率 总比特 kbps Current比特 Y_dB U_dB V_dB 载荷比特 额外信令 通过帧数','seq cfg label #start #frames #qp #fps #bits ~rate #ref_bits ~y ~u ~v #payload #header #checked',take('ctc'))
 page('QP分析','逐 QP 替换的 BD-rate','每行仅替换相应 QP 点。其它三点沿用参考。各行不可相加。','方案 参考 范围 QP 片数 '+columns,'label ref scope #qp #clips '+bd,take('qp_summary'))
 page('逐片QP','逐片、逐 QP 替换','仅替换一个实测点，完整曲线另见逐片页。','片名 配置 方案 参考 QP '+columns,'seq cfg label ref #qp '+bd,take('qp'))
 page('解码时间','6 个短窗的解码 CPU 时间','每点固定同核，预热后平衡顺序交替测量五轮。以中位数计算时间比。','片名 配置 QP 方案 CPU秒 最短 最长 对Current 对567 对Pulse8 墙钟秒 每百万事件对567新增秒','seq cfg #qp label ~seconds ~minimum ~maximum %timepct %vs567 %vsPulse8 ~wall ~perM',take('time_points'))
 page('时间汇总','逐点时间比等权','时间比 100% 表示和参考等时。汇总时间相除按原 CPU 时间隐式加权。','范围 方案 点数 对Current 对567 对Pulse8 墙钟比 汇总时间相除 最差点','cfg label #n %timepct %vs567 %vsPulse8 %wallpct %pooled %worst',take('time_summary'))
 page('计时原值','六点同核五轮和预热','cycle=0 仅预热，CPU 秒包括启动和载入模型。','配置 片名 QP 版本 CPU核 cycle 顺位 CPU秒 墙钟秒 通过帧数','cfg seq #qp label #core #cycle #order ~cpu ~wall #checked',take('times'))
 page('等概率通路','旁路事件转为概率行的实际比例','converted 为该位从常规旁路转入概率行的次数。','配置 片名 QP 版本 全部事件 旁路位 converted 转入比例','cfg seq #qp label #events #ep #converted %pct',take('ep'))
 page('BVI整数重放','BVI 35 条历史复核流的实际码量','按片源等权。正值表示多节省的百分点，分母为含 SEI 的原流比特。','方案 配置 片源 点数 对Current 对567 对Pulse8 对Pulse4 名义对Pulse8 对A4 胜Pulse8点 胜A4点','label cfg #clips #n %total %vs567 %vsPulse8 %vsPulse4 %ideal %vsA4 #beatPulse8 #beatA4',take('bvi_charges'))
 page('BVI整数明细','BVI 冻结路径重新封装','正值有利。各项均以 BVI 原流比特为分母，不能外推到 BD-rate。','配置 序列 QP 方案 比特 载荷 对Current 对567 对Pulse8 对Pulse4 名义对Pulse8 对A4','cfg seq #qp label #bits #payload %total %vs567 %vsPulse8 %vsPulse4 %ideal %vsA4',take('bvi_bits'))


 page('资源效率','相对同期 567 的收益效率','按 LB7 和 RAC 各自归一。额外时间以 Current 的 100% 为零点。参考包为统一紧凑估计。','配置 方案 BD率 解码时间 模型字节 单位时间效率 单位存储效率 3%等效解码 3%等效存储','cfg label %rate %time #model %value_time %value_fixed %limit3_time ~limit3_bytes',take('value567'))

 page('内存','统一固定存储估算与实际运行对象','单位为字节。模型总量含 567 紧凑基数。上边界单独分配，运行对象与模型不要相加。','方案 基数 核心模型 校准 空间参数 路由 总固定 路径状态 其余历史 上边界 对象','label #base #weights #cal #border #selector #fixed #counters #other_history #upper #object_extra',take('memory'))
 page('高容量对照','相同窗口的 567、A4 与 D4 名义费用','D4 沿用历史同窗口记录。均为名义节省，未混入 BD-rate。','方案 配置 片数 点数 567 A4 D4 Pulse8 候选','label cfg #clips #n %567 %A4 %D4 %Pulse8 %candidate',take('capacity'))
 page('敏感性','每次删去一片后复算 BD-rate','每条曲线与指定参考直接积分，负值有利。','版本 配置 参考 片数 均值 最小 最大 获益片','label cfg ref #n %avg %lo %hi #win',take('stability'))
 page('逐点码量差','相对不同基线的实际单点码量','实际相对变化使用每行的参考比特数为分母。节省为参考减新方案。','片名 配置 QP 方案 参考 参考比特 测试比特 节省比特 相对变化','seq cfg #qp variant ref #ref_bits #new_bits #saved %pct',take('point_differences'))
 page('核验','版本身份及完整码流 SHA-256','每个点均由 DecoderApp 或独立解码原型实际读取。','片名 配置 QP 方案 标识 帧数 通过帧数 原流SHA256 当前流SHA256 解码程序SHA256','seq cfg #qp label identity #frames #checked source stream decoder',take('ctc'))
 page('程序布局','二进制实现对照','全部字节，text 和 rodata 来自 size -A 同名前缀分区求和，包含两版本的同一可执行程序。','轮次 文件 总字节 指令段 只读段 程序指纹','version file #bytes #text #rodata sha256',take('sections'))
 page('配置差异','相同 Class C 与内容范围的差异','后三项为两种短窗结果的算术差，只用于衡量差距。共同片名的起点和帧数不同。','方案 LB七片 LB四片C LB三片E RA四片C 同名片差 范围差 总差距','label %lb %c %e %ra %common %mix %gap',take('split'))
 page('匹配基线','相对各自原 Pulse 的独立增量','正值表示节省的百分点。CTC 去掉 SEI，BVI 含 SEI，分母均取 Current。','范围 方案 参考 配置 片数 点数 名义 首帧 后续 区内 区外 载荷 文件 对Current 胜点 持平','sample label ref cfg #clips #n %gain %first %later %inside %outside %payload %file %whole #win #ties',take('fee_total'))
 page('独立逐点','不同区域的符号代价','区内仅限超过预测上限的直传符号，预测标志本身不变。','范围 方案 参考 配置 片名 QP 名义 首帧 后续 区内 区外 文件 多省比特','sample label ref cfg seq #qp %gain %first %later %inside %outside %file #delta',take('fee_points'))
 page('覆盖与访问','按实际事件数合并','reads 为每事件逻辑探测数。hits 为每个直传符号有效邻接位置数。','范围 方案 配置 总事件 直传符号 实际命中 转为概率行 分量数 转入比例 直传占比 探测每事件 命中每符号','sample label cfg #n #raw #links #converted #planes %activation %source ~reads ~hits',take('load'))
 page('上下文','同一上下文的跨次误差','仅开发集二阶预测，正为可节省百分点。未并入本版码流。','状态 配置 流数 片源 线性项 二次项 常规 旁路 整体','name cfg #n #clips %num %den %regular %ep %total',take('curves'))
 page('符号方向','各类相对位置的相关性','BVI 开发集，在分量内重置。正值有利。','编号 表示 配置 流数 片源 区外 区内 前十六 后续 总节省 最低 最高','j label cfg #n #clips %outside %inside %early %late %gain %low %top',take('sign_test'))
 page('联合回归','不同方向数和正则项的对照','每项用此前符号预测当前。开发集名义费用。','编号 配置 流数 片源 整体 区外 前十六','j cfg #n #clips %gain %outside %early',take('ml_test'))
 page('通道','符号与限幅幅值的分项作用','a 至 d 分别为区外帧内、区外帧间、区内帧内、区内帧间。','编号 方向 项 规模 配置 a b c d 总节省 最低片 最高片','key #axes terms #weight cfg %a %b %c %d %gain %weak %high',take('link_score'))
 page('缓存对照','实际整数概率行和历史位置表','b 为缓存索引位数，size 含历史、方向状态和临时量。正值有利。','代号 方向 b 字节 配置 流数 片源 总节省 转入比例 最低片 最高片 正向片','k #d #b #size cfg #n #clips %gain %activation %low %high #positive',take('lag_comp'))
 page('轨迹核验','BVI 各组的完整检查','基础模型按历史概率行核对。原始直传位置的总数等于全部事件减去 Pulse 已激活事件。','方案 阶段 流数 片源 事件 帧数 激活量 路径数 发布数 原直传 转入概率行 命中','label sample #count #sources #n #frames #active #paths #published #raw #converted #links',take('verification'))
 page('符号来源','CTC 44 个授权窗口的轨迹来源','来源、采集程序、对应语法和重建日志均保留指纹。','片名 配置 QP 帧数 直传符号 语法轨迹SHA256 原流SHA256 读取程序SHA256 日志SHA256','seq cfg #qp #frames #raw sign_path source reader log',take('captures'))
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