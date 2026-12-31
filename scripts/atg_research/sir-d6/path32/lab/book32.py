from thirtytwo import *
wk=work21;dist=pub21;srcdir=lab21;take=tab21;export=save21;tb=tb21
import style28 as cc
from xml.etree import ElementTree as ET
from zipfile import ZipFile
def build():
 cc.F=pub32/'SIR-D6-32.xlsx';cc.sheets.clear();sizes=[]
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
 names=['Warm32','Few32','Rare32'];main=[]
 for n in names:
  a=next(r for r in tab32('cards')if r['label']==n)
  t=next(r for r in tab32('pilot_roll')if r['label']==n and r['cfg']=='all')
  s=[r for r in tab32('fee_check_summary')if r['label']==n]
  extra={r['cfg']:r['increment']for r in s}
  main.append({**a,**t,**extra})
 page('总览','SIR-D6-32　在线更新的收益和成本','节省相对 Slim30，按 35 条复核流的 Current 文件百分点计，正值为节码。时间另测 4 个开发点。','实现 行数 偏差数 权值B 状态B 最多写入 对Slim30 对Current LB额外节省 RA额外节省','label #tables #weights #bytes #object #maxOps %vsSlim %time ~LB ~RA',main)
 page('复核','实际封装码量','片源等权。原始视频决策不变，单位是 Current 文件百分点，未计算 CTC BD-rate。','配置 版本 流 片源 总节省 独立增量 载荷增量 封装差 改善 持平 最小 最大','cfg label #n #clips ~total ~increment ~core ~wrap #wins #ties ~low ~high',tab32('fee_check_summary'))
 page('逐点','BVI 复核逐流结果','对 Slim30 的直接增量在同一窗口求文件比特差。','编号 配置 片名 QP 版本 总节省 增量 载荷贡献 封装贡献','i cfg seq #qp label ~total ~increment ~core ~wrap',tab32('fee_check'))
 page('实际比特','复核码流和参考','Current 和 Slim30 进行字节级回退或既有码流比对，新版本独立原生解码。','编号 配置 片名 QP 版本 帧数 算术载荷 计费位 文件位 核验帧','i cfg seq #qp label #frames #payload #bits #fileBits #checked',tab32('native_check'))
 page('计时','同核解码汇总','每个程序每个工作点先预热一次，再轮换六轮。','配置 版本 点数 对Current 对567 对Slim30 快于Slim30次','cfg label #n %time %vs567 %vsSlim #pair',tab32('pilot_roll'))
 page('计时分点','进程 CPU 时间','取六轮中位数，每个程序在六个测量顺序各出现一次。','配置 片名 QP 帧数 版本 秒 对Current 对567 对Slim30','cfg seq #qp #frames label ~seconds %time %vs567 %vsSlim',tab32('pilot_points'))
 page('删轮','同批去掉一个轮次的敏感性','100% 为与 Slim30 一致。','实现 配置 相对时间 删轮下界 删轮上界 时间增量','label cfg %relative %low %high ~delta',tab32('timing_check'))
 page('逐轮','解码 CPU 原始测量','第 0 轮为预热。每次核验哈希。','配置 编号 QP 版本 核号 轮次 顺序 CPU秒 墙钟秒 核验帧','cfg i #qp label #core #cycle #order ~cpu ~wall #checked',tab32('pilot_time'))
 page('初值开发','完整与减弱初值','initial 为八分数。rate 99 关闭写入，decay 为泄漏移位，ramp 为计数阈值的对数。Z 单独基础表，S 完整 Slim30。','编号 初值分子 rate decay ramp 配置 流 增量 总节省 首帧 以后 写入','name #initial #rate #decay #ramp cfg #n ~increment ~total ~first ~later ~steps',tab32('prior_select_summary'))
 page('初值复核','历史片源的增量','仅计算整数载荷。正数表示节省。与上一页用相同编号。','编号 配置 流 片源 总节省 增量 首帧 以后 名义增量 写入 改善','name cfg #n #clips ~total ~increment ~first ~later ~nominal ~writes #win',tab32('weigh_summary'))
 page('选择性更新','复核集上的稀疏版本','增量分别相对 Z4 或 Slim30 自身的冻结结果，勿跨组相加。','编号 配置 逻辑状态B 行数 额外收益 名义增量 首帧 写入频率 命中比例 改善 持平','name cfg #state #tables ~increment ~nominal ~first ~writes %active #win #tie',tab32('project_check_summary'))
 page('所选表','两种稀疏版本使用的响应','idx 为逻辑行编号，从 0 开始。shift 为写回加速指数。','方案 行号 族 大小 访问强度 加速指数 梯度 曲率','name #idx #family #size ~calls #shift ~slope ~curvature',[r for r in tab32('members')if r['name']in ['SF','SU']])
 page('示例','连续命中同一表地址','第 30 号开发流。地址以原始六位展开，部署按有效位压紧。','事件 上下文 原始行 真值 表号 地址 原值 总偏差 预测和 行号 误差 移位 变化量 新值','#j #context #raw #y #first #index #before #innovation #predicted_sum #q #drive #rate #inc #after',tab32('example'))
 page('在线叠加','前期在线更新的独立增量','每行参考为该行原预测器，正数节省。','参考 额外分支 配置 流 总节省 增量 首帧 以后 重叠','base online cfg #n ~total ~increment ~first ~later ~overlap',tab32('hold_summary'))
 page('统一误差','统一与各自更新','同一概率误差对离散与稠密信号的作用。','方案 配置 流 总节省 对Slim30 首帧 后续 胜点','label cfg #n ~total ~increment ~first ~later #win',tab32('readout_summary'))
 page('状态分配','给定容量下的离散状态','预算按动态偏差计算。代理费用用于选择，整数结果用于对照。','版本 配置 字节 任务数 条件数 训练收益 访问 名义节省 整数节省','name cfg #bytes #roles #terms ~fit ~reads ~nominal ~earned',tab32('front'))
 page('模板','控制幅值和和非零数后的增量','对原有模型的条件增量，取开发轨迹。','参考 条件 配置 流 增量 总节省 名义增量 胜点','base field cfg #n ~increment ~full ~nominal #win',tab32('shape_summary'))
 page('方向','块内方向交互','输入组合定义见报告第六节。','参考 方案 配置 流 增量 名义增量 改善','base code cfg #n ~increment ~nominal #win',tab32('transport_summary'))
 cc.save()
 with ZipFile(cc.F)as h:
  assert h.testzip()is None
  for j,n in enumerate(sizes,1):
   tree=ET.fromstring(h.read(f'xl/worksheets/sheet{j}.xml'));rows=tree.findall('.//{*}row')[3:];assert len(rows)==n
   if j==1:
    for row,src in zip(rows,main):assert abs(float(row.findall('{*}c')[6].find('{*}v').text)*100-float(src['vsSlim']))<1.e-7
if __name__=='__main__':build()
