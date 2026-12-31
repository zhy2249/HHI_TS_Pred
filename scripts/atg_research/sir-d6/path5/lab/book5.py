from five import *
import style5 as cc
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
 order={'C8':0,'C4':1,'P128':2,'L128':3,'A4':4,'567':5}
 main=sorted([z for z in take('bd_summary')if z['ref']=='Current'],key=lambda x:(order[x['label']],['LB7','RAC','LBC','LBE'].index(x['scope'])))
 columns='Y U V 6∶1∶1';bd='%bd_y_pct %bd_u_pct %bd_v_pct %bd_611_pct'
 page('整体结果','相对重训练 Current 的短窗 BD-rate',notice,'方案 范围 片数 '+columns+' 获益片数 达3%片数 最差片 不计新增信令','label scope #clips '+bd+' #wins #target3 %worst %before_sps',main)
 page('直接对照','逐项重算基线差异','直接积分各自曲线。A4 为效率对照，567 为原工程对照。','方案 参考 范围 片数 '+columns+' 获益片数 最差片','label ref scope #clips '+bd+' #wins %worst',[z for z in take('bd_summary')if z['ref']!='Current'])
 page('逐片','每片独立四点 BD-rate',notice,'片名 配置 方案 参考 '+columns+' 获益点数','seq cfg label ref '+bd+' #wins',take('bd'))
 page('逐点','计费码量及参考质量','位数不含 SEI，计入模型信令。PSNR 沿用哈希已核对的 Current 重建。','片名 配置 方案 起点 帧 QP 帧率 总比特 kbps Current比特 Y_dB U_dB V_dB 载荷比特 额外信令 通过帧数','seq cfg label #start #frames #qp #fps #bits ~rate #ref_bits ~y ~u ~v #payload #header #checked',take('ctc'))
 page('QP分析','逐 QP 替换的 BD-rate','每行仅替换相应 QP 点。其它三点沿用参考。各行不可相加。','方案 参考 范围 QP 片数 '+columns,'label ref scope #qp #clips '+bd,take('qp_summary'))
 page('逐片QP','逐片、逐 QP 替换','仅替换一个实测点，完整曲线另见逐片页。','片名 配置 方案 参考 QP '+columns,'seq cfg label ref #qp '+bd,take('qp'))
 page('解码时间','6 个短窗的解码 CPU 时间','每点固定同核，预热后平衡顺序交替测量五轮。以中位数计算时间比。','片名 配置 QP 方案 CPU秒 最短 最长 对Current 对567 对P128 墙钟秒 每百万事件对567新增秒','seq cfg #qp label ~seconds ~minimum ~maximum %timepct %vs567 %vsP128 ~wall ~perM',take('time_points'))
 page('时间汇总','逐点时间比等权','时间比 100% 表示和参考等时。汇总时间相除按原 CPU 时间隐式加权。','范围 方案 点数 对Current 对567 对P128 墙钟比 汇总时间相除 最差点','cfg label #n %timepct %vs567 %vsP128 %wallpct %pooled %worst',take('time_summary'))
 page('计时原值','六点同核五轮和预热','cycle=0 仅预热，CPU 秒包括启动和载入模型。','配置 片名 QP 版本 CPU核 cycle 顺位 CPU秒 墙钟秒 通过帧数','cfg seq #qp label #core #cycle #order ~cpu ~wall #checked',take('times'))
 page('等概率通路','旁路事件转为概率行的实际比例','converted 为该位从常规旁路转入概率行的次数。','配置 片名 QP 版本 全部事件 旁路位 converted 转入比例','cfg seq #qp label #events #ep #converted %pct',take('ep'))
 page('BVI整数重放','BVI 35 条历史复核流的实际码量','按片源等权。正值表示多节省的百分点，分母为含 SEI 的原流比特。','方案 配置 片源 点数 对Current 对567 对P128 名义对P128 对A4 胜P128点 胜A4点','label cfg #clips #n %total %vs567 %vsP128 %ideal %vsA4 #beatP128 #beatA4',take('bvi_charges'))
 page('BVI整数明细','BVI 冻结路径重新封装','正值有利。各项均以 BVI 原流比特为分母，不能外推到 BD-rate。','配置 序列 QP 方案 比特 载荷 对Current 对567 对P128 名义对P128 对A4','cfg seq #qp label #bits #payload %total %vs567 %vsP128 %ideal %vsA4',take('bvi_bits'))
 page('逐片增量','C8 相对 P128 的逐片增量','每个点以 Current 总比特为分母，正值为节省。按 QP 等权，不能替代 BD-rate。','配置 片名 名义增量 首帧 后续帧 区间增量 载荷增量 实际增量','cfg seq %gain %initial %later %integer %payload %actual',take('cash'))
 page('分支贡献','冻结后按实际接收语法归因','正值有利。对照 P128，分母为 Current 实际比特。各项沿用完整历史。','配置 分支 567对Current P128对567 C8对P128 C4对P128 C8首帧 C8后续 C8区间','cfg unit %base %prev %gain %light %initial %later %integer',take('credit_units'))
 page('分项贡献','37 个常规任务与旁路','归因不等于独立启用的编码收益。正值有利，按片名等权。','配置 分支 编号 项目 C8对P128 C4对P128 首帧 后续帧 区间','cfg unit key title %gain %light %initial %later %integer',take('credit_tasks'))
 page('两路交互','35 条 BVI 历史复核流的整数文件对照','每个组合使用 C8 固定权值。以 P128 为增量参考，正值表示多省的百分点。交互列单独扣除两项效应。','配置 点数 片源 全关 结构单开 读出单开 两者联合 交互 交互正点数','cfg #n #clips %Neither %Structure %Readout %Both %joint #pos',take('ab_roll'))
 page('交互逐点','C8 两种节点用途的固定权值对照','对照只做实际算术重放，未生成新的视频编码决策。','片源 配置 QP 全关 结构单开 读出单开 两者联合 交互','seq cfg #qp %Neither %Structure %Readout %Both %joint',take('ab_points'))
 page('留一复算','每次去掉一个片源重新平均','CTC 为 C8 直接 BD-rate，负数有利。BVI 中 Both 为实际费用节省，joint 为两个用途的交互，正数有利。','来源 配置 对象 片源 全集均值 留一低值 留一高值 负值片 正值片','set cfg ref #n %mean %low %high #neg #pos',take('stability'))
 page('码量差','C8 与 C4 的实际单点码量','实际相对变化按每行的参考比特数为分母，负数有利。节省为参考减新方案。','片名 配置 QP 测试版 参考版 参考比特 测试比特 节省比特 相对变化','seq cfg #qp variant ref #ref_bits #new_bits #saved %pct',take('point_differences'))
 page('BVI消融','固定权值的输出干预及分项统计','相对 P128 名义增量，正值有利。train 为拟合、select 为选型、check 为历史复核。','范围 方案 保留方式 配置 点数 片源 对P128 对567 对Current 划分 其他常规 系数 旁路 胜点 最差点','part label scope cfg #n #clips %extra %vs567 %total %low %syntax %coef %ep #wins %lo',take('role_share'))
 page('模型选型','四个 BVI 片源的实测概率行名义费用','正值为比 P128 多省的百分点。H2_3 为冻结结构，第二个数字 3 表示按 3/4 使用节点向量。','族 形式 位宽 配置 点数 片源 对P128 对Current 划分 其他常规 系数 旁路 胜点','family mode #width cfg #n #clips %extra %total %low %syntax %coef %ep #wins',take('selection'))
 page('低维投影','节点条件响应的低秩投影','按已冻结 P128 的条件行做二次近似。正值有利，不代表整数码流。','实验 条件 配置 点数 片源 估算增量 一阶项 曲率项','test name cfg #n #clips %extra %g %h',take('projections'))
 page('前期诊断','符号关系和能量条件的单项诊断','以 BVI 原文件长度为分母，正值有利。power 依赖解析后的预测块。全部仅作机制分析。','试验 编号 配置 样本 片源 显著性 幅值 预测区外符号 预测区内符号 合计','test key cfg #n #clips %sig %levels %early %late %total',take('diagnostic'))
 page('存储','权值、控制与运行状态','固定文件包含节点参数。历史状态不含 64 B 节点中间量和 32 B 系数复用缓存。单位 B。','版本 固定文件 其中节点参数 校准常数 路由 持久历史 节点暂存 系数缓存 对象大小','label #fixed #static_node #cal #route #history #nodebuf #cache #object',take('memory'))
 page('访问估计','在有事件的节点上统计','按逻辑向量计数，不含硬件复制、实际缓存未命中或宿主 567 成本。','分组 配置 点数 激活 基本读取 节点 额外读取 相对增量 每次激活增量 每节点激活数','part cfg #n #active #reference_reads #nodes #extra_reads %extra_percent ~per_active ~pernode',take('traffic'))
 page('上下文储备','C8 原上下文更新的独立初筛','未并入冻结结果。四个 BVI 片源，每配置四点。正数表示名义费用节省，未测 BD-rate。','方式 配置 点数 基础层变化 到567变化 完整C8变化 胜点 最差点 最好点 概率行改变 双窗裁剪','name cfg #n %raw %host %gain #wins %worst %best %changed %clip',take('context_summary'))
 page('上下文逐点','影子窗口的逐点名义费用','每个点只读原流，固定真值，分别重算上下文及后续状态。分母为 BVI 原文件比特。','片源 配置 QP 帧数 方式 基础层变化 到567变化 完整C8变化 改行比例 状态调整比 状态裁剪比','seq cfg #qp #frames name %raw %host %gain %changed %updates %clip',take('context_points'))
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
