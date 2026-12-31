from eight import *
wk=work8;dist=pub8;srcdir=lab8;take=tab8;export=save8;tb=tb8;tb=db
import style8 as cc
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
 order={'Proj4':0,'Proj1':1,'Edge4':2,'Fold16':3,'A4':4,'567':5}
 main=sorted([z for z in take('bd_summary')if z['ref']=='Current'],key=lambda x:(order[x['label']],['LB7','RAC','LBC','LBE'].index(x['scope'])))
 columns='Y U V 6∶1∶1';bd='%bd_y_pct %bd_u_pct %bd_v_pct %bd_611_pct'
 page('整体结果','相对重训练 Current 的短窗 BD-rate',notice,'方案 范围 片数 '+columns+' 获益片数 达3%片数 最差片 不计新增信令','label scope #clips '+bd+' #wins #target3 %worst %before_sps',main)
 page('直接对照','逐项重算基线差异','直接积分各自曲线。A4 为效率对照，567 为原工程对照。','方案 参考 范围 片数 '+columns+' 获益片数 最差片','label ref scope #clips '+bd+' #wins %worst',[z for z in take('bd_summary')if z['ref']!='Current'])
 page('逐片','每片独立四点 BD-rate',notice,'片名 配置 方案 参考 '+columns+' 获益点数','seq cfg label ref '+bd+' #wins',take('bd'))
 page('逐点','计费码量及参考质量','位数不含 SEI，计入模型信令。PSNR 沿用哈希已核对的 Current 重建。','片名 配置 方案 起点 帧 QP 帧率 总比特 kbps Current比特 Y_dB U_dB V_dB 载荷比特 额外信令 通过帧数','seq cfg label #start #frames #qp #fps #bits ~rate #ref_bits ~y ~u ~v #payload #header #checked',take('ctc'))
 page('QP分析','逐 QP 替换的 BD-rate','每行仅替换相应 QP 点。其它三点沿用参考。各行不可相加。','方案 参考 范围 QP 片数 '+columns,'label ref scope #qp #clips '+bd,take('qp_summary'))
 page('逐片QP','逐片、逐 QP 替换','仅替换一个实测点，完整曲线另见逐片页。','片名 配置 方案 参考 QP '+columns,'seq cfg label ref #qp '+bd,take('qp'))
 page('解码时间','6 个短窗的解码 CPU 时间','每点固定同核，预热后平衡顺序交替测量五轮。以中位数计算时间比。','片名 配置 QP 方案 CPU秒 最短 最长 对Current 对567 对Edge4 墙钟秒 每百万事件对567新增秒','seq cfg #qp label ~seconds ~minimum ~maximum %timepct %vs567 %vsEdge4 ~wall ~perM',take('time_points'))
 page('时间汇总','逐点时间比等权','时间比 100% 表示和参考等时。汇总时间相除按原 CPU 时间隐式加权。','范围 方案 点数 对Current 对567 对Edge4 墙钟比 汇总时间相除 最差点','cfg label #n %timepct %vs567 %vsEdge4 %wallpct %pooled %worst',take('time_summary'))
 page('计时原值','六点同核五轮和预热','cycle=0 仅预热，CPU 秒包括启动和载入模型。','配置 片名 QP 版本 CPU核 cycle 顺位 CPU秒 墙钟秒 通过帧数','cfg seq #qp label #core #cycle #order ~cpu ~wall #checked',take('times'))
 page('等概率通路','旁路事件转为概率行的实际比例','converted 为该位从常规旁路转入概率行的次数。','配置 片名 QP 版本 全部事件 旁路位 converted 转入比例','cfg seq #qp label #events #ep #converted %pct',take('ep'))
 page('BVI整数重放','BVI 35 条历史复核流的实际码量','按片源等权。正值表示多节省的百分点，分母为含 SEI 的原流比特。','方案 配置 片源 点数 对Current 对567 对Edge4 名义对Edge4 对A4 胜Edge4点 胜A4点','label cfg #clips #n %total %vs567 %vsEdge4 %ideal %vsA4 #beatEdge4 #beatA4',take('bvi_charges'))
 page('BVI整数明细','BVI 冻结路径重新封装','正值有利。各项均以 BVI 原流比特为分母，不能外推到 BD-rate。','配置 序列 QP 方案 比特 载荷 对Current 对567 对Edge4 名义对Edge4 对A4','cfg seq #qp label #bits #payload %total %vs567 %vsEdge4 %ideal %vsA4',take('bvi_bits'))


 page('资源效率','相对同期 567 的收益效率','按 LB7 和 RAC 各自归一。额外时间以 Current 的 100% 为零点。参考包为统一紧凑估计。','配置 方案 BD率 解码时间 模型字节 单位时间效率 单位存储效率 3%等效解码 3%等效存储','cfg label %rate %time #model %value_time %value_fixed %limit3_time ~limit3_bytes',take('value567'))
 page('内存','全部固定参数、动态计数器和边界存储','单位 B。567 基数 22235 为同格式估算。对象大小含模型及对齐，数组动态分配另计。','方案 基数 继承权值 校准 边界参数 新路由 紧凑总量 路径状态 其余历史 上边界 对象 其中路由对象','label #base #weights #cal #border #selector #fixed #counters #other_history #upper #object_extra #selector_obj',take('memory'))
 page('费用归因','相对 Edge4 的新增节省','正值为节省的百分点。CTC 分母为去除 SEI 的 Current，BVI 为原文件总长。whole 为对 Current 同点码量。','数据 方案 配置 片数 点数 名义 首帧名义 后续名义 载荷 文件 对Current 获益点 持平点','sample label cfg #clips #n %gain %first %later %payload %file %whole #win #ties',take('fee_total'))
 page('逐片费用','新增收益在时间上的分布','first 和 later 计名义增量，file 计真实文件差额。均对 Edge4。','数据 配置 片源 方案 名义 首帧 后续 载荷 文件 对Current','sample cfg seq label %gain %first %later %payload %file %whole',take('fee_clips'))
 page('分支','按实际发生位置归因','保留完整反馈历史。收费位置不能直接解释为独立使能收益。','数据 配置 方案 任务 增量 首帧贡献','sample cfg label unit %gain %initial',take('task_gain'))
 page('调用','每点路径状态开销','读与写分别计。axis 为单项差异，mix 为交互差异。','数据 配置 片名 QP 方案 事件 路径 读 写 单项 交互 限幅边界 均读','sample cfg seq #qp label #n #paths #read #write #axis #mix #sat ~avg',take('traffic'))
 page('独立消融','BVI 留出样本的同资源消融','正数为名义节省。固定权值屏蔽与相同预算重新选择是两种不同对照。','方案 配置 片源 点数 单项 纯交互 合用 协同 加入交互 对普通重选 对单项重选','label cfg #clips #n %single %cycle %both %interaction %addcycle %over_cell %over_haar',take('ablate_summary'))
 page('消融明细','冻结后 35 流的对照结果','单项和纯交互各自相对于同时关闭两类投影的版本。','配置 片源 QP 方案 单项 纯交互 合用 协同 加入交互 对普通重选 对单项重选','cfg seq #qp label %single %cycle %both %interaction %addcycle %over_cell %over_haar',take('ablate_points'))
 page('定额分配','开发集同资源试算','span 44 为普通地址，48 加单项对比，52 加交互。增量对 Edge4。','编号 预算 访问上限 模型空间 配置 名义增量 平均读 投影读 交互读 胜点 对普通重选','id #bytes #cap #span cfg %gain ~visits ~ratio ~joint #win %extra',take('fit_summary'))
 page('正交分解','开发集固定路径的差异投影','比较静态和在线、正交和简单正负号。费用按真实概率行计算，尚未写出码流。','方式 配置 增量 二次估计 系数贡献 胜点 最差点 最好点','op cfg %gain %quad %coef #wins %low %high',take('contrast_roll'))
 page('原上下文','Edge4 上下文更新八点筛查','每配置四片源，每片一个 QP。正值是相对 Edge4 的名义节省，未计入正式候选。','方案 配置 点数 对基础行 对567行 完整收益 基础变化率 最终变化率 胜点','mode cfg #n %raw %prior %gain %ulevel %flip #win',take('ctx_roll'))
 page('替代性','原慢窗与独立差值状态的重叠','前四列作用对同时关闭的参考。替代量为仅慢窗相对 Edge4。','片源 配置 QP 差值 慢窗 合用 交互 新增 替代','seq cfg #qp %offset %slow %both %interaction %extra %substitute',take('ctx_overlap'))
 page('旧模型对照','相同 44 短窗的名义节省','D4 只复用同窗口的历史预测费用。这里均按 Current 比特归一，不是 BD-rate。','方案 配置 点数 567 A4 D4 Edge4 本次候选','label cfg #n %567 %A4 %D4 %Edge4 %candidate',take('capacity8'))
 page('稳定性','每次去掉一片后重新计算均值','直接计算各参考的四点 BD-rate，再按片名等权进行留一分析。','方案 配置 参考 片数 均值 最低值 最高值 获益片数','label cfg ref #n %avg %lo %hi #win',take('stability'))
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
