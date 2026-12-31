from twentyone import *
wk=work21;dist=pub21;srcdir=lab21;take=tab21;export=save21;tb=tb21
import style21 as cc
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
 order={k:i for i,k in enumerate(['Split21','Sum21','Share21','Thin21','Wave18','Pair17','Sum512','A4','567'])}
 main=sorted([z for z in take('bd_summary')if z['ref']=='Current'],key=lambda x:(order[x['label']],['LB7','RAC','LBC','LBE'].index(x['scope'])))
 columns='Y U V 6∶1∶1';bd='%bd_y_pct %bd_u_pct %bd_v_pct %bd_611_pct'
 page('整体结果','相对重训练 Current 的短窗 BD-rate',notice,'方案 范围 片数 '+columns+' 获益片数 达3%片数 最差片 不计新增信令','label scope #clips '+bd+' #wins #target3 %worst %before_sps',main)
 page('直接对照','逐项重算基线差异','直接积分各自曲线。A4 为效率对照，567 为原工程对照。','方案 参考 范围 片数 '+columns+' 获益片数 最差片','label ref scope #clips '+bd+' #wins %worst',[z for z in take('bd_summary')if z['ref']!='Current'])
 page('逐片','每片独立四点 BD-rate',notice,'片名 配置 方案 参考 '+columns+' 获益点数','seq cfg label ref '+bd+' #wins',take('bd'))
 page('逐点','计费码量及参考质量','位数不含 SEI，计入模型信令。PSNR 沿用哈希已核对的 Current 重建。','片名 配置 方案 起点 帧 QP 帧率 总比特 kbps Current比特 Y_dB U_dB V_dB 载荷比特 额外信令 通过帧数','seq cfg label #start #frames #qp #fps #bits ~rate #ref_bits ~y ~u ~v #payload #header #checked',take('ctc'))
 page('QP分析','逐 QP 替换的 BD-rate','每行仅替换相应 QP 点。其它三点沿用参考。各行不可相加。','方案 参考 范围 QP 片数 '+columns,'label ref scope #qp #clips '+bd,take('qp_summary'))
 page('逐片QP','逐片、逐 QP 替换','仅替换一个实测点，完整曲线另见逐片页。','片名 配置 方案 参考 QP '+columns,'seq cfg label ref #qp '+bd,take('qp'))
 page('解码时间','6 个短窗的解码 CPU 时间','每点固定同核，预热后平衡顺序交替测量七轮。以中位数计算时间比。','片名 配置 QP 方案 CPU秒 最短 最长 对Current 对567 对Wave18 墙钟秒 每百万事件对567新增秒','seq cfg #qp label ~seconds ~minimum ~maximum %timepct %vs567 %vsWave18 ~wall ~perM',take('time_points'))
 page('时间汇总','逐点时间比等权','时间比 100% 表示和参考等时。汇总时间相除按原 CPU 时间隐式加权。','范围 方案 点数 对Current 对567 对Wave18 墙钟比 汇总时间相除 最差点','cfg label #n %timepct %vs567 %vsWave18 %wallpct %pooled %worst',take('time_summary'))
 page('计时原值','六点同核七轮和预热','cycle=0 仅预热，CPU 秒包括启动和载入模型。','配置 片名 QP 版本 CPU核 cycle 顺位 CPU秒 墙钟秒 通过帧数','cfg seq #qp label #core #cycle #order ~cpu ~wall #checked',take('times'))
 page('等概率通路','旁路事件转为概率行的实际比例','converted 为该位从常规旁路转入概率行的次数。','配置 片名 QP 版本 全部事件 旁路位 converted 转入比例','cfg seq #qp label #events #ep #converted %pct',take('ep'))
 page('BVI整数重放','BVI 35 条历史复核流的实际码量','按片源等权。正值表示多节省的百分点，分母为含 SEI 的原流比特。','方案 配置 片源 点数 对Current 对567 对Wave18 对Sum512 名义对Wave18 对A4 胜Wave18点 胜A4点','label cfg #clips #n %total %vs567 %vsWave18 %vsSum512 %ideal %vsA4 #beatWave18 #beatA4',take('bvi_charges'))
 page('BVI整数明细','BVI 冻结路径重新封装','正值有利。各项均以 BVI 原流比特为分母，不能外推到 BD-rate。','配置 序列 QP 方案 比特 载荷 对Current 对567 对Wave18 对Sum512 名义对Wave18 对A4','cfg seq #qp label #bits #payload %total %vs567 %vsWave18 %vsSum512 %ideal %vsA4',take('bvi_bits'))


 page('直接增量','相同事件的费用变化','相对所列参考，正数表示节省。每项使用其本身的 Current 计费口径。','样本 配置 版本 参考 片数 点数 名义 首帧 其它 常规 旁路 载荷 文件 胜点','sample cfg label ref #clips #n %nominal %first %rest %reg %ep %payload %file #win',take('phase'))
 page('逐点增量','逐点费用与文件差异','check 和 ctc 分列。正数表示节省。','样本 配置 片名 QP 版本 参考 名义 载荷 文件 节省bit','sample cfg seq #qp label ref %nominal %payload %file #bits',take('phase_points'))
 page('交互','两种状态规则在不同基础表上的互补','full 和 reduced 为双小计加组偏置的额外节省，interaction 为后者减前者。对数交互方向相反。','集合 配置 片源 点数 完整基础表 精简基础表 交互 对数交互','sample cfg #clips #n %full %reduced %interaction %logratio',take('interaction'))
 page('逐点交互','固定路径四角比较','按同文件 Current 归一。对数交互不依赖共同分母。','集合 配置 片源 QP 完整基础表 精简基础表 交互 对数交互','sample cfg seq #qp %full %reduced %interaction %logratio',take('interaction_points'))
 page('频次','路径和事件计数','detail 与 unique 分别是 Split21 常规写回中差分非零及不同于总分的次数。后四列为相对 Wave18 改变输出行的事件个数。','集合 配置 片名 QP 事件 活动 路径 非零 不同 Sum21 Split21 Thin21 Share21','sample cfg seq #qp #n #active #paths #detail #unique #Sum21 #Split21 #Thin21 #Share21',take('exposure'))
 page('资源效率','相对 567 单位成本的收益','相同配置分别计算，时间以超过 Current 的部分为成本。','配置 方案 BD率 解码比 固定B 时间效率 存储效率 等效时间 等效字节','cfg label %bd %time #bytes %unit_time %unit_rom %goal_time ~goal_rom',take('value567'))
 page('固定存储','各项存储所用字节数','模型按紧凑布局计，运行对象还包含部分动态内存，二者不可相加。','方案 基表 权值等 辅助 空间 路径 分组 模型合计 计数器 其它历史 上边界 对象','label #base #weights #cal #border #selector #signs #fixed #counters #other_history #upper #object_extra',take('memory'))
 page('候选身份','两套基础模型与两种反馈布局','包含条件源码与控制文件 SHA-256。','版本 信令 结构 表数 基表B 全部B 更新文件 文件SHA256 生成头文件 头文件SHA256','name signal #form #tables #base #fixed mark control header syntax',take('cards'))
 page('编译结果','实际程序和只读段大小','同一 HHI 主程序，不等同于规范所需存储。','版本 大小 代码段 只读段 SHA256','label #size #code #rodata sha',take('sections'))
 page('片源敏感性','每次剔除一条片源','逐片 6∶1∶1，直接相对所列基线计算。','配置 方案 参考 片数 平均 最小 最大 获益','cfg label ref #clips %avg %lo %hi #wins',take('stability'))
 page('时间敏感性','七轮交替和逐轮剔除','分母是同期 Wave18。同轮更快次数来自进程 CPU 时间。','配置 片名 QP 版本 时间比 同轮更快 剔除最小 剔除最大','cfg seq #qp label %pct #faster %lo %hi',take('sensitivity'))
 page('八行系数','一个字节对精确恢复八行','每行的整数区间取交，取可行斜率中的一组 A B。','组 通道 A B 可行斜率数 k0 k1 k2 k3 k4 k5 k6 k7','#g #axis #a #b #choices #k0 #k1 #k2 #k3 #k4 #k5 #k6 #k7',take('pairs'))
 page('等价版时间','八条已有 BVI 码流','真实原生解码，分母为原 Wave18。','序号 片源 配置 QP 原秒 等价秒 比值 同轮更快 剔除最低 剔除最高','#i seq cfg #qp ~base ~test %ratio #faster %low %high',take('Line21_points'))
 page('初次假设','两个小计对当前与后续的独立价值','开发源正数为节省，载荷为固定事件路径上的整数计数。','配置 试验 流数 名义 载荷 首帧 其它 旁路 常规','cfg tag #n %nom %fee %first %later %ep %regular',take('grid_summary'))
 page('插值','分档到连续的变化','相对 Wave18。先验证 exact，再比较不断改变状态的版本。','方案 配置 点数 名义 载荷 片源最低 片源最高','tag cfg #n %gain %fee %lo %hi',take('lines_summary'))
 page('传播偏差','单次近似和同一参数重复使用的差别','按开发集总比特归一。此处为机制分析，与分片源等权不同。','版本 单次收益 单次代价 一阶量 路径代价 路径收益 实际线性项 实际KL 实际名义','tag %approx %block %linear %energy %tangent %score %kl %delta',take('gap_law'))
 page('路径拟合','完整路径的受限拟合','估计作用，是整数回放前的二次近似。','结构 误差来源 分配 幅度均值 最小 最大 训练 开发','name #feature choice ~avg ~low ~high %projection %dev',take('path_fit'))
 for key,name in [('law','局部拟合'),('shared','有序拟合')]:
  page(name,'开发集上的'+name,'正数表示比 Wave18 节省的百分点。片源等权。','配置 方案 点数 名义 载荷 首帧 其它 最小 最大 获益片源数','cfg tag #n %nom %fee %first %later %low %high #wins',take(key+'_summary'))
 page('组合','不同表预算下的更新方式','byte 相对 Wave18，gain 相对同一套表的旧转移，正数表示节省。','配置 原表索引 更新方式 固定B 名义 载荷 同表增量 交互 胜片源数','cfg base name #bytes %nominal %byte %gain %interaction #cases',take('mix_summary'))
 page('核验','全部原生记录','实际重建与原始参考逐帧一致。','片名 配置 QP 方案 标识 帧数 通过帧数 原流SHA256 当前流SHA256 解码程序SHA256','seq cfg #qp label identity #frames #checked source stream decoder',take('ctc'))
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