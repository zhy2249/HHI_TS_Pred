from dashboard import *
import math
code0=(ab/'lab/book_ma.py').read_text().split('def fill(live)')[0].replace('from analysis_ma import *','').replace("root/'MA1-results.xlsx'","out/'ER1.xlsx'").replace('H H I   /   MA1','HHI    /    ER1')
exec(compile(code0,'bookstyle','exec'),globals())
from dashboard import clock
def num(x):return int(x)if x.isdigit()else float(x)
counts=[]
def new(n,t,d,h,a,w,k=2,height=24):
 counts.append(len(a));sheet(n,t,d,h,a,w,k,height)
def raw(n,t,d,which,spec,l=2):
 if not (tables/(which+'.csv')).exists():return
 cols=[s.split('/')for s in spec.split()]
 def val0(q,k):
  v=q[k[0]]
  if v in (None,''):return None
  if len(k)==3:return v
  return num(v)if k[3]=='n'else effect(v)if k[3]=='%'else pct(v)
 ar=[[val0(q,k)for k in cols]for q in read(which)]
 new(n,t,d,[s[1]for s in cols],ar,[int(s[2])for s in cols],l)
a=[]
keys=[fixed(3,0,z)for z in full_names0]+[old(3,7),retrain(3,7),op('R2'),op('NT'),op('R3')]
for k in keys:
 a.append([(k,5),'完整'if k.endswith('_all')else '六项',*[effect(val(c,k))for c in cfgs],*[pct(clock(c,k))for c in cfgs],*[int(val(c,k,field='wins'))for c in cfgs]])
new('主要结果','完整原组与六项合开','每行直接对独立重训练 Current。六项为 9 个语法族。负数节码，解码时间比为 100% 时与 Current 相同。两片等权，CPU 按逐点中位数合计。',['版本','范围','LB BD','RA BD','LB 解码','RA 解码','LB 胜点/8','RA 胜点/8'],a,[24,13]+[16]*6,2,28)
new('定义','比较范围和控制入口','R0、H、R1 共同使用一份固定结构控制工程，另有开放研究版和独立轻量版。',['标识','解释'],[
 ['Current','原始重训练 CABAC，正式比较参考。'],
 ['R0','保留 M1 原三组权值。组 1 VRM-L，组 2 W1，组 3 J3-Add。'],
 ['H','原结构和历史 32 个样本点，从中性权值开始。含 Johnny 的不同片段。'],
 ['R1','原结构和 BVI-DVC 的 137 条输入，按相同程序从中性权值学习。地址和阈值保留。'],
 ['PRE','已有 N1、NX 各项全开的 BVI 训练对照。只提供历史码率，未计入本轮计时。'],
 ['R2','462 个可用整数输入，树深不受旧版限制，按开发集确定预测规模。'],
 ['NT','与 R2 采用相同学习路线，移除新增时域特征后重训。'],
 ['R3','独立选择小模型的特征依赖和容量，编译成直接条件代码。'],
 ['Slim','仅保留 R3 路径的程序，码流与 R3 一致，单列时间。'],
 ['范围','N1 划分，N2 跳过，N3 分量残差标志，N4 末位置，N5 幅值，N6 合并。six 为六项合开，all 为原架构全部范围。'],
 ['窗口','BQMall 与 Johnny。LB_HIGH 32 帧，RA_HIGH 33 帧。QP 22/27/32/37。固定决策整数重放与普通解码。无正式全帧结果。'],
 ['训练','BVI-DVC 23 个片名做初步拟合，6 个片名做开发，选定后在 29 个片名上重训。C/E 两片曾用于历史研发。'],
 ['计时','同一输入固定物理核，反序交替。主要范围 4 轮，辅助范围 2 轮。比例接近 100% 不代表有稳定加速。']
 ],[19,103],1,40)
a=[]
for c in cfgs:
 for g in gs:
  for t in [0,7,*tasks]:
   k,h,w=[fixed(g,t,z)for z in full_names0]
   a.append([c,labels[g],tname[t],*[effect(val(c,q))for q in [k,h,w]],*[effect(val(c,i,j))for i,j in [(h,k),(w,h),(w,k)]],pct(clock(c,k)),pct(clock(c,w))])
