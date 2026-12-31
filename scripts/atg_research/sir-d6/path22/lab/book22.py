from twentytwo import *
wk=work21;dist=pub21;srcdir=lab21;take=tab21;export=save21;tb=tb21
import style22 as cc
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

 main=[a for a in tab21('bd_summary')if a['label']in ['Split21','567']and a['ref']=='Current']
 main.sort(key=lambda u:(u['label']=='567',['LB7','RAC','LBC','LBE'].index(u['scope'])))
 bd='%bd_y_pct %bd_u_pct %bd_v_pct %bd_611_pct'
 page('收益','冻结四点与等价实现','Split21 与 Fuse22 读取同一码流。LB 七片与 RA 四片 C 等权，负数代表节省。','版本 范围 片数 Y U V 6∶1∶1','label scope #clips '+bd,main)
 page('解码时间','主窗原生计时','同核交替十轮，预热未计入。较快次数以同轮 Split21 为参考。','配置 实现 点数 对Current 对567 对Split21 最慢点 较快次数 删除一轮最小比 删除一轮最大比','cfg label #points %time %vs567 %vs21 %slowest #wins %pairedMin %pairedMax',tab22('times'))
 page('资源目标','以实验 567 为基准的单位收益','所用 BD-rate 节省比例取正值。模型大小包括参数和必要控制数据。','配置 实现 参考曲线 节省 固定B 时间 单位额外时间收益 单位存储收益 追平时间 追平存储B','cfg label curve %gain #rom %time %unitTime %unitStorage %timeLimit ~storageLimit',tab22('efficiency'))
 page('六点计时','逐点 CPU 时间','对照为同点中位数。删轮比值均对 Split21。','配置 序列 QP 起始 帧数 核 实现 秒 对Current 对567 对Split21 最低比 最高比 峰值KiB','cfg seq #qp #start #frames #core label ~seconds %time %vs567 %vs21 %vs21low %vs21high #peak',tab22('point_times'))
 page('分段收益','冻结后按码流字节核算','局部节省与整流贡献采用不同分母。nonVCL 为图像数据之外的计费开销。','范围 片段 点数 片数 码量占比 567局部 Split21局部 567贡献 Split21贡献 增量','scope segment #points #clips %weight %local567 %local21 %charge567 %charge21 %increment',tab22('ctc_contrib'))
 page('结构与效率','同名 Class C 上的精确分解','pair 合并前两帧，single 将这两帧分开。单位为百分点。','版本 分段 序列 点数 总差 构成 段内效率 头部','tag cut scope #n ~gap ~mix ~within ~header',tab22('mix_scope'))
 page('时间层','BVI 的 RA 图像比特分布','前两帧均为 I 帧。upper 表示其余 31 帧。未使用 CTC 选型。','来源 片段 点数 片数 码量占比 事件占比 基础表 后续 局部节省 整流贡献','part period #n #clips %mass %freq %base %late %gain %normalized',tab22('head_summary'))
 page('校准','在线误差与固定项的作用','各行正值表示节省。用 Current 文件比特归一，并非 BD-rate。','来源 策略 配置 点数 片数 名义节省 整数节省 相对Split名义 相对Split整数','part name cfg #n #clips %cost %payload %nominalVsSplit %integerVsSplit',tab22('outlet_summary'))
 page('配对分析','同片同 QP 逐源配对','单位为百分点，正数表示 LB 收益更高。BVI 不同配置的帧长不同。','来源 费用 片数 对数 整体 基础表 后续 末级 最后恢复两项 总分 差分','part metric #clips #points ~whole ~prior ~late ~tail ~bothLast ~totalLast ~contrastLast',tab22('pair_summary'))
 page('复用','跨路径逻辑向量读取','原版已跳过路径内十项的重复读取。类别 4 为专用符号。','配置 类别 事件 原延续 起点 命中前五 命中十项 原读次数 前五命中率 十项命中率','cfg kind #events #repeat #starts #same5 #same11 #units %hit %allhit',tab22('life_summary'))
 for key,tag in [('profile','阶段诊断'),('layer','主路径细分')]:
  page(tag,tag,'只供定位。诊断程序使用固定概率行，不是独立解码器。','配置 实现 前一项 点数 每事件差ns 删轮下界均值 删轮上界均值 较快计数','cfg label prev #points ~saved ~lo ~hi #faster',tab22(key+'_summary'))
 page('开发计时','BVI 原生解码','不含辅助输入。相同码流，每组每点六次正式计时。','配置 序列 QP 实现 事件数 CPU秒 对Split21 较快计数','cfg seq #qp label #n ~cpu %native #faster',tab22('causal_points'))
 page('校验','原生解码重建一致性','44 条旧码流，逐帧核对 Current。','配置 序列 QP 起始 帧数 实现 已验帧 计费比特 码流SHA256 解码器SHA256','cfg seq #qp #start #frames label #checked #bits stream app',tab22('proof'))
 page('逐片BD','四点分量对比','直接参考 Current，Split21 的曲线由等价版本继承。','方案 配置 序列 Y U V 6∶1∶1','label cfg seq '+bd,[v for v in tab21('bd')if v['ref']=='Current'and v['label']in ('Split21','567')])
 page('逐点码率','固定重建四点','来自上轮冻结码流。每组 44 点。','配置 序列 QP 起点 帧数 方案 比特 kbps Y U V','cfg seq #qp #start #frames label #bits ~rate ~y ~u ~v',[v for v in tab21('ctc')if v['label']in ('Current','Split21','567')])
 page('计时记录','六点原始计时','每点第 0 轮预热，其他十轮用于比较。','配置 序列 QP 程序 轮次 入场顺序 核 CPU秒 墙钟秒 峰值KiB 校验帧数','cfg seq #qp label #cycle #order #core ~cpu ~wall #kib #checked',tab22('paired'))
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