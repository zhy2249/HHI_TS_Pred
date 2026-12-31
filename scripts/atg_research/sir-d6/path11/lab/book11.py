from eleven import *
wk=work11;dist=pub11;srcdir=lab11;take=tab11;export=save11;tb=tb11
import style11 as cc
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
 order={'Pulse8':0,'Pulse4':1,'Scale8':2,'Scale4':3,'A4':4,'567':5}
 main=sorted([z for z in take('bd_summary')if z['ref']=='Current'],key=lambda x:(order[x['label']],['LB7','RAC','LBC','LBE'].index(x['scope'])))
 columns='Y U V 6∶1∶1';bd='%bd_y_pct %bd_u_pct %bd_v_pct %bd_611_pct'
 page('整体结果','相对重训练 Current 的短窗 BD-rate',notice,'方案 范围 片数 '+columns+' 获益片数 达3%片数 最差片 不计新增信令','label scope #clips '+bd+' #wins #target3 %worst %before_sps',main)
 page('直接对照','逐项重算基线差异','直接积分各自曲线。A4 为效率对照，567 为原工程对照。','方案 参考 范围 片数 '+columns+' 获益片数 最差片','label ref scope #clips '+bd+' #wins %worst',[z for z in take('bd_summary')if z['ref']!='Current'])
 page('逐片','每片独立四点 BD-rate',notice,'片名 配置 方案 参考 '+columns+' 获益点数','seq cfg label ref '+bd+' #wins',take('bd'))
 page('逐点','计费码量及参考质量','位数不含 SEI，计入模型信令。PSNR 沿用哈希已核对的 Current 重建。','片名 配置 方案 起点 帧 QP 帧率 总比特 kbps Current比特 Y_dB U_dB V_dB 载荷比特 额外信令 通过帧数','seq cfg label #start #frames #qp #fps #bits ~rate #ref_bits ~y ~u ~v #payload #header #checked',take('ctc'))
 page('QP分析','逐 QP 替换的 BD-rate','每行仅替换相应 QP 点。其它三点沿用参考。各行不可相加。','方案 参考 范围 QP 片数 '+columns,'label ref scope #qp #clips '+bd,take('qp_summary'))
 page('逐片QP','逐片、逐 QP 替换','仅替换一个实测点，完整曲线另见逐片页。','片名 配置 方案 参考 QP '+columns,'seq cfg label ref #qp '+bd,take('qp'))
 page('解码时间','6 个短窗的解码 CPU 时间','每点固定同核，预热后平衡顺序交替测量五轮。以中位数计算时间比。','片名 配置 QP 方案 CPU秒 最短 最长 对Current 对567 对Scale8 墙钟秒 每百万事件对567新增秒','seq cfg #qp label ~seconds ~minimum ~maximum %timepct %vs567 %vsScale8 ~wall ~perM',take('time_points'))
 page('时间汇总','逐点时间比等权','时间比 100% 表示和参考等时。汇总时间相除按原 CPU 时间隐式加权。','范围 方案 点数 对Current 对567 对Scale8 墙钟比 汇总时间相除 最差点','cfg label #n %timepct %vs567 %vsScale8 %wallpct %pooled %worst',take('time_summary'))
 page('计时原值','六点同核五轮和预热','cycle=0 仅预热，CPU 秒包括启动和载入模型。','配置 片名 QP 版本 CPU核 cycle 顺位 CPU秒 墙钟秒 通过帧数','cfg seq #qp label #core #cycle #order ~cpu ~wall #checked',take('times'))
 page('等概率通路','旁路事件转为概率行的实际比例','converted 为该位从常规旁路转入概率行的次数。','配置 片名 QP 版本 全部事件 旁路位 converted 转入比例','cfg seq #qp label #events #ep #converted %pct',take('ep'))
 page('BVI整数重放','BVI 35 条历史复核流的实际码量','按片源等权。正值表示多节省的百分点，分母为含 SEI 的原流比特。','方案 配置 片源 点数 对Current 对567 对Scale8 名义对Scale8 对A4 胜Scale8点 胜A4点','label cfg #clips #n %total %vs567 %vsScale8 %ideal %vsA4 #beatScale8 #beatA4',take('bvi_charges'))
 page('BVI整数明细','BVI 冻结路径重新封装','正值有利。各项均以 BVI 原流比特为分母，不能外推到 BD-rate。','配置 序列 QP 方案 比特 载荷 对Current 对567 对Scale8 名义对Scale8 对A4','cfg seq #qp label #bits #payload %total %vs567 %vsScale8 %ideal %vsA4',take('bvi_bits'))


 page('资源效率','相对同期 567 的收益效率','按 LB7 和 RAC 各自归一。额外时间以 Current 的 100% 为零点。参考包为统一紧凑估计。','配置 方案 BD率 解码时间 模型字节 单位时间效率 单位存储效率 3%等效解码 3%等效存储','cfg label %rate %time #model %value_time %value_fixed %limit3_time ~limit3_bytes',take('value567'))

 page('内存','统一固定存储估算与实际运行对象','单位为字节。模型总量含 567 紧凑基数。上边界单独分配，运行对象与模型不要相加。','方案 基数 核心模型 校准 空间参数 路由 总固定 路径状态 其余历史 上边界 对象','label #base #weights #cal #border #selector #fixed #counters #other_history #upper #object_extra',take('memory'))
 page('费用来源','相对 Scale8 的名义、载荷和文件节省','正数表示节省，分母为 Current 总比特。CTC 不含 SEI，BVI 包含 SEI。whole 直接与 Current 比较。','范围 版本 配置 片数 点数 名义 首帧 后续 载荷 文件 对Current 胜点 平点','sample label cfg #clips #n %gain %first %later %payload %file %whole #win #ties',take('fee_total'))
 page('分支','增量收费位置','沿用完整状态历史，只是增量出现的位置。正数为相对 Scale8 的节省。','范围 配置 版本 分支 增量 首帧','sample cfg label unit %gain %initial',take('task_gain'))
 page('测量负担','访问和活跃路径','公共 567 成本未扣除，表中记录的是附加路径机制的逻辑访问。','样本 配置 片源 QP 方案 事件 路径 读取 写入 差量 交互 饱和 每事件读','sample cfg seq #qp label #n #paths #read #write #axis #mix #sat ~avg',take('traffic'))
 page('高容量对照','相同窗口的 567、A4 与 D4 名义费用','D4 沿用历史同窗口记录。均为名义节省，未混入 BD-rate。','方案 配置 片数 点数 567 A4 D4 Scale8 候选','label cfg #clips #n %567 %A4 %D4 %Scale8 %candidate',take('capacity8'))
 page('敏感性','每次删去一片后复算 BD-rate','每条曲线与指定参考直接积分，负值有利。','版本 配置 参考 片数 均值 最小 最大 获益片','label cfg ref #n %avg %lo %hi #win',take('stability'))
 page('逐点码量差','相对不同基线的实际单点码量','实际相对变化使用每行的参考比特数为分母。节省为参考减新方案。','片名 配置 QP 方案 参考 参考比特 测试比特 节省比特 相对变化','seq cfg #qp variant ref #ref_bits #new_bits #saved %pct',take('point_differences'))
 page('核验','版本身份及完整码流 SHA-256','每个点均由 DecoderApp 或独立解码原型实际读取。','片名 配置 QP 方案 标识 帧数 通过帧数 原流SHA256 当前流SHA256 解码程序SHA256','seq cfg #qp label identity #frames #checked source stream decoder',take('ctc'))
 page('程序布局','二进制实现对照','全部字节，text 和 rodata 来自 size -A 同名前缀分区求和，包含两版本的同一可执行程序。','轮次 文件 总字节 指令段 只读段 程序指纹','version file #bytes #text #rodata sha256',take('sections'))
 page('配置差异','相同 Class C 与内容范围的差异','后三项为两种短窗结果的算术差，只用于衡量差距。共同片名的起点和帧数不同。','方案 LB七片 LB四片C LB三片E RA四片C 同名片差 范围差 总差距','label %lb %c %e %ra %common %mix %gap',take('split'))
 page('结构消融','关闭或替换先前校准','四个开发源，实际整数行的名义节省。01 关闭旧校准。','编号 配置 流数 片源 常规 系数 旁路 首帧 整体 获益流 获益片源','z cfg #n #clips %regular %level %ep %first %total #wins #positive',take('probe_select_score'))
 page('固定反馈训练','重训时预先扣除后续校准的影响','同一初始化的第十三轮对照。正值表示节省的百分点。','配置 片名 QP 整体 常规 系数 旁路','cfg seq #qp %bits %control %coeff %ep',take('teacher_points'))
 page('分段估计','每 256 个同类事件作一次响应预测','二阶诊断，输入按片源分离。各方向只取已经结束的同类段。','编号 特征 保留率 收缩方式 秩 配置 流数 片源 线性项 二次项 估计增量','k key ~decay cut #r cfg #n #clips %num %den %gain',take('rank_test'))
 page('遗忘时间','单个记忆长度的对照','每个事件都更新，二阶估计。时间为同类事件数。','表示 正则 时间 配置 流数 片源 信号 曲率 净改善 半强度','key ~lam #time cfg #n #clips %signal %cost %gain %half',take('predict_score'))
 page('通道','去掉旧模块后还可回收多少','off 0 保留，1 移除原校准，3 同时移除路径表。own 是恢复量，net 已扣除损失。','编号 off 表示 时间 正则 配置 片源 损失 恢复 净改善','id #off part #time ~lam cfg #clips %loss %own %net',take('ablation'))
 page('映射','整数实现与反馈位置','z 是当前试验编号。off 1 时替换旧校准。span 为更新间隔的二进对数。','编号 off 通道 伸缩 span 位置 补偿 配置 常规 系数 旁路 整体 获益点','z #off #idx #power #span #route #correct cfg %regular %level %ep %total #wins',take('joint_compare'))
 page('共享选择','两组特征在同一通道内竞争','choices 为 2 时读写同一分量，为 4 时允许相互交叉。估计增量以 Current 总码量为分母。','拟合 代号 选择数 正则 交叉 历史输入 原标量 配置 线性项 二次项 净改善','training #mode #choices ~ridge #cross #xz #zz cfg %num %den %net',take('route'))
 for tag,label in [('trial','宽度对照'),('fused','选择对照'),('quick','整数冻结')]:
  page(label,'拟合外四片开发集的名义费用','tiny 1 指 Scale4，shift 指更新间隔的二进对数。正为相对 Scale8 的节省百分点。','代号 tiny shift 配置 点数 获益点 获益片 常规 系数 旁路 整体 最低片 最高片','code #tiny #shift cfg #n #wins #positive %regular %level %ep %total %min_clip %max_clip',take(tag+'_score'))
 page('紧凑权值','新增定向校准表','实际文件含尾数、指数和任务选择位图，weight 只统计尾数。','代号 尾数 指数 位图 总字节 最大绝对权值 平方误差 指纹','tag #weight #exp #mask #total #max_w #error sha',take('precision'))
 page('标量一致性','BVI 标量和 SIMD 逐事件验证','saturated 按坐标写入统计，peak 是第二次点积的最大绝对值。','阶段 方案 流数 帧数 事件 激活 路径 发布 选择历史 通道次数 限幅 饱和 峰值','part label #streams #frames #events #active #path #published #selected #features #clipped #saturated #peak',take('sync'))
 page('读写计数','事件加权的调用密度','per_bin 只含继承的路径计数器。changed 比较新增校准与其内部行。','阶段 配置 方案 总事件 参与 更新次数 路径读数 每事件更新 行改变 参与比例','sample cfg label #n #active #published ~per_bin ~publication #changed ~active_frac',take('load'))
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