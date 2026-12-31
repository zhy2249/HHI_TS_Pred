from seven import *
wk=w7;dist=r7;srcdir=src7;take=tab7;export=save7;tb=db
import style7 as cc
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
 order={'Fold16':1,'Edge4':0,'C8':2,'P128':3,'A4':4,'567':5}
 main=sorted([z for z in take('bd_summary')if z['ref']=='Current'],key=lambda x:(order[x['label']],['LB7','RAC','LBC','LBE'].index(x['scope'])))
 columns='Y U V 6∶1∶1';bd='%bd_y_pct %bd_u_pct %bd_v_pct %bd_611_pct'
 page('整体结果','相对重训练 Current 的短窗 BD-rate',notice,'方案 范围 片数 '+columns+' 获益片数 达3%片数 最差片 不计新增信令','label scope #clips '+bd+' #wins #target3 %worst %before_sps',main)
 page('直接对照','逐项重算基线差异','直接积分各自曲线。A4 为效率对照，567 为原工程对照。','方案 参考 范围 片数 '+columns+' 获益片数 最差片','label ref scope #clips '+bd+' #wins %worst',[z for z in take('bd_summary')if z['ref']!='Current'])
 page('逐片','每片独立四点 BD-rate',notice,'片名 配置 方案 参考 '+columns+' 获益点数','seq cfg label ref '+bd+' #wins',take('bd'))
 page('逐点','计费码量及参考质量','位数不含 SEI，计入模型信令。PSNR 沿用哈希已核对的 Current 重建。','片名 配置 方案 起点 帧 QP 帧率 总比特 kbps Current比特 Y_dB U_dB V_dB 载荷比特 额外信令 通过帧数','seq cfg label #start #frames #qp #fps #bits ~rate #ref_bits ~y ~u ~v #payload #header #checked',take('ctc'))
 page('QP分析','逐 QP 替换的 BD-rate','每行仅替换相应 QP 点。其它三点沿用参考。各行不可相加。','方案 参考 范围 QP 片数 '+columns,'label ref scope #qp #clips '+bd,take('qp_summary'))
 page('逐片QP','逐片、逐 QP 替换','仅替换一个实测点，完整曲线另见逐片页。','片名 配置 方案 参考 QP '+columns,'seq cfg label ref #qp '+bd,take('qp'))
 page('解码时间','6 个短窗的解码 CPU 时间','每点固定同核，预热后平衡顺序交替测量五轮。以中位数计算时间比。','片名 配置 QP 方案 CPU秒 最短 最长 对Current 对567 对Fold16 墙钟秒 每百万事件对567新增秒','seq cfg #qp label ~seconds ~minimum ~maximum %timepct %vs567 %vsFold16 ~wall ~perM',take('time_points'))
 page('时间汇总','逐点时间比等权','时间比 100% 表示和参考等时。汇总时间相除按原 CPU 时间隐式加权。','范围 方案 点数 对Current 对567 对Fold16 墙钟比 汇总时间相除 最差点','cfg label #n %timepct %vs567 %vsFold16 %wallpct %pooled %worst',take('time_summary'))
 page('计时原值','六点同核五轮和预热','cycle=0 仅预热，CPU 秒包括启动和载入模型。','配置 片名 QP 版本 CPU核 cycle 顺位 CPU秒 墙钟秒 通过帧数','cfg seq #qp label #core #cycle #order ~cpu ~wall #checked',take('times'))
 page('等概率通路','旁路事件转为概率行的实际比例','converted 为该位从常规旁路转入概率行的次数。','配置 片名 QP 版本 全部事件 旁路位 converted 转入比例','cfg seq #qp label #events #ep #converted %pct',take('ep'))
 page('BVI整数重放','BVI 35 条历史复核流的实际码量','按片源等权。正值表示多节省的百分点，分母为含 SEI 的原流比特。','方案 配置 片源 点数 对Current 对567 对Fold16 名义对Fold16 对A4 胜Fold16点 胜A4点','label cfg #clips #n %total %vs567 %vsFold16 %ideal %vsA4 #beatFold16 #beatA4',take('bvi_charges'))
 page('BVI整数明细','BVI 冻结路径重新封装','正值有利。各项均以 BVI 原流比特为分母，不能外推到 BD-rate。','配置 序列 QP 方案 比特 载荷 对Current 对567 对Fold16 名义对Fold16 对A4','cfg seq #qp label #bits #payload %total %vs567 %vsFold16 %ideal %vsA4',take('bvi_bits'))

 page('单源检验','九种来源及共享维数','开发集各项单开，分母取原 BVI 文件码量。增量为正表示节省。','来源 模型 配置 点数 覆盖 名义增量 二阶估算 胜点','source model cfg #n %cover %gain %ideal #win',take('roll7'))
 page('两侧共享','左、上边界的互补和重叠','同一量化秩的左邻与上邻对照，add 为共用读出，both 分别读出。交互用后者扣掉两个单项。','信息 维数 配置 左 上 合用共读 合用分读 交互 分读胜点 点数','type #k cfg %west %north %add %both %interaction #win #n',take('jointq'))
 page('读出接入','开发集真实预测行的名义费用','one 为冻结版，count 是使用计数归一的输出修正，raw 为未按证据量归一。','模式 配置 点数 名义增量 胜点 最差点 最好点 改行比例 旁路转入','model cfg #n %gain #win %worst %best %touch %transfer',take('rollfusion'))
 page('实际增量','名义费用、载荷和文件长度','全部增量相对 Fold16，按各自 Current 比特归一。总量为对 Current 的同点节省百分比。','样本 配置 点数 片源 名义 首帧名义 后续名义 载荷 文件 总量','sample cfg #n #clips %nominal %initial %later %payload %actual %total',take('value'))
 page('分支','按 N01 至 N09 和旁路归因','以各自 Current 总比特作分母，节省相对 Fold16。各语法路径均保持完整。','样本 配置 分支 片数 名义增量 首帧 后续','sample cfg unit #clips %saved %initial %follow',take('transfer'))
 page('诊断','实际调用次数','read 为每次节点内任务首次读出次数。terms 为产生节点摘要所含的任务项。','样本 配置 片名 QP 事件 改行 任务读出 有效节点 写回节点 摘要项 边界写槽 旁路转入增减','sample cfg seq #qp #events #changed #read #nodes #published #terms #slots #extra',take('traffic'))
 page('留一片源','每次删去一个片源重新平均','CTC 为直接 BD-rate，BVI 为相对指定方案的文件差额除以原始文件比特。负值有利。','来源 配置 参考 片源数 均值 留一最低 留一最高 获益片源','sample cfg ref #clips %avg %min_loo %max_loo #win',take('stability'))
 page('存储','冻结模型与计算对象的字节数','net 含新增表与继承的校准、路由常数，不含 567。front 是运行时单独分配的上边界。','方案 原权值文件 校准 路由 本轮新表 紧凑小计 原历史 漂移状态 对象 上边界','label #fixed #cal #route #added #net #history #drift #object #front',take('memory7'))
 page('逐点码量差','相对不同基线的实际单点码量','实际相对变化使用每行的参考比特数为分母。节省为参考减新方案。','片名 配置 QP 方案 参考 参考比特 测试比特 节省比特 相对变化','seq cfg #qp variant ref #ref_bits #new_bits #saved %pct',take('point_differences'))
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
