from combine import *
import cells as x
from cells import pct,impact,clock,sheet,qfloat
from xml.etree import ElementTree as ET
x.F=release/'FD2-R1.xlsx'
A='LB';B='RA'
def fmt(num):return ('—'if num==''else str(num))
def workbook():
 x.sheets.clear()
 v=get('catalog');j={t['id']:t for t in v};b=get('subgroups');tt=get('tasks');cx=get('x5_effect');t=get('cpu')
 main=idx(get('direct'),'trial','ref','cfg')
 hold=idx(get('hold_direct'),'trial','ref','cfg')if(tables/'hold_direct.csv').exists()else{}
 def tag(s):return (s,5)
 def cell(z):return '—'if z==''else clock(z)
 def rate(k,c,base='Current',extra=False):
  return impact((hold if extra else main).get((k,base,c),{}).get('bd_611_pct',''))
 def fields(y,keys):return [impact(y[c+'_'+key])for key in keys for c in cfgs]
 def timing(y):return [cell(y[c+'_cpu'])for c in cfgs]
 def reads(y):return [int(y[c+'_hits'])for c in cfgs]+[qfloat(y[c+'_loads'])for c in cfgs]
 rows0=[]
 for k,name in [('X3','按整族交叉，首选基准'),('X5','细拆交叉，停 N3.3、N4.3'),('X2','整族交叉，N3 改为非时域'),('X1','整族交叉，纯时域与非时域'),('X6','三种模型在细项间交叉'),('S1','仅依据 BQMall 选细项')]+[(g+'-六项',h+' · 六项')for g,h in zip('ABC',['时域','非时域','联合'])]+[(g+'-完整',h+' · 含 Q')for g,h in zip('ABC',['时域','非时域','联合'])]:
  y=j[k]; rows0.append([tag(k),name,int(y['mode']),*fields(y,['bd','hold']),*timing(y),y['LB_method'],*reads(y),y['layout']])
 sheet('01 结果总览','冻结权值下的六项合开与交叉组合    ·    X7 后验补测见表 12、13','主窗按 BQMall、Johnny 等权。补窗 LB 与 RA 各另两片，未参与选型。所有收益对 Current，负数节码。时间为主窗同核解码 CPU 比。完整模型另含 Q。', ['版本','技术范围','模式','LB 主窗','RA 主窗','LB 补窗','RA 补窗','LB 时间','RA 时间','计时批次','LB 表','RA 表','LB 查表/bin','RA 查表/bin','N1～N6 选路'],rows0,[14,31,9,14,14,14,14,15,15,14,10,10,15,15,45],2,31)
 roll=[]
 for r in tt:
  z=j[r['id']]
  roll.append([tag(r['task']+' '+r['syntax']),z['number'],r['id'],int(r['mode']),*fields(z,['bd','hold']),*timing(z),impact(r['LB_last']),impact(r['RA_last']),*reads(z)])
 sheet('02 六项拆解','每个任务的三套完整选项，共 18 个版本','每项单独开启。最后加入时比较同来源六项与关闭该项的五项。时间沿用 ER1 原构建两轮。A 时域，B 非时域，C 联合。', ['任务','统一编号','短名','模式','LB 单开','RA 单开','LB 补窗','RA 补窗','LB 时间','RA 时间','LB 最后加入','RA 最后加入','LB 表','RA 表','LB 查表/bin','RA 查表/bin'],roll,[20,15,10,9,14,14,14,14,15,15,16,16,10,10,15,15],2)
 def small(z):
  return [tag(z['atom']),z['title'],z['id'],z['number'],int(z['mode']),*fields(z,['bd','hold','marginal','hold_marginal']),*timing(z),*[int(z[c+'_tables'])for c in cfgs],*[f"{z[c+'_count']} / {z[c+'_total']}" for c in cfgs],z['less']]
 hdr=['语法项','语义','短名','统一编号','模式','LB 单开','RA 单开','LB 补窗','RA 补窗','LB 末加','RA 末加','LB 补窗末加','RA 补窗末加','LB 时间','RA 时间','LB 表','RA 表','LB 改善组合','RA 改善组合','去掉此项']
 wd=[11,27,13,16,9]+[14]*8+[15]*2+[9]*2+[16]*2+[16]
 for n,subset,scope in [(3,[r for r in b if r['use_X3']=='1'],'X3 用的 20 个细项'),(4,b,'三种冻结来源的全部 60 个单开版本')]:
  sheet(f'0{n} '+('20个细项'if n==3 else'60项单开'),scope,'末加为整族对去一，基准限定在同一任务，负数有利。改善组合数统计在同源族内其他细项的全部开关组合中，加上本项后节码的情形。时间取 FD2 两轮。',[*hdr],[small(z)for z in subset],wd,2,33)
 sheet('05 组合对照','交叉方案直接比较','以下每行对指定参考重算四点曲线。胜点按测试点比特更少计，每配置共 8 点。X3 对 C-六项比较同范围，X5 对 X3 比较额外细分。', ['候选','直接参考','LB 主窗','RA 主窗','LB 补窗','RA 补窗','LB 主胜点','RA 主胜点','LB 补胜点','RA 补胜点'],[[tag(h),v0,*[rate(h,c,v0,flag)for flag in [False,True]for c in cfgs],*[fmt(ds.get((h,v0,c),{}).get('wins',''))for ds in [main,hold]for c in cfgs]]for h in ['X3','X5','X2','X1','X6','S1']for v0 in ['A-六项','B-六项','C-六项','X3','X5']if h!=v0],[16,17]+[16]*8,2)
 sheet('06 交叉增量','X5 内六项的独立与条件贡献','单开对 Current。末加为 X5 对去掉此任务的 X5，按同一条码流推进反馈和算术状态。原始数据可查 X5-去N1 至 X5-去N6。', ['任务','实际选项','统一编号','LB 单开','RA 单开','LB 末加','RA 末加','LB 补窗单开','RA 补窗单开','LB 补窗末加','RA 补窗末加','对照'],[[tag(y['task']+' '+y['label']),y['id'],y['number'],*fields(y,['single','last','hold','hold_last']),y['without']]for y in cx],[21,14,16]+[16]*8+[16],2)
 sheet('07 全部模式','首批 210 种编码模式及查表代价','JVET_BJUT_FD2_MODE 指定编码模式，0 回到 Current。Q 不在六项内。实际命中表按表号去重，B 只计权值。空白计时以横线显示。', ['统一编号','短名','模式','身份','类型','启用细项','LB 主窗','RA 主窗','LB 补窗','RA 补窗','LB 时间','RA 时间','批次','LB 表','RA 表','LB 查表/bin','RA 查表/bin','LB 权值 B','RA 权值 B','每次最多查表 LB','每次最多查表 RA','N1～N6 选路','Q'],[[tag(y['number']),y['id'],int(y['mode']),y['sps'],y['role'],y['definition'],*fields(y,['bd','hold']),*timing(y),y['LB_method']or'—',*reads(y),*[int(y[c+'_'+a]) for a in ['weights_B','peak']for c in cfgs],y['layout'],int(y['Q'])]for y in v],[21,16,9,13,13,48]+[14]*6+[12,10,10,15,15,14,14,15,15,46,8],3,36)
 sheet('08 解码成本','主窗 CPU 时间与波动','中位数按点汇总。最慢点按对 Current 的时间比选取。各轮跨点时间比的范围不构成置信区间。ER1 为对应原程序，FD2 为统一可切换程序。', ['统一编号','短名','配置','计时来源','CPU 比','轮间低','轮间高','最差点','最差比','基准秒'],[[tag(z['number']),z['id'],z['cfg'],z['measurement'],*[cell(z[k])for k in ['ratio','low','high']],z['worst'],cell(z['peak']),qfloat(z['reference'])]for z in t],[20,16,10,16,15,15,15,39,16,14],2)
 cs=[]
 for label,f in [('主','curves'),('补','hold_curves')]:
  if not(tables/(f+'.csv')).exists():continue
  for z in get(f):
   if z['ref']=='Current':cs.append([label,z['cfg'],tag(z['trial']),z['seq'],*[impact(z[m])for m in metrics],int(z['wins'])])
 sheet('09 分片曲线','逐片四点 BD-rate','采用四个 QP 22、27、32、37。固定编码决策，重建不变。同一片各分量可能因 PSNR 采样坐标不同得到略有差异的 BD-rate。',['窗口','配置','版本','序列','Y','U','V','6∶1∶1','节码点 / 4'],cs,[10,10,18,23,16,16,16,16,15],3)
 sh=get('fold')
 sheet('10 交叉留片','主窗两片互换选型与测试','F 依整族选表，S 依细项选表。BQMall 的版本仅用 Johnny 选择，Johnny 反向。最后一列按两片等权，S 结果来自两个固定组合。', ['方法','配置','参考','测 BQMall 用','测 Johnny 用','BQMall','Johnny','等权'],[[tag(z['plan']),z['cfg'],z['ref'],z['selected_BQMall'],z['selected_Johnny'],*[impact(z[h])for h in ['BQMall','Johnny','mean']]]for z in sh],[12,12,16,21,21,17,17,17],2)
 notes=[('窗口','主窗 LB 32 帧，RA 33 帧。补窗 LB 为 BasketballDrill 和 FourPeople，RA 为 RaceHorsesC 和 BlowingBubbles。'),('资格','冻结 BVI-DVC 既有权值。沿用历史特征、地址和阈值。主窗及补窗均为项目历史片段，补窗未参与本次选型。'),('实验编号','全、单、减、合沿用已有 N 系列编号。N1.234-C 表示 N1 内启用第 2、3、4 子项。多个选路别名可以对应同一个模式。'),('选路','按 N1 至 N6 分六段。0 沿用 Current，1 时域 A，2 非时域 B，3 联合 C。每个常规 bin 仅使用一组概率。'),('比较','负数节码，CPU 以 Current 为 100%。查表数为额外模型逻辑读次数。权值字节数不含索引、阈值与参考图。'),('时间','FD2-3 统一取第 2～4 轮，第一轮含额外重建写出。FD2-2 为细项两轮。ER1 是复用原分组构建。计时不可相加。'),('边界','以固定决策整数重放为主。原生复编码验收 X3、X5，另有普通解码与 MD5 检验。未做正式全帧测试。')]
 sheet('11 读表','口径与使用范围','本文件无外部数据连接。完整逐点码率、PSNR、参考码流摘要和逐轮 CPU 见配套数据包。',['内容','说明'],notes,[20,105],1,45)
 from addendum import newsheet
 newsheet()
 x.save()
 with zipfile.ZipFile(x.F) as z:
  assert not z.testzip()
  for i in range(1,len(x.sheets)+1):
   f=ET.fromstring(z.read(f'xl/worksheets/sheet{i}.xml'))
   q=f.find('{*}sheetData');assert len(set(len(k)for k in q[2:]))==1 and not list(f.iterfind('.//{*}f'))
if __name__=='__main__':workbook()
