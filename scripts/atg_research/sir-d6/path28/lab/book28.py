from twentyeight import *
wk=work21;dist=pub21;srcdir=lab21;take=tab21;export=save21;tb=tb21
import style28 as cc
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



 names=['Line28','Lite28','Wide28','Fork28','Joint27','Pair27','Twin27','Cell27','Wide26','Mid26','Slim26','Byte26','Path25','Side25','Entry25','Keep25','Joint24','Axis24','Band24','Fold24','Pulse23','Trim23','Small23','Mini23','Split21','Share21','A4','567']
 main=[v for v in tab28('bd_summary')if v['label']in names and v['ref']=='Current']
 main.sort(key=lambda q:(names.index(q['label']),['LB7','RAC','LBC','LBE'].index(q['scope'])))
 bd='%bd_y_pct %bd_u_pct %bd_v_pct %bd_611_pct'
 page('总览','固定编码路径的短窗 BD-rate','以重训练 Current 为参考，负数为节省。LB 七片 32 帧，RA 四片 C 33 帧。','实现 范围 片数 Y U V 6∶1∶1 改善片数 达3%片数','label scope #clips '+bd+' #wins #target3',main)
 page('耗时','同批七程序原生计时','独立同核轮换，剔除预热后按点取中位数。范围为删除一轮后与 Joint27 的比值。','配置 实现 点数 对Current 对Joint27 对567 最慢点 较快配对数 下界 上界','cfg label #n %time %vs27 %vs567 %worst #wins %low %high',tab28('time_summary'))
 page('单位收益','以实验 567 为基准','按超出 Current 的时间和有效固定存储分别计算，单位存储为 B。','配置 实现 节省 解码时间 总固定 单位时间收益 单位存储收益 追平时间 追平存储','cfg label %gain %time #rom %unitTime %unitROM %goalTime ~goalROM',tab28('unit'))
 page('直接比较','新方案与已有曲线比较','每行均重新进行四点积分。负数表示相对所列参考更优。','候选 参考 范围 片数 Y U V 6∶1∶1 改善片数','label ref scope #clips '+bd+' #wins',[r for r in tab28('bd_summary')if r['label']in names[:4]and r['scope']in ('LB7','RAC')])
 page('逐片','逐片 BD-rate','按四个 QP 直接比较。','配置 序列 候选 参考 Y U V 6∶1∶1','cfg seq label ref '+bd,[r for r in tab28('bd')if r['label']in names[:4]and r['ref']in ('Current','567','Joint27')])
 page('实际码率','计费比特和 PSNR','保留实验信令，剔除 SEI。未改变编码决策。','配置 片名 QP 起始 帧数 方案 比特 kbps Y U V 校验帧数','cfg seq #qp #start #frames label #bits ~rate ~y ~u ~v #checked',tab28('ctc'))
 page('逐点替换','完整四点曲线上只替换一个 QP','对照为 Current。不同 QP 的结果不能相加。','配置 序列 候选 QP Y U V 6∶1∶1','cfg seq label #qp '+bd,[u for u in tab28('qp')if u['label']in names[:4]and u['ref']=='Current'])
 page('六点计时','原生解码时间明细','不含预热，每个程序在每个顺序分别出现一次。','配置 序列 QP 帧数 起始 核 实现 CPU秒 对Current 对567 对Joint27 峰值KiB','cfg seq #qp #frames #start #core label ~seconds %time %vs567 %vs27 #peak',tab28('time_points'))
 page('时间交叉核对','对 567 的直接时间比','减少量按 Joint27 的额外开销归一。留一轮检查对 567 的比值。','版本 分组 时间 对照27 参考567 减少原增量 超567百分点 对567时间 胜轮 留一低 留一高 单位时间收益 单位存储收益','label cfg %time %old %ref %removed ~delta %direct #wins %low %high %unit %unitB',tab28('effect'))
 page('模型','单次仿射更新','参数字节含 1362 个索引。总固定量还含 14114 B 基础依赖。','版本 信令 记录数 通道 预计算 记录B 参数B 固定总B 状态B 参数哈希','name code #K #width early #row #params #fixed #state digest',tab28('cards'))
 page('软件布局','原生解码程序','使用工程默认解码选项，基础状态单列。','版本 总表B 递推B 含基础状态B 赔率B 指令段B 只读段B 旁路 程序哈希','label #bank #live #total #odds #code #ro old_ep app',tab28('stock'))
 page('逐片稳定性','每次删除一条序列','均为 6∶1∶1，正数表示比参考更差。','候选 参考 配置 片数 改善片数 平均 最佳 最差 留一片低 留一片高','label ref cfg #n #wins %mean %best %worst %low %high',[r for r in tab28('stability')if r['ref']in ('Current','567','Joint27')])
 page('分帧','按图像位置及类型','相对 Joint27 同 QP 码量差，以 Current 计费码量为分母，节省为正，单位百分点。','版本 配置 首帧 第二帧 前两帧 其后 帧内 非帧内 报头 总计','label cfg ~first ~second ~start2 ~later ~intra ~other ~headers ~file',tab28('frame_summary'))
 page('原始分解','训练与开发','已有模型按名义费用分解，最后两项为事件占比。','分区 配置 流 片源 常规节省 旁路节省 仅基础项 合计 旁路占比 旁路间隔','part cfg #n #clips ~regular ~ep ~basic ~total %bins %skips',tab28('baseline'))
 page('状态拟合','按常规位采样的状态','单步代价与连续递推的状态偏差均相对原始教师状态能量。','编号 控制 拟合误差比 开发误差比 非零数 最大系数','index model ~train ~dev #changed #max',tab28('autoregression'))
 page('单次读出','预测与递推分开考察','归一化平方量与实际重放分列。','编号 状态族 通道 输入维数 真值权重 拟合比 开发比 状态拟合 状态开发','id p #active #aux ~alpha ~train ~dev ~trainState ~devState',tab28('projection'))
 for key,label in [('pilot','原型重放'),('round','整数化'),('share','合并与重训')]:
  data=tab28(key+'_roll')
  if key!='pilot':
   index={v['id']:v['name'] for v in tab28(key+'_plan')}
   for r in data:r['ar']=index[r['id']]
  page(label,'BVI 开发数据','正为节省，按片源等权。coarse=1 为直接整数行，0 为细分诊断。','编号 状态族或配置 粗定位 配置 流 片源 载荷 名义 首帧 其后 对567 对Joint24','id '+'ar'+' coarse cfg #n #clips ~gain ~nominal ~first ~later ~vs567 ~vs24',data)
 page('合并编号','重新训练的组合','只选第 5 轮进入正式候选。0 为初值。','编号 配置 轮次 驱动 记录数 通道 预计算 参数B','id name #epoch ar #K #width tied #bytes',tab28('share_plan'))
 page('开发计时','独立的早期原型','BVI 上的初期诊断只用于判断是否继续。不能代替短窗 CTC 计时。','开发编号 配置 片名 QP Current秒 567 Joint27 Raw28 对Joint27','i cfg seq #qp ~t0 %567 %Joint27 %Raw28 %vs27',tab28('raw_points'))
 page('BVI留出','冻结后历史复核','正数表示节省，按 Current 整流比特归一。','版本 配置 流 片源 总节省 对567 对Joint24 对Joint27','label cfg #n #clips ~total ~vs567 ~vs24 ~vs27',tab28('bvi_summary'))
 page('实例','Line28 · BVI 流 030','事件下标 1000。当前决策只使用更新前的状态。','通道 上下文 记录 原始行 读出 旧值 衰减 驱动 公共项 零偏置 一偏置 更新值 最终行','lane #c #slot #u #read #old #decay #drive #early #bias0 #bias1 #after #q',tab28('example'))
 page('定点核验','边界和随机状态校验','wrong=1 表示错误参数校验值已被拒绝。','候选 用例数 最大分数 最大更新中间值 参数B 状态B 错误拒绝','model #cases #maxscore #maxpre #table #state wrong',tab28('proof'))
 page('完整性','44 个窗口及逐帧重建','只列本轮新增版本。校验流包含模型标识。','配置 序列 QP 版本 帧数 核验帧数 码流SHA256 程序SHA256','cfg seq #qp label #frames #checked stream decoder',[u for u in tab28('ctc')if u['label']in names[:4]])
 page('计时原始值','336 条轮换','第 0 轮是预热。','配置 序列 QP 程序 轮次 顺位 核 CPU秒 墙钟秒 峰值KiB 校验帧','cfg seq #qp label #cycle #order #core ~cpu ~wall #kib #checked',tab28('times'))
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