from cells import *
counts=[]
def new(n,t,d,h,a,w,k=2,height=23):
 counts.append(len(a));sheet(n,t,d,h,a,w,k,height)
def raw(n,t,d,which,spec,l=2):
 if not (tables/(which+'.csv')).exists():return
 cols=[s.split('/')for s in spec.split()]
 def get(q,k):
  v=q[k[0]]
  if v in (None,''):return None
  if len(k)==3:return v
  if k[3]=='n':return int(v) if v.lstrip('-').isdigit()else float(v)
  return effect(v) if k[3]=='%'else pct(v)
 ar=[[get(q,k)for k in cols]for q in read(which)]
 new(n,t,d,[s[1]for s in cols],ar,[int(s[2])for s in cols],l)
c='cfg/配置/10 ';m='mode/编号/10 ';k='method/版本/17 ';s='seq/序列/21 qp/QP/10/n ';r='candidate/目标/19 reference/参考/19 ';b='bd_y_pct/Y/15/% bd_u_pct/U/15/% bd_v_pct/V/15/% bd_611_pct/加权/16/% '
raw('关键结论','拟合区间外四片等权结果','主窗和补充窗各两片。直接与指定参考作四点比较，负值节码。LB 和 RA 片名不同。原 M1 拟合内 16 点严格单列。','combined',c+m+k+b+'vs_M1/对旧M1/16/% vs_R1/对BVI重训/16/% wins_M1/胜M1点数/14/n wins_R1/胜R1点数/14/n titles/片名/54')
raw('片源敏感度','每次移除一条拟合外序列','在原有 4 片范围中每次只对剩余 3 片等权平均。没有重新拟合。wins 统计剩余 12 点的节码点数。','omit',c+r+'omitted/去掉的片名/23 '+b+'wins/节码点/12/n')
raw('三批窗口','研发、补充、历史拟合内','main 是主窗，hold 是双方拟合区间外补充窗，old_fit 即 M1 的原拟合内。每个配置两片各四点。主要看 38 对 01 与对 03 的区别。','validation',c+m+k+'set/范围/14 '+b+'vs_M1/对M1/16/% vs_R1/对R1/16/% wins_M1/胜原版/11/n wins_R1/胜重训/11/n')
raw('机制对照','直接换参考重新积分','仅对照使用相同片源、相同 QP 的两条曲线。每个配置 8 点。两端重新拟合的差异并非严格可加。时间比为各自所有计时轮次的 CPU 合计之比。','contrasts',c+'change/改变项/29 '+m+'ref/参考号/13 '+k+'baseline/参考模型/17 '+b+'BQMall/BQMall/16/% Johnny/Johnny/16/% wins/节码点/11/n time_ratio/时间比/16/t')
raw('主窗总览','50 种配置 · BQMall、Johnny','01 旧权值专用版，03 原结构 BVI 重训，21 与 30 为同参不同标识，38 与 45 为发布选择。时间为实验程序，按交付包运行应查解码统计的 38P、38C 等。','display',c+m+k+b+'BQMall/BQMall/16/% Johnny/Johnny/16/% wins/节码点/12/n vs_M1/对原版/16/% vs_R1/对同源/16/% vs_V4/对427/15/% time/时间比/16/t original/对原组3时间/18/t peak/最慢点/16/t model/权值加映射B/18/n score_bytes/评分代码B/17/n')
raw('解码统计','同核交替测量 · 两种基线','Original 为原 MA1 只开组3划分。ER1 为原重放解码程序。M1 为同权值的精简链接。P 与 C 分别为发布普通和紧凑版。Current 和 Original 每点各 26 次有效测量。','timing',c+m+k+'rounds/轮数/10/n cpu/合计秒/18/n ratio/对Current/16/t vs_m1/对原组3/16/t vs_split/对01/16/t vs_er/对ER1/16/t vs_off/对宏0/16/t low/轮间低/16/t high/轮间高/16/t m1_low/对组3轮低/17/t m1_high/对组3轮高/17/t peak/最慢点/16/t worst/最慢位置/33 faster_points/快于组3点/13/n faster_rounds/快于组3轮/14/n BQMall/BQMall/16/t Johnny/Johnny/16/t Q22/Q22/15/t Q27/Q27/15/t Q32/Q32/15/t Q37/Q37/15/t')
raw('配对时间','按共同轮数复核','全部轮次与双方相同的前 2、4 或 6 轮分别统计，低于 100% 为候选较快。','paired',c+k+'reference/参考/19 rounds/共同轮数/13/n full/全轮次/16/t ratio/共同轮次/16/t low/低值/16/t high/高值/16/t wins/较快轮/13/n faster/较快点/13/n')
raw('逐点解码','固定核 CPU 中位数','R1 至 R6 是该轮对该轮 Current 的时间比。没有安排的轮次留空。','clock_points',c+m+k+s+'core/核/10/n cpu/目标秒/16/n ref/参考秒/16/n m1/原版秒/16/n ratio/对Current/16/t vs_m1/对组3/16/t '+' '.join(f'R{j}/R{j}/14/t'for j in range(1,7)))
raw('相邻校正','相邻前后夹住的两个参照','单次相对最近前后两次参照的均值，按点取中位再按各点参考 CPU 秒数加权。delta 为校正前后差异，单位百分点。','nearby',c+m+k+'reference/参照/18 ratio/主统计/17/t nearby/相邻校正/18/t delta_pp/差异pp/21/n')
raw('局部费用','实际整数区间费用按语法拆分','正值为节省，单位 bit。包含前序区间传播，不等于实际码流 BD-rate。','stages',c+m+k+'syntax/语法类型/18 count/事件数/14/n changed/改行数/14/n current/原区间费用/21/n trial/新区间费用/21/n vs_cur_bits/对Current/21/n vs_m1_bits/对旧M1/20/n vs_r1_bits/对03/20/n checks/条件总数/16/n reads/读表总数/15/n')
raw('语法复用','QT、方向和二分三分的共享表访问','一张表的一个地址作为一个槽位，min_hit 表示每个语法至少命中的次数。至少两类语法共用才计入共用读取。','shared',c+m+k+'min_hit/门槛/11/n capacity/格数/12/n observed/有访问/13/n only_one/一类/12/n two/两类/12/n three/三类/12/n shared/共享/12/n read/总读取/16/n shared_read_pct/共享读占比/17/t')
raw('运算量','条件判断及表读取','常规位摊销包括所有常规 bin。只计价评分操作，不含输入计算、映射、状态和公共运算。','operations',c+m+k+'regular/常规位/16/n split/划分位/14/n ratio/划分占比/16/t threshold_per_regular/每常规位判断/22/n lut_per_regular/每常规位读/22/n threshold_per_split/每划分位判断/22/n lut_per_split/每划分位读/22/n peak/最多判断/13/n')
raw('存储','模型与条件','固定模型按单个激活模型计，阈值和尺度编进评分代码。grid 和 ref_access 只表示模型表达式直接用到相关字段，采集端仍可能计算它们。','models','mode/编号/10 version/模型/19 banks/分组/10/n width/位宽/10/n tables/表数/10/n weight_B/权值B/12/n odds_B/映射B/12/n model_B/模型B/12/n fields/字段种类/12/n distinct/不同判断/14/n tests/判断位置/13/n grid/标签/10/n ref_access/时域字段/13/n id/标识/13')
raw('程序规模','实际解码器 ELF 大小','text 包括只读数据，不能直接与模型存储相加。原组3包含未激活的其他语法代码，其整个函数不能作为单项占用。','binaries',m+k+'bytes/程序B/16/n text/text/16/n data/data/14/n bss/bss/14/n scorer_text/评分函数B/16/n tables_symbol/专用权值B/16/n odds_symbol/赔率B/13/n sha/SHA256/76')
raw('条件与分支','字段分组次数','axis 0 是否划分，1 共享其余三项，2、3、4 分别为 QT、方向、二分三分。审计每次条件的来源类。','banks',m+'version/版本/17 axis/头/10/n source/模型来源/18 tables/表数/10/n conditions/条件数/11/n distinct/去重数/12/n fields/字段数/12/n bias/偏移/11/n '+' '.join('use_'+p+'/'+p+'/9/n'for p in 'BPSFHAGVMRX'))
raw('实际字段','逐头使用的字段及具体表达式','同一字段可在不同位置反复使用，cuts 表示不同阈值数。每种评分版本单列。','uses',m+k+'axis/头/10/n field/字段号/12/n group/来源/11 used/条件出现数/15/n cuts/不同阈值数/16/n expr/表达式/58')
raw('尺度','四位量化的每表步长','列出各组表的步长和合并偏移，01～03 步长固定。八位两组为额外诊断。','steps',m+k+'axis/头/11/n tables/表数/11/n predicates/不同判断/14/n fields/字段数/12/n bias/偏置/13/n '+' '.join('step'+str(j)+'/步长'+str(j)+'/12/n'for j in (1,2,4,8,16)))
raw('BVI样本','BVI-DVC 按片源分组','fit、dev 合计为 train，重复时间位置按码流计。两组划分位使用相同码流，帧数不能跨组累加。','data','bank/组/10/n '+c+'part/阶段/12 files/码流数/12/n titles/源数/12/n frames/累计帧/13/n events/全部事件/18/n kept/抽取样本/18/n')
raw('计价权重','各 QP 在拟合池中的权重份额','每配置合计 100%，默认和 38 号分别按事件数与原始整流码量的平方根近似，45 号用有截断的整流倒数。','weight_share',c+'qp/QP/10/n streams/点数/12/n weight/默认/18/t cost/45倒数/18/t clip/38平方根/18/t blend/混合/18/t')
for g,z in [('主窗',''),('补充','hold_'),('原拟合','extra_')]:
 note={'主窗':'BQMall、Johnny。已用于研发筛选。','补充':'双方均未拟合的区间。RA 另含 D 类 BlowingBubbles。','原拟合':'与原模型拟合窗口重叠，不计入拟合外结论。'}[g]
 raw(g+'逐点',g+'逐点实际码率及 PSNR',note+' 实际码量去哈希，保留实验标志。',z+'points',c+m+k+s+'start/起点/11/n frames/帧数/11/n bits/目标bit/17/n ref_bits/参考bit/17/n signal_bits/标记bit/12/n delta_pct/码率变化/16/% rate_kbps/kbps/18/n anchor_kbps/参考kbps/18/n y/Y/16/n u/U/16/n v/V/16/n')
 raw(g+'逐片',g+'分量与加权结果',note+' 每片独立四点积分，负值节码。',z+'curves',c+r+'title/片名/22 '+b+'wins/节码点/11/n measured_points/实测/12/n imputed_points/补点/12/n status/状态/15')
 raw(g+'逐QP',g+'逐 QP 替换',note+' 直接码率为该点实际变化。其余列仅替换目标 QP，其余三点不变。',z+'qp',c+r+'title/片名/22 qp/QP/10/n delta_pct/直接码率/15/% '+b+'status/状态/14')
raw('全部参考','主窗 5,306 个直接比较','按候选和参考筛选，原始分量与 6∶1∶1 分别列出。','summary',c+r+b+'wins/节码点/12/n worst/最差单点/16/% header_free/去标识/16/% BQMall/BQMall/16/% Johnny/Johnny/16/%')
save()
assert len(set(x[0]for x in sheets))==len(sheets)
with ZipFile(F)as f:
 assert f.testzip()is None
 for i,cnt in enumerate(counts,1):
  assert f.read(f'xl/worksheets/sheet{i}.xml').count(b'<row r=')==cnt+3
print('checked',sum(counts),'records')
