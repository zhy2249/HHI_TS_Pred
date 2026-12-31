from sixteen import *
wk=work16;dist=pub16;srcdir=lab16;take=tab16;export=save16;tb=tb16
import style16 as cc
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
 order={'Sum512':0,'Sum384':1,'Arc512':2,'Arc384':3,'A4':4,'567':5}
 main=sorted([z for z in take('bd_summary')if z['ref']=='Current'],key=lambda x:(order[x['label']],['LB7','RAC','LBC','LBE'].index(x['scope'])))
 columns='Y U V 6∶1∶1';bd='%bd_y_pct %bd_u_pct %bd_v_pct %bd_611_pct'
 page('整体结果','相对重训练 Current 的短窗 BD-rate',notice,'方案 范围 片数 '+columns+' 获益片数 达3%片数 最差片 不计新增信令','label scope #clips '+bd+' #wins #target3 %worst %before_sps',main)
 page('直接对照','逐项重算基线差异','直接积分各自曲线。A4 为效率对照，567 为原工程对照。','方案 参考 范围 片数 '+columns+' 获益片数 最差片','label ref scope #clips '+bd+' #wins %worst',[z for z in take('bd_summary')if z['ref']!='Current'])
 page('逐片','每片独立四点 BD-rate',notice,'片名 配置 方案 参考 '+columns+' 获益点数','seq cfg label ref '+bd+' #wins',take('bd'))
 page('逐点','计费码量及参考质量','位数不含 SEI，计入模型信令。PSNR 沿用哈希已核对的 Current 重建。','片名 配置 方案 起点 帧 QP 帧率 总比特 kbps Current比特 Y_dB U_dB V_dB 载荷比特 额外信令 通过帧数','seq cfg label #start #frames #qp #fps #bits ~rate #ref_bits ~y ~u ~v #payload #header #checked',take('ctc'))
 page('QP分析','逐 QP 替换的 BD-rate','每行仅替换相应 QP 点。其它三点沿用参考。各行不可相加。','方案 参考 范围 QP 片数 '+columns,'label ref scope #qp #clips '+bd,take('qp_summary'))
 page('逐片QP','逐片、逐 QP 替换','仅替换一个实测点，完整曲线另见逐片页。','片名 配置 方案 参考 QP '+columns,'seq cfg label ref #qp '+bd,take('qp'))
 page('解码时间','6 个短窗的解码 CPU 时间','每点固定同核，预热后平衡顺序交替测量六轮。以中位数计算时间比。','片名 配置 QP 方案 CPU秒 最短 最长 对Current 对567 对Arc512 对Arc384 墙钟秒 每百万事件对567新增秒','seq cfg #qp label ~seconds ~minimum ~maximum %timepct %vs567 %vsArc512 %vsArc384 ~wall ~perM',take('time_points'))
 page('时间汇总','逐点时间比等权','时间比 100% 表示和参考等时。汇总时间相除按原 CPU 时间隐式加权。','范围 方案 点数 对Current 对567 对Arc512 对Arc384 墙钟比 汇总时间相除 最差点','cfg label #n %timepct %vs567 %vsArc512 %vsArc384 %wallpct %pooled %worst',take('time_summary'))
 page('计时原值','六点同核六轮和预热','cycle=0 仅预热，CPU 秒包括启动和载入模型。','配置 片名 QP 版本 CPU核 cycle 顺位 CPU秒 墙钟秒 通过帧数','cfg seq #qp label #core #cycle #order ~cpu ~wall #checked',take('times'))
 page('等概率通路','旁路事件转为概率行的实际比例','converted 为该位从常规旁路转入概率行的次数。','配置 片名 QP 版本 全部事件 旁路位 converted 转入比例','cfg seq #qp label #events #ep #converted %pct',take('ep'))
 page('BVI整数重放','BVI 35 条历史复核流的实际码量','按片源等权。正值表示多节省的百分点，分母为含 SEI 的原流比特。','方案 配置 片源 点数 对Current 对567 对Arc512 对Arc384 名义对Arc512 对A4 胜Arc512点 胜A4点','label cfg #clips #n %total %vs567 %vsArc512 %vsArc384 %ideal %vsA4 #beatArc512 #beatA4',take('bvi_charges'))
 page('BVI整数明细','BVI 冻结路径重新封装','正值有利。各项均以 BVI 原流比特为分母，不能外推到 BD-rate。','配置 序列 QP 方案 比特 载荷 对Current 对567 对Arc512 对Arc384 名义对Arc512 对A4','cfg seq #qp label #bits #payload %total %vs567 %vsArc512 %vsArc384 %ideal %vsA4',take('bvi_bits'))


 page('资源效率','相对同期 567 的收益效率','按 LB7 和 RAC 各自归一。额外时间以 Current 的 100% 为零点。参考包为统一紧凑估计。','配置 方案 BD率 解码时间 模型字节 单位时间效率 单位存储效率 3%等效解码 3%等效存储','cfg label %rate %time #model %value_time %value_fixed %limit3_time ~limit3_bytes',take('value567'))

 page('内存','统一固定存储估算与实际运行对象','单位为字节。模型总量含 567 紧凑基数。上边界单独分配，运行对象与模型不要相加。','方案 基数 核心模型 校准 空间参数 路由 总固定 路径状态 其余历史 上边界 对象','label #base #weights #cal #border #selector #fixed #counters #other_history #upper #object_extra',take('memory'))
 page('敏感性','每次删去一片后复算 BD-rate','每条曲线与指定参考直接积分，负值有利。','版本 配置 参考 片数 均值 最小 最大 获益片','label cfg ref #n %avg %lo %hi #win',take('stability'))
 page('逐点码量差','相对不同基线的实际单点码量','实际相对变化使用每行的参考比特数为分母。节省为参考减新方案。','片名 配置 QP 方案 参考 参考比特 测试比特 节省比特 相对变化','seq cfg #qp variant ref #ref_bits #new_bits #saved %pct',take('point_differences'))
 page('核验','版本身份及完整码流 SHA-256','每个点均由 DecoderApp 或独立解码原型实际读取。','片名 配置 QP 方案 标识 帧数 通过帧数 原流SHA256 当前流SHA256 解码程序SHA256','seq cfg #qp label identity #frames #checked source stream decoder',take('ctc'))

 page('程序布局','编译后可执行程序','两个 Sum 变体为分开编译，Read15 为双版本。程序指令体积单列。','标识 总字节 指令段 只读段 SHA256','label #bytes #text #rodata sha',take('sections'))
 page('条件和存储','基础概率表的完整紧凑布局','数据大小按同一种数字格式计算。保留一项判断时直接使用一个常量和增量。','模型 总B 响应B 条件B 连线B 路由B 偏置B 概率B 头部B 补齐B 物理表 条件位 条件定义','label #total ~responses ~predicates ~links ~routes ~bias ~odds ~header ~pad #tables #terms #distinct',take('storage'))
 page('逐族结构','基础概率表中的语法族','live 包含只用一个条件的公式，tables 只计两位及以上的表。','名称 族 活跃项 表数 条件位 条件定义 路由 B','label #g #live #tables #tests #predicates #gates #data',take('per_bank'))
 page('实际访问','按实际激活地址统计的逻辑访问','同一比较在不同表出现时重复计数，未折算成指令数。','集合 配置 方案 常规事件 表访问 条件位 每常规表数 每常规条件 每事件表数 访问降幅 条件降幅','sample cfg label #n #reads #tests ~per ~branches ~per_all %drop_reads %drop_tests',take('access'))
 page('实际增量','对同容量 Arc 的新增节省','正为节省。Current 比特归一。BVI 计 SEI，CTC 不计。','集合 配置 方案 参考 点数 名义 首帧 后续 常规 旁路 载荷 文件 胜点','sample cfg label ref #n %gain %first %later %reg %ep %payload %file #win',take('fee_total'))
 page('逐点增量','对同容量 Arc 的实测差异','正为节省。分母为 Current 文件计费比特数。','集合 片名 配置 QP 方案 名义 载荷 文件 节省比特','sample seq cfg #qp label %gain %payload %file #delta',take('fee_points'))
 page('能力参考','相同短窗名义费用节省','正为节省，仅为概率费用。D4 无新增实际码流结果。','配置 片数 点数 567 A4 D4 Arc384 Arc512 Sum384 Sum512','cfg #clips #n %567 %A4 %D4 %Arc384 %Arc512 %Sum384 %Sum512',take('capacity'))
 page('原概率作用','567 在两个位置的用途','target 为 −1 表示全部，其余为 N 编号减一。op 1 同时关闭，2 仅保留区间起点，3 仅保留条件作用。正损失为变差。','模型 目标 操作 配置 点数 完整损失 本族损失 族外损失 原单项贡献 事件占比 改行占比','model target op cfg #n %loss %own %cross %current %rate %touch',take('scopes'))
 page('梯度','单独拟合与联合误差拟合','开发集正数表示名义节省。base 只看基础表单独使用。','版本 配置 点数 最终增量 基础增量 最差片 最佳片 胜片数','key cfg #n %gain %base %worst %best #wins',take('gradient_score'))
 page('压力试验','基础表条件与表项的成本压力','正数表示开发名义节省。','版本 配置 点数 最终增量 基础增量 最差片 最佳片 胜片数','key cfg #n %gain %base %worst %best #wins',take('force_score'))
 page('联合选择','按族合并的候选','正数表示开发集名义节省。','版本 配置 点数 最终增量 基础增量 最差片 最佳片 胜片数','key cfg #n %gain %base %worst %best #wins',take('combined_score'))
 page('合并投影','扩展到两阶段支持域的对照','71 表示合并未舍入分数、保留余数和完整范围。正数表示开发集名义节省。','版本 配置 点数 最终增量 最差片 最佳片 胜片数','key cfg #n %gain %worst %best #wins',take('extended_score'))
 page('冻结前重放','分开比较次数和整数载荷','开发阶段为固定原轨迹的整数区间归一化和终止对齐。正数表示节省。','主模型 表_映射 配置 点数 名义节省 载荷节省 最差片 最佳片 胜片数','engine model cfg #n %gain %integer %low %high #wins',take('trial_score'))
 page('顺序敏感性','逐轮配对与逐次剔除','分母为对应容量的 Arc 的同核时间。每行逐次剔除一轮。','片名 配置 QP 版本 比例 均次中位 最低单轮 最高单轮 剔除最低 剔除最高','seq cfg #qp label %ratio %median_ratio %min_ratio %max_ratio %min_loo %max_loo',take('sensitivity'))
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