new('固定结构复训','三组相同表结构的直接比较','前三列 BD 对 Current。后三列分别按指定候选与参考直接积分。更换训练集会改变样本分布和数量。H 与 R1 的程序和地址一致。',['配置','模型','范围','R0 BD','H BD','R1 BD','H 对 R0','R1 对 H','R1 对 R0','R0 解码','R1 解码'],a,[10,17,17]+[15]*8,3)
raw('六项全对照','从原版到前轮及新方案','原组按历史同范围最优者选取，只用于定位差距。H、R1 分别在该组上拟合。表内所有百分数直接对 Current。','bridge','cfg/配置/10 task/任务/10/n scope/范围/15 g/旧组选用/14/n original/R0/15/% hist/H/15/% refit/R1/15/% previous/PRE/15/% wide/R2/15/% nt/NT/15/% lite/R3/15/%',3)
raw('条件变化','各个阶段之间的直接曲线变化','负值为候选节码。不要将多列曲线积分直接相加。','bridge','cfg/配置/10 scope/范围/16 g/旧组/12/n H_vs_R0/H对R0/14/% R1_vs_H/R1对H/14/% pre_vs_R1/PRE对R1/15/% R2_vs_pre/R2对PRE/15/% R2_vs_R0/R2对R0/15/% R2_vs_R1/R2对R1/15/% R2_vs_NT/R2对NT/15/% R3_vs_R2/R3对R2/15/% R3_vs_R0/R3对R0/15/%')
new('时域价值','同类预测器的时域增量','R2 对 NT 以去时域的独立重训模型为分母。胜点按实际码率。NT 不新增参考访问但保留 Current 原有机制。',['配置','任务','R2 BD','NT BD','R2 对 NT','BQMall 增量','Johnny 增量','胜点/8','R2 解码','NT 解码'],[[c,tname[t],effect(val(c,op('R2',t))),effect(val(c,op('NT',t))),*[effect(val(c,op('R2',t),op('NT',t),k))for k in ('bd_611_pct','BQMall','Johnny')],int(val(c,op('R2',t),op('NT',t),'wins')),*[pct(clock(c,op(z,t)))for z in ('R2','NT')]] for c in cfgs for t in tasks+[7]],[10,17]+[16]*8)
records=roadmap()
new('全部版本','原结构与新增模型清单','固定结构宏值依次为组别、权值、范围。新模型用 ER 宏。PRE 为历史版。空白处没有在本轮单独计时。',['阶段','方法','范围','编码宏值','码流身份','LB BD','RA BD','LB 解码','RA 解码','LB 胜点','RA 胜点'],[[v['stage'],v['method'],v['target'],v['profile'],v['key'],*[effect(v[c])for c in cfgs],*[pct(v[c+'_time'])for c in cfgs],*[int(v[c+'_wins'])for c in cfgs]]for v in records],[11,22,18,17,14]+[15]*6)
a='cfg/配置/9 candidate/候选/20 reference/参考/20 contrast/对照类型/24 '
comp='bd_y_pct/Y/14/% bd_u_pct/U/14/% bd_v_pct/V/14/% bd_611_pct/6∶1∶1/14/%'
raw('直接对照','完整配对汇总','每片按共同质量区间计算 Y、U、V 后按 6∶1∶1 加权，两片等权。去标识只作诊断。','summary',a+comp+' header_free/去标识/15/% BQMall/BQMall/15/% Johnny/Johnny/15/% wins/胜点/10/n worst/最差单点/15/%',3)
raw('逐片结果','全部逐片四点结果','固定路径和相同重建。各版本实际范围与术语见定义页。','curves',a+'title/片名/18 '+comp+' header_free/去标识/14/% wins/胜点/10/n',3)
raw('逐点码率','真实码流计费与共同 PSNR','含实验标识、对齐和防竞争，不含哈希 SEI。单位 kb/s、dB。','points','method/模型/19 cfg/配置/10 title/片名/17 qp/QP/9/n start/起点/10/n frames/帧数/10/n bits/码量/13/n ref_bits/参考/13/n header_bits/标识/10/n rate/码率/18/n ref_rate/参考码率/18/n delta_pct/实际变化/14/% y/Y/18/n u/U/18/n v/V/18/n',3)
raw('单点替换','逐 QP 替换诊断','实际变化为该点码率变化。分量和加权列仅替换该 QP 的整点，其余三点沿用表中参考，不能相加。','qp',a+'title/片名/18 qp/QP/9/n delta_pct/实际变化/14/% '+comp,3)
raw('解码时间','主要与辅助计时','相同输入固定单核，候选与参考轮流。每点先取 CPU 秒中位数，时间比用配置下八点合计。off 是宏 0，fallback 是开放版读取 Current。','timing','method/版本/20 cfg/配置/10 rounds/轮数/10/n ratio/对Current/16/p vs_off/对宏0/15/p vs_fallback/对回退/15/p low/轮最低/15/p high/轮最高/15/p BQMall/BQMall/15/p Johnny/Johnny/15/p Q22/22/14/p Q27/27/14/p Q32/32/14/p Q37/37/14/p worst/最慢工作点/35 peak/最慢时间比/16/p kib/峰值KiB/14/n')
raw('逐点解码','同核多轮 CPU 中位数和逐轮记录','配置内的最慢点基于各点相对时间。每轮有多次 Current，轮内用当轮参考中位数。','clock_points','method/版本/22 cfg/配置/9 title/片名/17 qp/QP/9/n core/CPU核/10/n cpu/候选秒/16/n ref/参考秒/16/n ratio/时间比/16/p R1/轮1/15/p R2/轮2/15/p R3/轮3/15/p R4/轮4/15/p kib/KiB/14/n',3)
raw('模型与计算','单项或联合部署下的逻辑工作量','紧凑 B 是等价的树表示。R3 使用生成代码。判断不含特征提取。目标分母为该模型范围的常规 bin。','complexity','method/模型/16 cfg/配置/9 pixels/参考亮度/12/n labels/标签图/12/n motion/运动场/12/n features/字段数/11/n trees/树数/11/n max_depth/最深/10/n layout_B/紧凑B/15/n regular/常规bin/16/n target_bins/目标bin/16/n tests_per_bin/每常规判断/21/n tests_per_target/每目标判断/21/n max_tests/最多判断/13/n leaves_per_target/每目标叶读取/21/n')
raw('任务内部','子目标的局部算术区间费用','局部节省为正表示该类别的算术费用下降，不是整段 BD-rate。'.replace('，不是整段','，不可直接换算为整段'),'targets','cfg/配置/9 stage/阶段/10 task/任务/10/n target/目标/21 bins/bin数/15/n changed/改行/14/n local_saved_bits/局部节省bit/20/n local_pct/节省比/14/p avg_checks/平均判断/21/n max_checks/最大判断/14/n')
raw('开发与选择','14 个子目标的容量选择','开发增益单位为加权 bit/事件。95% 分母为最佳小模型。R2、NT 大容量模型单独选择停止轮数。','screen','task/任务/9/n target/目标/17 samples/最终拟合数/15/n R2_k/R2轮/10/n R2_dev/R2开发/21/n NT_k/NT轮/11/n NT_dev/NT开发/21/n R3_src/R3来源/15 R3_k/R3轮/10/n R3_dev/R3开发/21/n best_small/最佳小模型/21/n share_pct/小模型保留/16/p')
raw('轻量候选','不同分支与规模的开发结果','开发集代价仅用于筛选，候选结构相同的重复字段集去重。','selection','task/任务/9/n target/目标/16 source/来源/14 rounds/树数/11/n keys/候选字段/14/n dev_gain/均值/21/n LB/LB/21/n RA/RA/21/n dev_bytes/紧凑字节/16/n')
raw('样本隔离','R2、R3、NT 样本角色','同一片名在初始训练和开发阶段不交叉。最终重训含全部 29 个 BVI 片名。正式评价只有两片短窗。','roles','split/角色/15 cfg/配置/10 contents/片名数/12/n streams/编码点/12/n frames/累计帧/13/n events/总事件/17/n sample/入样/17/n')
raw('固定表抽样','固定表结构的训练统计','三组存在重复观测，不能把保留数当成不同事件直接累加。','fixed_training','stage/版本/11 group/组/9/n points/编码点/12/n frames/帧数/12/n events/活跃事件/20/n kept/入样/19/n tables/表数/12/n')
raw('BVI清单','已有训练数据的 137 个编码点','训练源程序与测试 Current 指纹不同。原始视频、编码日志和码流均有摘要。','bvi_sources','title/片名/44 cfg/配置/9 qp/QP/9/n frames/帧数/10/n width/宽度/11/n height/高度/11/n case/身份/56')
raw('程序体积','程序段大小','GNU size 的 text 分类包含只读常量，不能与模型表相加。不同程序构建的函数布局也会变化。','size','version/版本/22 file_B/文件字节/18/n text_B/text/18/n data_B/data/16/n bss_B/bss/16/n')
save()
with ZipFile(F)as f:
 assert f.testzip()==None
 for j,n in enumerate(counts,1):
  t=ET.fromstring(f.read(f'xl/worksheets/sheet{j}.xml'));assert len(t.find('{*}sheetData'))==n+3
  if j==1:
   for i,key in enumerate(keys,4):
    for k,num0 in enumerate([val(c,key)for c in cfgs]+[clock(c,key)for c in cfgs],3):
     if num0!=None:assert abs(float(t.find(f'.//{{*}}c[@r="{col(k)}{i}"]/{{*}}v').text)*100-num0)<1e-8
print('checked',counts)
