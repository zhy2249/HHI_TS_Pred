from nineteen import *
wk=work19;dist=pub19;srcdir=lab19;take=tab19;export=save19;tb=tb19
import style19 as cc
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
 order={'Gate19':0,'Wave18':1,'Pair17':3,'Sum512':4,'A4':5,'567':6}
 main=sorted([z for z in take('bd_summary')if z['ref']=='Current'],key=lambda x:(order[x['label']],['LB7','RAC','LBC','LBE'].index(x['scope'])))
 columns='Y U V 6∶1∶1';bd='%bd_y_pct %bd_u_pct %bd_v_pct %bd_611_pct'
 page('整体结果','相对重训练 Current 的短窗 BD-rate',notice,'方案 范围 片数 '+columns+' 获益片数 达3%片数 最差片 不计新增信令','label scope #clips '+bd+' #wins #target3 %worst %before_sps',main)
 page('直接对照','逐项重算基线差异','直接积分各自曲线。A4 为效率对照，567 为原工程对照。','方案 参考 范围 片数 '+columns+' 获益片数 最差片','label ref scope #clips '+bd+' #wins %worst',[z for z in take('bd_summary')if z['ref']!='Current'])
 page('逐片','每片独立四点 BD-rate',notice,'片名 配置 方案 参考 '+columns+' 获益点数','seq cfg label ref '+bd+' #wins',take('bd'))
 page('逐点','计费码量及参考质量','位数不含 SEI，计入模型信令。PSNR 沿用哈希已核对的 Current 重建。','片名 配置 方案 起点 帧 QP 帧率 总比特 kbps Current比特 Y_dB U_dB V_dB 载荷比特 额外信令 通过帧数','seq cfg label #start #frames #qp #fps #bits ~rate #ref_bits ~y ~u ~v #payload #header #checked',take('ctc'))
 page('QP分析','逐 QP 替换的 BD-rate','每行仅替换相应 QP 点。其它三点沿用参考。各行不可相加。','方案 参考 范围 QP 片数 '+columns,'label ref scope #qp #clips '+bd,take('qp_summary'))
 page('逐片QP','逐片、逐 QP 替换','仅替换一个实测点，完整曲线另见逐片页。','片名 配置 方案 参考 QP '+columns,'seq cfg label ref #qp '+bd,take('qp'))
 page('解码时间','6 个短窗的解码 CPU 时间','每点固定同核，预热后平衡顺序交替测量八轮。以中位数计算时间比。','片名 配置 QP 方案 CPU秒 最短 最长 对Current 对567 对Wave18 墙钟秒 每百万事件对567新增秒','seq cfg #qp label ~seconds ~minimum ~maximum %timepct %vs567 %vsWave18 ~wall ~perM',take('time_points'))
 page('时间汇总','逐点时间比等权','时间比 100% 表示和参考等时。汇总时间相除按原 CPU 时间隐式加权。','范围 方案 点数 对Current 对567 对Wave18 墙钟比 汇总时间相除 最差点','cfg label #n %timepct %vs567 %vsWave18 %wallpct %pooled %worst',take('time_summary'))
 page('计时原值','六点同核八轮和预热','cycle=0 仅预热，CPU 秒包括启动和载入模型。','配置 片名 QP 版本 CPU核 cycle 顺位 CPU秒 墙钟秒 通过帧数','cfg seq #qp label #core #cycle #order ~cpu ~wall #checked',take('times'))
 page('等概率通路','旁路事件转为概率行的实际比例','converted 为该位从常规旁路转入概率行的次数。','配置 片名 QP 版本 全部事件 旁路位 converted 转入比例','cfg seq #qp label #events #ep #converted %pct',take('ep'))
 page('BVI整数重放','BVI 35 条历史复核流的实际码量','按片源等权。正值表示多节省的百分点，分母为含 SEI 的原流比特。','方案 配置 片源 点数 对Current 对567 对Wave18 对Sum512 名义对Wave18 对A4 胜Wave18点 胜A4点','label cfg #clips #n %total %vs567 %vsWave18 %vsSum512 %ideal %vsA4 #beatWave18 #beatA4',take('bvi_charges'))
 page('BVI整数明细','BVI 冻结路径重新封装','正值有利。各项均以 BVI 原流比特为分母，不能外推到 BD-rate。','配置 序列 QP 方案 比特 载荷 对Current 对567 对Wave18 对Sum512 名义对Wave18 对A4','cfg seq #qp label #bits #payload %total %vs567 %vsWave18 %vsSum512 %ideal %vsA4',take('bvi_bits'))


 page('贡献分离','入口费用与后续状态传播','正数表示比 Wave18 多付的码量。select 仅计载荷，check 和 ctc 另给出计费文件差值。','集合 配置 片源 点数 触发占比 继续占比 其它行改变 更新次数比 名义 入口 后续 首帧 载荷 文件','sample cfg #clips #n %hit %continued %alter %updates %loss %direct %carried %first %payload %file',take('by_phase'))
 page('逐点传播','逐点使用相同语法路径','按各点 Current 比特归一。名义费用为入口与后续之和。','集合 配置 片名 QP 触发占比 继续占比 其它行改变 更新次数比 名义 入口 后续 首帧 载荷 文件','sample cfg seq #qp %hit %continued %alter %updates %loss %direct %carried %first %payload %file',take('phase_points'))
 page('方案比较','路径不可直接丢弃','开发集。读出与转移按相同入口规则比较，整链删除还会跳过后续输出。时间仅为预测部分。','配置 规则 入口 整链 继续 仅读出 整链删 限定终点 无输入 留转移 加空间 补算 预测时间','cfg cut %head %chain %resume %read %drop %terminal %no_input %early %spatial %escape %time',take('diagnosis'))
 page('频率','各任务的调用比例及名义贡献','相对 Current 与相对 Z4 分列。直接符号单列。','配置 任务 调用 入口 终点 对Current 对Z4 散度 相同行 每事件路径单元','cfg label %visits %first %end %wave %host %div %match ~cells',take('traffic'))
 page('预测计时','BVI 开发点的实际预测时间','固定同核，顺序交替。时间包含预测、更新及轨迹访问，未包含完整解码器。','方案 配置 点数 预测ns 参考ns 比值 删轮最低 删轮最高 更快轮数','code cfg #n ~ns ~base %pct %lower %upper #wins',take('timing_summary'))
 page('接口计时','保持码流的接口对照','同一份 Wave18 码流，未将这个改动叠入 Gate19。','编号 片名 配置 QP 原秒 新秒 时间比 更快轮数 删轮最低 删轮最高','#i seq cfg #qp ~base ~test %ratio #faster %low %high',take('Shared19_points'))
 page('资源效率','固定存储与额外时间的单位收益','按配置以同期 567 的收益除以单位额外成本归一。gain 为负 BD-rate 的相反数。','配置 方案 节码 时间 固定B 时间效率 存储效率 同效时间 同效字节','cfg label %gain %time #bytes %relative_time %relative_storage %equivalent_time ~equivalent_storage',take('efficiency'))
 page('片源敏感性','每次剔除一条序列','Gate19 对对应基线。负值为改善。','配置 参考 片数 平均 最低 最高 获益片数','cfg ref #points %avg %min_deleted %max_deleted #wins',take('stability'))
 page('时间敏感性','八轮同序号配对','分母为同期 Wave18 的 CPU 时间中位数。','配置 片名 QP 更快轮数 比值 删轮最低 删轮最高','cfg seq #qp #faster %pct %low %high',take('sensitivity'))
 page('完整性','码流及解码器身份','计入模型标识和头部。已逐帧核对重建结果。','片名 配置 QP 方案 标识 帧数 通过帧数 原流SHA256 当前流SHA256 解码程序SHA256','seq cfg #qp label identity #frames #checked source stream decoder',take('ctc'))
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