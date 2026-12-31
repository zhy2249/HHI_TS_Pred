from fifteen import *
wk=work15;dist=pub15;srcdir=lab15;take=tab15;export=save15;tb=tb15
import style15 as cc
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
 order={'Arc512':0,'Arc384':1,'PrismS':2,'PrismH':3,'A4':4,'567':5}
 main=sorted([z for z in take('bd_summary')if z['ref']=='Current'],key=lambda x:(order[x['label']],['LB7','RAC','LBC','LBE'].index(x['scope'])))
 columns='Y U V 6∶1∶1';bd='%bd_y_pct %bd_u_pct %bd_v_pct %bd_611_pct'
 page('整体结果','相对重训练 Current 的短窗 BD-rate',notice,'方案 范围 片数 '+columns+' 获益片数 达3%片数 最差片 不计新增信令','label scope #clips '+bd+' #wins #target3 %worst %before_sps',main)
 page('直接对照','逐项重算基线差异','直接积分各自曲线。A4 为效率对照，567 为原工程对照。','方案 参考 范围 片数 '+columns+' 获益片数 最差片','label ref scope #clips '+bd+' #wins %worst',[z for z in take('bd_summary')if z['ref']!='Current'])
 page('逐片','每片独立四点 BD-rate',notice,'片名 配置 方案 参考 '+columns+' 获益点数','seq cfg label ref '+bd+' #wins',take('bd'))
 page('逐点','计费码量及参考质量','位数不含 SEI，计入模型信令。PSNR 沿用哈希已核对的 Current 重建。','片名 配置 方案 起点 帧 QP 帧率 总比特 kbps Current比特 Y_dB U_dB V_dB 载荷比特 额外信令 通过帧数','seq cfg label #start #frames #qp #fps #bits ~rate #ref_bits ~y ~u ~v #payload #header #checked',take('ctc'))
 page('QP分析','逐 QP 替换的 BD-rate','每行仅替换相应 QP 点。其它三点沿用参考。各行不可相加。','方案 参考 范围 QP 片数 '+columns,'label ref scope #qp #clips '+bd,take('qp_summary'))
 page('逐片QP','逐片、逐 QP 替换','仅替换一个实测点，完整曲线另见逐片页。','片名 配置 方案 参考 QP '+columns,'seq cfg label ref #qp '+bd,take('qp'))
 page('解码时间','6 个短窗的解码 CPU 时间','每点固定同核，预热后平衡顺序交替测量五轮。以中位数计算时间比。','片名 配置 QP 方案 CPU秒 最短 最长 对Current 对567 对PrismS 墙钟秒 每百万事件对567新增秒','seq cfg #qp label ~seconds ~minimum ~maximum %timepct %vs567 %vsPrismS ~wall ~perM',take('time_points'))
 page('时间汇总','逐点时间比等权','时间比 100% 表示和参考等时。汇总时间相除按原 CPU 时间隐式加权。','范围 方案 点数 对Current 对567 对PrismS 墙钟比 汇总时间相除 最差点','cfg label #n %timepct %vs567 %vsPrismS %wallpct %pooled %worst',take('time_summary'))
 page('计时原值','六点同核五轮和预热','cycle=0 仅预热，CPU 秒包括启动和载入模型。','配置 片名 QP 版本 CPU核 cycle 顺位 CPU秒 墙钟秒 通过帧数','cfg seq #qp label #core #cycle #order ~cpu ~wall #checked',take('times'))
 page('等概率通路','旁路事件转为概率行的实际比例','converted 为该位从常规旁路转入概率行的次数。','配置 片名 QP 版本 全部事件 旁路位 converted 转入比例','cfg seq #qp label #events #ep #converted %pct',take('ep'))
 page('BVI整数重放','BVI 35 条历史复核流的实际码量','按片源等权。正值表示多节省的百分点，分母为含 SEI 的原流比特。','方案 配置 片源 点数 对Current 对567 对PrismS 对PrismH 名义对PrismS 对A4 胜PrismS点 胜A4点','label cfg #clips #n %total %vs567 %vsPrismS %vsPrismH %ideal %vsA4 #beatPrismS #beatA4',take('bvi_charges'))
 page('BVI整数明细','BVI 冻结路径重新封装','正值有利。各项均以 BVI 原流比特为分母，不能外推到 BD-rate。','配置 序列 QP 方案 比特 载荷 对Current 对567 对PrismS 对PrismH 名义对PrismS 对A4','cfg seq #qp label #bits #payload %total %vs567 %vsPrismS %vsPrismH %ideal %vsA4',take('bvi_bits'))


 page('资源效率','相对同期 567 的收益效率','按 LB7 和 RAC 各自归一。额外时间以 Current 的 100% 为零点。参考包为统一紧凑估计。','配置 方案 BD率 解码时间 模型字节 单位时间效率 单位存储效率 3%等效解码 3%等效存储','cfg label %rate %time #model %value_time %value_fixed %limit3_time ~limit3_bytes',take('value567'))

 page('内存','统一固定存储估算与实际运行对象','单位为字节。模型总量含 567 紧凑基数。上边界单独分配，运行对象与模型不要相加。','方案 基数 核心模型 校准 空间参数 路由 总固定 路径状态 其余历史 上边界 对象','label #base #weights #cal #border #selector #fixed #counters #other_history #upper #object_extra',take('memory'))
 page('敏感性','每次删去一片后复算 BD-rate','每条曲线与指定参考直接积分，负值有利。','版本 配置 参考 片数 均值 最小 最大 获益片','label cfg ref #n %avg %lo %hi #win',take('stability'))
 page('逐点码量差','相对不同基线的实际单点码量','实际相对变化使用每行的参考比特数为分母。节省为参考减新方案。','片名 配置 QP 方案 参考 参考比特 测试比特 节省比特 相对变化','seq cfg #qp variant ref #ref_bits #new_bits #saved %pct',take('point_differences'))
 page('核验','版本身份及完整码流 SHA-256','每个点均由 DecoderApp 或独立解码原型实际读取。','片名 配置 QP 方案 标识 帧数 通过帧数 原流SHA256 当前流SHA256 解码程序SHA256','seq cfg #qp label identity #frames #checked source stream decoder',take('ctc'))
 page('程序布局','二进制实现对照','全部字节，text 和 rodata 来自 size -A 同名前缀分区求和，包含两版本的同一可执行程序。','轮次 文件 总字节 指令段 只读段 程序指纹','version file #bytes #text #rodata sha256',take('sections'))


 page('存储分配','两版紧凑记录','完整固定存储已经包含 567、原校准、位置、路径和在线更新。单位为字节。','版本 组数 索引 输入 联合记录 其余 核心 567 完整','label #slots #keys #inputs #record #remaining #net #base #fixed',take('layout'))
 page('名义容量','同一批短窗的名义概率码长节省','分母为 Current。D4 沿用历史名义量。','配置 片数 点数 567 A4 D4 PrismS PrismH Arc384 Arc512','cfg #clips #n %567 %A4 %D4 %PrismS %PrismH %Arc384 %Arc512',take('capacity'))
 page('实际增量','相对 PrismS 的新增贡献','正数为节省。采用 Current 的比特量归一，BVI 计 SEI，CTC 不计。','集合 配置 方案 点数 名义 载荷 文件 胜点 平局 最差 最佳','sample cfg label #n %gain %payload %file #win #ties %worst %best',take('fee_total'))
 page('逐点增量','相对 PrismS 的新增贡献','正数为节省。含附加信令。','集合 片名 配置 QP 方案 名义 载荷 文件 节省比特','sample seq cfg #qp label %gain %payload %file #delta',take('fee_points'))
 page('构成','Arc512 相对 Arc384 名义增量的来源','仅按固定历史上的概率码长分解。首帧与旁路属于两个不同分解。','集合 配置 点数 总量 首帧 后续 常规 旁路','sample cfg #n %cost %first %later %reg %ep',take('composition'))
 page('调用','实际访问和更新','平均字节只计输入向量、联合记录的读出、校准和所选写回。未计其他表。','集合 配置 模型 事件 活跃 路径 完成率 投影输入访问每bin 向量B每bin','sample cfg label #n #active #paths %terminal ~inputs_per_bin ~weight_bytes',take('load'))
 page('集中程度','按二阶代价排序','k50 至 k999 是达到相应代价累计比例所需的条数。该比例不代表编码收益。','类型 总行 观察行 k50 k90 k99 k999','bank #n #active #k50 #k90 #k99 #k999',take('cover'))
 page('读写分组','不同规模及度量下的开发损失','负为改善，正为损失。单位为 Current 文件量的百分点。','基础 分组 配置 源数 名义损失 首帧 常规 旁路 相对PrismS','parent mode cfg #clips %loss %first %reg %ep %vsS',take('first_avg'))
 page('精度','输入、更新与读出精度','按冻结前开发源汇总，负为改善。','基础 方案 配置 片源 名义损失 首帧 常规 旁路','parent mode cfg #clips %loss %first %reg %ep',take('precision_avg'))
 page('联合投影','在实际更新链内重拟合先验','负为改善。parent 表示去掉末端修正、保留在线校准的压缩基础相对 PrismS 的损失。','基础 方向 分组 同索引 位宽 维度 配置 点数 未补偿损失 恢复量 对PrismS 对PrismH','model key #k #tied #bits #width cfg #n %parent %save %loss %vsH',take('s2_avg'))
 page('同索引逐片','共享索引版的片源稳定性','负为改善。Arc384 对应 B384，Arc512 对应 A512。','基础 方向 片名 配置 点数 未补偿损失 恢复量 对PrismS 对PrismH','model key seq cfg #n %parent %save %loss %vsH',[r for r in take('s2_clips')if r['key']=='cover'and r['tied']=='1'])
 page('顺序敏感性','逐轮配对与逐次剔除','分母为 PrismS 的同核时间。每行逐次剔除一轮。','片名 配置 QP 版本 比例 均次中位 最低单轮 最高单轮 剔除最低 剔除最高','seq cfg #qp label %ratio %median_ratio %min_ratio %max_ratio %min_loo %max_loo',take('sensitivity'))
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