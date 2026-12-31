from nine import *
wk=work9;dist=pub9;srcdir=lab9;take=tab9;export=save9;tb=tb9
import style9 as cc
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
 order={'Flow8':0,'Flow4':1,'Proj4':2,'Edge4':3,'A4':4,'567':5}
 main=sorted([z for z in take('bd_summary')if z['ref']=='Current'],key=lambda x:(order[x['label']],['LB7','RAC','LBC','LBE'].index(x['scope'])))
 columns='Y U V 6∶1∶1';bd='%bd_y_pct %bd_u_pct %bd_v_pct %bd_611_pct'
 page('整体结果','相对重训练 Current 的短窗 BD-rate',notice,'方案 范围 片数 '+columns+' 获益片数 达3%片数 最差片 不计新增信令','label scope #clips '+bd+' #wins #target3 %worst %before_sps',main)
 page('直接对照','逐项重算基线差异','直接积分各自曲线。A4 为效率对照，567 为原工程对照。','方案 参考 范围 片数 '+columns+' 获益片数 最差片','label ref scope #clips '+bd+' #wins %worst',[z for z in take('bd_summary')if z['ref']!='Current'])
 page('逐片','每片独立四点 BD-rate',notice,'片名 配置 方案 参考 '+columns+' 获益点数','seq cfg label ref '+bd+' #wins',take('bd'))
 page('逐点','计费码量及参考质量','位数不含 SEI，计入模型信令。PSNR 沿用哈希已核对的 Current 重建。','片名 配置 方案 起点 帧 QP 帧率 总比特 kbps Current比特 Y_dB U_dB V_dB 载荷比特 额外信令 通过帧数','seq cfg label #start #frames #qp #fps #bits ~rate #ref_bits ~y ~u ~v #payload #header #checked',take('ctc'))
 page('QP分析','逐 QP 替换的 BD-rate','每行仅替换相应 QP 点。其它三点沿用参考。各行不可相加。','方案 参考 范围 QP 片数 '+columns,'label ref scope #qp #clips '+bd,take('qp_summary'))
 page('逐片QP','逐片、逐 QP 替换','仅替换一个实测点，完整曲线另见逐片页。','片名 配置 方案 参考 QP '+columns,'seq cfg label ref #qp '+bd,take('qp'))
 page('解码时间','6 个短窗的解码 CPU 时间','每点固定同核，预热后平衡顺序交替测量五轮。以中位数计算时间比。','片名 配置 QP 方案 CPU秒 最短 最长 对Current 对567 对Proj4 墙钟秒 每百万事件对567新增秒','seq cfg #qp label ~seconds ~minimum ~maximum %timepct %vs567 %vsProj4 ~wall ~perM',take('time_points'))
 page('时间汇总','逐点时间比等权','时间比 100% 表示和参考等时。汇总时间相除按原 CPU 时间隐式加权。','范围 方案 点数 对Current 对567 对Proj4 墙钟比 汇总时间相除 最差点','cfg label #n %timepct %vs567 %vsProj4 %wallpct %pooled %worst',take('time_summary'))
 page('计时原值','六点同核五轮和预热','cycle=0 仅预热，CPU 秒包括启动和载入模型。','配置 片名 QP 版本 CPU核 cycle 顺位 CPU秒 墙钟秒 通过帧数','cfg seq #qp label #core #cycle #order ~cpu ~wall #checked',take('times'))
 page('等概率通路','旁路事件转为概率行的实际比例','converted 为该位从常规旁路转入概率行的次数。','配置 片名 QP 版本 全部事件 旁路位 converted 转入比例','cfg seq #qp label #events #ep #converted %pct',take('ep'))
 page('BVI整数重放','BVI 35 条历史复核流的实际码量','按片源等权。正值表示多节省的百分点，分母为含 SEI 的原流比特。','方案 配置 片源 点数 对Current 对567 对Proj4 名义对Proj4 对A4 胜Proj4点 胜A4点','label cfg #clips #n %total %vs567 %vsProj4 %ideal %vsA4 #beatProj4 #beatA4',take('bvi_charges'))
 page('BVI整数明细','BVI 冻结路径重新封装','正值有利。各项均以 BVI 原流比特为分母，不能外推到 BD-rate。','配置 序列 QP 方案 比特 载荷 对Current 对567 对Proj4 名义对Proj4 对A4','cfg seq #qp label #bits #payload %total %vs567 %vsProj4 %ideal %vsA4',take('bvi_bits'))


 page('资源效率','相对同期 567 的收益效率','按 LB7 和 RAC 各自归一。额外时间以 Current 的 100% 为零点。参考包为统一紧凑估计。','配置 方案 BD率 解码时间 模型字节 单位时间效率 单位存储效率 3%等效解码 3%等效存储','cfg label %rate %time #model %value_time %value_fixed %limit3_time ~limit3_bytes',take('value567'))

 page('内存','统一固定存储估算与实际运行对象','单位为字节。模型总量含 567 紧凑基数。上边界单独分配，运行对象与模型不要相加。','方案 基数 核心模型 校准 空间参数 路由 总固定 路径状态 其余历史 上边界 对象','label #base #weights #cal #border #selector #fixed #counters #other_history #upper #object_extra',take('memory'))
 page('费用来源','相对 Proj4 的名义、载荷和文件节省','正数表示节省，分母为 Current 总比特。CTC 不含 SEI，BVI 包含 SEI。whole 直接与 Current 比较。','范围 版本 配置 片数 点数 名义 首帧 后续 载荷 文件 对Current 胜点 平点','sample label cfg #clips #n %gain %first %later %payload %file %whole #win #ties',take('fee_total'))
 page('分支','增量收费位置','沿用完整状态历史，只是增量出现的位置。正数为相对 Proj4 的节省。','范围 配置 版本 分支 增量 首帧','sample cfg label unit %gain %initial',take('task_gain'))
 page('测量负担','访问和活跃路径','公共 567 成本未扣除，表中记录的是附加路径机制的逻辑访问。','样本 配置 片源 QP 方案 事件 路径 读取 写入 差量 交互 饱和 每事件读','sample cfg seq #qp label #n #paths #read #write #axis #mix #sat ~avg',take('traffic'))
 page('后续影响','各坐标一次写入对未来的影响','曲率加权的线性化导数平方和。immediate 为下一完整路径的占比，不能视为码率节省。','样本 坐标 下一路径 折扣未来 全部未来 本坐标占比 一步占比 活跃更新入口','part #coord ~read1 ~read075 ~readall %fraction %immediate #coverage',take('depth'))
 page('压紧对照','同初始化池的简化前后','数值距离、仅下一次与完整后续的读出对照。正数是开发集名义节省，均相对 Proj4。','版本 配置 点数 节省 结构 系数 旁路 行变化 胜点','model cfg #n %bits %control %coeff %ep %changed #win',take('matched_score'))
 page('反馈比较','六种更新方式','T16_结构号_轮次_反馈倍率。倍率 128 表示使用训练方案，0 表示冻结参数后关掉新增写入。','版本 配置 点数 名义增量 结构 系数 旁路 改行比 胜点','model cfg #n %bits %control %coeff %ep %changed #win',take('final_score'))
 page('读出比较','读出与后继更新的联合模型','D16_编号_轮次_方式。128 为正常，0 为关闭写回，−1 为关闭条件读出。','版本 配置 点数 名义增量 结构 系数 旁路 改行比 胜点','model cfg #n %bits %control %coeff %ep %changed #win',take('project_score'))
 page('写入压紧','相同 D6 网络的不同写入表示','D6exact 作为未压紧参照。shift 为只量化偏置，数值为相对 Proj4 的名义节省。','版本 配置 点数 节省 结构 系数 旁路 改行比 胜点','model cfg #n %bits %control %coeff %ep %changed #win',take('joint9_score'))
 page('候选选择','压紧后直接读取的原型','F80P4 和 F40P4 分别为 Flow8 和 Flow4。按开发源平均相对 Proj4 的名义节省。','版本 配置 点数 节省 结构 系数 旁路 改行比 胜点','model cfg #n %bits %control %coeff %ep %changed #win',take('packed_score'))
 page('留出消融','35 个历史复核流的名义对照','先用相同权值关闭两个用途，再分别对照重新训练和压紧。正值为对应增量节省。','配置 输入 片源 仅读 仅写 联合 交互 对单写重训 压紧影响 对普通压紧 对Proj4','cfg #n #clips %read %write %both %joint %vs_independent %compressed %vs_ordinary %vsProj4',take('effects'))
 page('逐流消融','Flow8 的效果归因','对单写重训采用双方压紧前的权值。压紧只改变写入值。','配置 片源 QP 仅读 仅写 联合 交互 对单写重训 压紧影响 对普通压紧 对Proj4','cfg seq #qp %read %write %both %joint %vs_independent %compressed %vs_ordinary %vsProj4',take('isolated'))
 page('高容量对照','相同窗口的 567、A4 与 D4 名义费用','D4 沿用历史同窗口记录。均为名义节省，未混入 BD-rate。','方案 配置 片数 点数 567 A4 D4 Proj4 候选','label cfg #clips #n %567 %A4 %D4 %Proj4 %candidate',take('capacity8'))
 page('敏感性','每次删去一片后复算 BD-rate','每条曲线与指定参考直接积分，负值有利。','版本 配置 参考 片数 均值 最小 最大 获益片','label cfg ref #n %avg %lo %hi #win',take('stability'))
 page('逐点码量差','相对不同基线的实际单点码量','实际相对变化使用每行的参考比特数为分母。节省为参考减新方案。','片名 配置 QP 方案 参考 参考比特 测试比特 节省比特 相对变化','seq cfg #qp variant ref #ref_bits #new_bits #saved %pct',take('point_differences'))
 page('核验','版本身份及完整码流 SHA-256','每个点均由 DecoderApp 或独立解码原型实际读取。','片名 配置 QP 方案 标识 帧数 通过帧数 原流SHA256 当前流SHA256 解码程序SHA256','seq cfg #qp label identity #frames #checked source stream decoder',take('ctc'))
 page('内核时间','直接实现与通用解释器同模型对照','8 条 BVI 开发流。单位为每事件 CPU 纳秒，按流等权。不代表完整编解码。','模型 形式 每事件ns 对本模型解释器 对直接Proj4 对原Proj4','model form ~ns %vs_own %vs_direct %vs_original',take('kernel_all'))
 page('内核逐点','同核六轮中位数','从同一模型实现的预测行摘要检查等价性。','片源 配置 QP 模型 实现 每事件ns 对本模型解释器 对直接Proj4 对原Proj4','seq cfg #qp model form ~ns %vs_own %vs_direct %vs_original',take('kernel_points'))
 page('程序布局','二进制实现对照','全部字节，text 和 rodata 来自 size -A 同名前缀分区求和，包含两版本的同一可执行程序。','轮次 文件 总字节 指令段 只读段 程序指纹','version file #bytes #text #rodata sha256',take('sections'))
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
