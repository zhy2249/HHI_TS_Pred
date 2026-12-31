from shared import *
code=(ab/'lab/book_ma.py').read_text().split('def fill(live)')[0].replace('from analysis_ma import *','').replace("root/'MA1-results.xlsx'","stage/'NX-R1.xlsx'").replace('H H I   /   MA1','HHI   /   NX-R1')
exec(compile(code,'xlsx','exec'),globals())
num=lambda x:int(x)if x.isdigit()else float(x)
counts=[]
def new(n,title,sub,h,a,w,lock=2,ht=25):
 counts.append(len(a));sheet(n,title,sub,h,a,w,lock,ht)
def raw(title,topic,note,nm,cols,lock=2):
 spec=[part.split('/')for part in cols.split()]
 def value(k,r):
  v=r[k[0]]
  if v is None or v=='':return None
  if len(k)==3:return v
  if k[3]=='n':return num(v)
  return effect(v)if k[3]=='%'else pct(v)
 ar=partial(nm)if nm.startswith('clock_') else table(nm)
 new(title,topic,note,[k[1]for k in spec],[[value(k,r)for k in spec]for r in ar],[int(k[2])for k in spec],lock)
mats=plain()
full=[r for r in mats if r['mask']==mx(r['task'])]
def compact(q):
 return ['N'+str(q['task']),cn[q['task']],(q['name'],5),q['symbol'],*[effect(q[c])for c in cfs],*[pct(q[c+'_time'])for c in cfs],q['storage'],q['dependency'],*[int(q[c+'_wins'])for c in cfs]]
head=['任务','语法范围','组合','宏值','LB BD','RA BD','LB 解码','RA 解码','固定 B','采集依赖','LB 胜点','RA 胜点']
wide=[9,24,16,10,14,14,14,14,13,23,11,11]
new('五项全开','每次只开一项任务，任务内部全部分支联合训练','BQMall 和 Johnny 两片等权。每行直接对重训练 Current，6∶1∶1 负 BD-rate 节码，解码时间 100% 为基准。N3 的根标志另列。不要跨行累加。',head,[compact(q)for q in full],wide,2,31)
a=[]
for g in order:
 for j in bits(g):
  v=impacts(g,'LB',j)
  a.append(['N'+str(g)+'.'+str(j.bit_length()),name(g,j),label(g,j),tag(g,j),*[effect(change(g,c,j))for c in cfs],*[effect(impacts(g,c,j)['last_in'])for c in cfs],*[pct(timing(g,c,j))for c in cfs],*[int(impacts(g,c,j)['benefit'])for c in cfs],int(v['backgrounds']),amount(g,j)])
new('23个分支','单独启用及最后加入的增量','单项以 Current 为参考，最后加入取任务全开与去掉该项后重训的曲线直接比较。背景胜数为两片等权改善次数。时间为该项单开的整机时间。',['分支','代号','预测信息','宏值','LB 单开','RA 单开','LB 最后','RA 最后','LB 解码','RA 解码','LB 背景胜数','RA 背景胜数','背景数','固定 B'],a,[12,9,23,10]+[15]*8+[10,12],3,28)
new('全部组合','123 个非空组合与 7 个对照','同一任务内使用掩码，不同任务的字母可有不同含义。B 只看上下文编号及概率分桶。Root 和 SFCP+Root 分别为根标志单独及扩展。固定 B 计单个模型和必要索引及比值映射。',head+['轮数','分支名称'],[compact(q)+[q['rounds'],q['label']]for q in mats],wide+[9,68],3,33)
new('分支定义','五项任务的独立定义','N6 前三项表示对应语法上的专门预测；后两项可跨三类合并语法。每项使用已解码或可以由双方同步推导的条件。'.replace('；','，'),['任务','分支','字母','技术名','英文名','位值','宏值','额外访问'],[['N'+str(g),f'N{g}.{m.bit_length()}',name(g,m),label(g,m),branch_en[g][m.bit_length()-1],m,tag(g,m),depends(g,m)]for g in order for m in bits(g)],[10,11,10,24,43,10,10,24],2,26)
def hr(g,i):
 lines=[]
 for c in cfs:
  hit=core(g,c,i);lines+=[effect(hit['bd_611_pct']),pct(timing(g,c,i)),effect(hit['BQMall']),effect(hit['Johnny']),int(hit['wins'])]
 return [i,tag(g,i),(name(g,i),5),*lines,amount(g,i)]
for g in order:
 new('N'+str(g),cn[g],nameSet(g)+'。两片列为各自 BD-rate。',['掩码','宏值','模型',*[c+' '+w for c in cfs for w in ['BD','解码','BQMall','Johnny','胜点']], '模型 B'],[hr(g,i)for i in all_order(g)],[9,10,16]+[15,15,17,17,9]*2+[12],3,25)
comp='bd_y_pct/Y/14/% bd_u_pct/U/14/% bd_v_pct/V/14/% bd_611_pct/6∶1∶1/14/%'
h='group/任务/9/n cfg/配置/9 method/模型/16 '
r=h+'reference/参考/16 kind/类型/16 '
raw('全部加入背景','每个分支在每个可用背景中的增量','vs_Current 为单开或联合。add_ 后为新增分支，参考为不含它的组合。各曲线重新积分。去标识列仅作诊断。','summary',r+comp+' header_free/去标识/16/% BQMall/BQMall/15/% Johnny/Johnny/15/% wins/胜点/9/n worst/最差单点/14/%',3)
raw('成对信息','独立、联合及成对增量','先单独启用，再同时启用。末列按配置平均 BD-rate 的对数比做重叠诊断，正值代表超过乘法预期。它不代表统计显著性。','pairs','group/任务/9/n cfg/配置/9 first/第一项/10 second/第二项/10 left/第一单开/15/% right/第二单开/15/% joint/两项联合/15/% after_left/补入第二/15/% after_right/补入第一/15/% interaction_log/对数交互/22/n')
raw('与旧组比较','同范围直接对照','候选为 NX，参考为旧组对应任务。B 为本轮公共条件，不能用于推断删掉所有采集后的时间。下方分量及 6∶1∶1 直接以对应版本为参考。','direct',h+'reference/参考/16 existing/旧对Current/18/% current_result/NX对Current/18/% '+comp+' BQMall/BQMall/14/% Johnny/Johnny/14/% wins/胜点/10/n')
raw('逐片曲线','逐序列直接积分','每个片名四点，分量共同 PSNR 区间内积分，不补点。','curves',r+'title/片名/17 '+comp+' wins/胜点/10/n header_free/去标识/16/%',3)
raw('逐点码率','逐点实际码量及重建质量','固定路径整数重放，计入 SPS 及防竞争开销，不含校验 SEI。PSNR 共用相同重建。','points',h+'seq/片名/16 qp/QP/9/n bits/实际bit/13/n ref_bits/参考bit/13/n signal_bits/标识bit/11/n rate_kbps/码率kbps/19/n anchor_kbps/参考kbps/19/n delta_pct/实际变化/14/% y/Y/18/n u/U/18/n v/V/18/n code/标识/11',3)
raw('QP替换','按点替换参考曲线','实际 ΔR 比较一个点的总码率。分量及加权结果仅替换相应参考的一点，另三点沿用参考。四列不可相加。','qp',r+'title/片名/15 qp/QP/8/n delta_pct/实际ΔR/14/% '+comp,3)
raw('时间汇总','相同输入固定物理核心','CPU 秒数先逐点取中位数再累加。时间接近 100% 的差异需对照轮次波动和两种回退。按 QP 的列为两片对应点合计时间比。','clock_summary',h+'rounds/轮数/8/n ratio/对Current/15/p vs_off/对宏0/14/p vs_fallback/对程序回退/16/p low/轮最低/14/p high/轮最高/14/p BQMall/BQMall/14/p Johnny/Johnny/14/p Q22/22/14/p Q27/27/14/p Q32/32/14/p Q37/37/14/p worst/最慢工作点/34 worst_pct/最慢比/14/p kib/峰值KiB/13/n',3)
raw('逐点解码','每个工作点的秒数、时间比与波动','主要模型四轮，其他两轮。R1～R4 各自使用当轮 Current 的三次中位数。','clock_points',h+'seq/片名/16 qp/QP/9/n core/核/8/n cpu/秒/16/n ref/参考秒/16/n ratio/对Current/15/p R1/第1轮/14/p R2/第2轮/14/p R3/第3轮/14/p R4/第4轮/14/p kib/单进程KiB/15/n',3)
raw('存储与访存','每目标常规 bin 和全体常规 bin 的操作量','逻辑统计，未包含特征采集、最终概率映射、索引读取、访存端口复制或硬件时延。','resources',h+'model_B/固定B/12/n node_B/节点B/12/n nodes/节点数/11/n bank_trees/树数/10/n events/目标事件/14/n coverage_pct/评分覆盖/15/p checks_target/每目标判断/20/n checks_regular/每常规判断/20/n max_checks/最多判断/11/n leaves_target/每目标读叶/20/n leaves_regular/每常规读叶/20/n')
raw('局部代价','算术区间费用按事件拆分','局部节省为正表示该类符号费用下降，不等于整条码流的独立贡献。未改概率行时也可能因前序区间变化出现微小差别。','symbols',h+'target/语法/21 events/事件数/14/n used/评分/14/n changed/改行/14/n original_cost/原费用/20/n new_cost/新费用/20/n saved_bits/节省bit/19/n local_pct/局部节省/15/p')
raw('训练规模','扩大训练点内实际抽样','每个片名中各码率点分别统计。各目标的上限从 768 增加至 4096，原上限数量是同一批事件上的回算值。','training','group/任务/10/n cfg/配置/10 title/语法/23 events/事件/17/n cap768/旧上限数量/18/n fit/拟合保留/17/n multiple/倍数/19/n')
raw('各模型样本','实际激活记录','模型拟合样本以该分支或组合在拟合条件下的实际激活记录计数。与总样本池区分。','models','group/任务/10/n mask/掩码/10/n method/模型/15 conditions/信息/72 active_records/激活记录数/19/n model_B/固定B/13/n identity/标识/12 physical/依赖/21')
raw('训练集','仅 BVI-DVC','29 个片名，137 条已有训练码流。没有在 BQMall 和 Johnny 上重估参数。','bvi_sources','title/片名/46 cfg/配置/10 qp/QP/10/n width/宽/11/n height/高/11/n frames/帧数/11/n case/输入/64')
raw('最慢点复查','主计时的最慢点单独复测','只复测每项全开的一个最慢工作点。单路运行，每个程序六次，三个程序六种排列各一次。原来结果保留，未回填。','single_check','group/任务/10/n method/全开组合/14 case/最慢工作点/36 core/核/9/n main/主测/15/p ratio/单路复测/15/p vs_fallback/对回退/15/p single_low/轮最低/14/p single_high/轮最高/14/p '+' '.join('S'+str(j)+'/排列'+str(j)+'/14/p'for j in range(1,7)))
save()
with ZipFile(F)as z:
 assert not z.testzip() and len(counts)==23
 for j,n in enumerate(counts,1):
  t=ET.fromstring(z.read(f'xl/worksheets/sheet{j}.xml'))
  assert len(t.find('{*}sheetData'))==n+3,(j,n)
  if j==3:
   for i,a in enumerate(mats,4):
    for k,v in enumerate(['LB','RA','LB_time','RA_time'],5):
     if a[v]is not None:assert abs(float(t.find(f'.//{{*}}c[@r="{col(k)}{i}"]/{{*}}v').text)*100-a[v])<1e-9
print('Validated',counts)
