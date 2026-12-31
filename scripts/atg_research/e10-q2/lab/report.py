from metrics import *
def pc(v,n=4):
 return '—'if v in ('',None)else (f'{float(v):.{n}f}%').replace('-','−')
def row(a):return '| '+' | '.join(map(str,a))+' |'
def grid(h,t):
 z=h.split();assert all(len(r)==len(z)for r in t),h
 return '\n'.join([row(z),row(['---']+['---:']*(len(z)-1)),*[row(q)for q in t]])
tops=['R','S','K','V']
def make():
 dd=idx(get('direct'),'trial','ref','scope','cfg')
 tt=idx(get('timing'),'block','cfg','name','ref')
 key=idx(get('key'),'variant','unit','cfg')
 def r(n,k='Current',w='main',c='LB'):
  return dd[real(n),real(k),w,c]
 def x(n,k='Current',w='main',c='LB'):
  return pc(r(n,k,w,c)['bd_611_pct'])
 def pair(n,k='Current'):
  return [x(n,k,'main',c)for c in cfgs]
 def extended(n,k='Current'):return [x(n,k,w,w[:2])for w in ['LB7','RAC']]
 def two(t,u,h='cpu'):return [pc(key[t,u,c][h],3)for c in cfgs]
 def scope0(u):return {'06':'Q06','14':'Q14','Pair':'两族','F':'完整'}[u]
 overview=[];cost=[];wt=[];advantages=[]
 for u in ['06','14','Pair','F']:
  for t in tops:
   name=t+'-'+u;k=key[t,u,'LB']
   overview.append([scope0(u),t,k['id'],k['n'],k['weight_B'],*pair(name),*pair(name,'R-'+u),*two(t,u)])
   if u!='F':
    va=[key[t,u,c]for c in cfgs]
    cost.append([name,k['n'],k['weight_B'],*[round(float(q['mean_loads']),3)for q in va],*[round(float(q['per_bin']),5)for q in va],max(int(q['peak'])for q in va)])
   for c in cfgs:
    z=tt['main',c,name,'R-'+u]
    if t!='R':
     wt.append([name,c,*[pc(z[b],3)for b in ['pct','low','high','leave_low','leave_high']],str(z['wins'])+'/8',pc(z['peak'],2),z['worst']])
  if u in ('Pair','F'):
   for t in ['S','K','V']:
    a=[float(tt['main',c,t+'-'+u,'R-'+u]['pct']) for c in cfgs]
    advantages.append([t,scope0(u),*map(lambda b:pc(b,3),a),'两配置点估计均未增加'if max(a)<=100 else '至少一项点估计上升'])
 def shell(t):
  return [pc(tt['main',c,t+'-F','Previous']['pct'],3)for c in cfgs]
 def variants():
  seen=[]
  for t in ['R','S','K','V','O','D','B','A','U','G','J','H','P','L','T','SK','KS','ST','TS','Lock','Abs','Gate','Sign','Alone','Equal']:
   v=key[t,'Pair','LB']
   seen.append([t,v['id'],v['n'],v['weight_B'],*pair(t+'-Pair','R-Pair'),*extended(t+'-Pair','R-Pair'),*pair(t+'-F','R-F'),*two(t,'Pair','vs_parent')])
  return seen
 inc=[ [a['variant'],a['target'],a['cfg'],*[pc(a[k])for k in ['standalone','delta','after_other','last','alone_full','after_swap']]] for a in get('increment')if a['scope']=='main'and a['variant']in tops]
 task=[ [a['solo'],a['title'],a['cfg'],*[pc(a[k])for k in ['standalone','vs_old','last']]]for a in get('parts')if a['tag']=='S'and a['scope']=='main']
 joint=[]
 for a in get('joint'):
  if a['scope']not in ('main','LBC','LBE','LB7','RAC','hold','extra','later')or a['variant']not in tops:continue
  joint.append([a['variant'],a['cfg'],a['scope'],*[pc(a[k])for k in ('pair_current','pair_delta','in_full','full_current','full_delta')],a['wins_full']+'/'+a['npoint']])
 locked=[[n,*sum([pair('Lock-'+u,n+'-'+u)for u in ('06','14','Pair')],[]),*extended('Lock-Pair',n+'-Pair')]for n in ['Abs','Gate','Sign','Equal','Alone']]
 mat=idx(get('choices'),'f','tag');dev=idx(get('dev_summary'),'f','variant')
 ftable=[]
 for f in ['2','3']:
  for t in ['S','K','V']:
   m0=mat[f,t]['variant'];b=next(q for q in get('banks')if q['f']==f and q['variant']==m0);y=dev[f,m0]
   ftable.append([t,b['task'],m0,b['n'],b['bits'],b['active'],b['shared'],b['opposite'],b['novel'],*[round(float(y[k]),1)for k in ['valLB','valRA','score']]])
 extra_rows=[[t,*shell(t)]for t in tops]
 bins=' '.join([str(max(int(q['kib'])for q in get(j)))for j in ['inputs','final','cpu']]).split()
 single=[]
 for t in tops:
  for q in ['06','14']:
   a=t+'-'+q;single.append([a,*extended(a),*extended(a,'R-'+q)])
 worst=[[n,*[pc(tt['main',c,n,'Current']['pct'],3)for c in cfgs]]for n in ['Previous','R-F','S-F','K-F','V-F']]
 ret=[]
 for t in tops[1:]:
  ret.append([t,*pair(t+'-Q','R-Q'),*extended(t+'-Q','R-Q'),*pair(t+'-F','R-F'),*extended(t+'-F','R-F')])
 outside=[ [a['name'],a['cfg'],a['ref'],pc(a['bd_611_pct'],5),a['wins']+'/'+a['seqs'],pc(a['low'],5),pc(a['high'],5),a['worst']] for a in get('outside') if a['name'].split('-')[0]in ('K','V','S') and a['ref'].startswith('R-')]
 body=f'''# NJ3-Q2　预测模式与 LFNST 索引的多任务共享

2026-12-28　基于 NJ3-Q1 的宏 386，独立副本。父版工程 SHA-256 为 93c17092fe01e8e5067372441d29ef69d122063908239f921e64c58d39253b0e，父版报告提交 e97672a8f6026395660b8d0bb86abc3e5ced7def，工程按交付包及变更文件指纹定位。研究问题是同一族内的多个语法判断能否共用一套表项，在原表数和实测解码时间下进一步节省比特。

## 主要结论

- 两族内分别联合训练四个任务，八个任务共用同一训练方法。两族之间独立分配地址和权值，允许分别启用、合开以及替换宏 386 中的对应部分。保留 N1 M30、N4、N5、其他 N 族和 Q 内其他预测器。
- 开发集预选 S 保留 10＋18 张表。主窗两族合开从 {' / '.join(pair('R-Pair'))} 到 {' / '.join(pair('S-Pair'))}。直接对照原两族再节省 {' / '.join(pair('S-Pair','R-Pair'))}。下文成对数字均按 LB、RA 排列，负值节码。
- K 用 8＋12 张表，权值少 320 B，主窗两族合开 {' / '.join(pair('K-Pair'))}。V 允许重新选址，部署时只用非负任务倍率，主窗合开 {' / '.join(pair('V-Pair'))}。V 在主窗和较大集合上回填 386 的增量都超过 S。V 是观察测试结果后关注的对照，预选身份仍为 S。
- Q06 的主要新增能力在 TIMD。Q14 的帧内两阶段改善较清楚，帧间后续判断仍有反例。负号有局部价值，跨内容的一致优势有限。应保留可取零的任务系数和联合选址，允许反号参与离线搜索。
- 表数及访问上限达标。主窗合开时间均略降。回填整模的 RA 比同程序原 386 多用 0.024%～0.203%，对旧 Q1 可执行文件则略降。轮间波动大于这部分差距，严格不增的目标尚不能确认。重点版本与同一程序的原实现比较如下。

{grid('方案 范围 LB/原版 RA/原版 同时满足时间预算',advantages)}

## 主窗独立收益及成本

主窗为 BQMall、Johnny 等权，LB_HIGH 起点均 64，32 帧。RA_HIGH 分别从 256、64 开始，33 帧。QP 22、27、32、37。下表为 6∶1∶1 BD-rate。增量是匹配范围的 R 直接作锚。时间对独立原始重训练 Current，100% 为持平。B 列仅为有效权值，含地址的硬件计数另见下文。

{grid('范围 方案 宏 表数 B LB/Current RA/Current LB增量 RA增量 LB时间 RA时间',overview)}

### 两种添加顺序

独立表示单族对 Current。后加为从另一新族单开到两族合开。末加为在完整版本中只关闭这一族再开启。先换为从 386 仅替换该族，后换为另一族已换新再替换该族。末加含原有能力，先换与后换隔离本轮贡献。每列直接从两条曲线计算，禁止把两项单开相加代替实测组合。

{grid('版本 族 配置 独立 独立增量 后加 末加 先换 后换',inc)}

### 融入 Q 与完整方案

Q 对照保留 Q 中原有其他族，仅对 Q06、Q14 换模。完整结果再保留 N 部分。两组参照分别是宏 456、386。以下均为直接增量。

{grid('版本 Q主LB Q主RA Q七片LB Q四片C-RA 完整主LB 完整主RA 完整七片LB 完整四片C-RA',ret)}

## 构造与训练

### 任务和因果边界

- Q06 的四路分别为预测类型 c=70～71、TIMD 相关 98～101、亮度参考及候选 72～86、剩余预测工具 87～97 和 102～106。分支前有语法族过滤，c 指真实上下文编号。
- Q14 的四路为帧内起始 1219～1220、帧内后续 1221～1222、帧间起始 1223、帧间后续 1224～1225。先前解析的末位置和分量存在性可用，后续幅值与符号在 LFNST 判断时尚不可用。无位置记录走原默认值。
- 候选输入还包括现有概率状态、语法路径、块几何、邻域预测及已有纹理摘要。沿用宿主本身已有的信息获取机制，包含现有参考相关信息。没有为这两族新增参考图访问或跨帧状态。S、K、V 不维护额外的跨 bin 历史。LB 和 RA 采用相同的定点规则。
- 同一族的任务以一个 bank 表示。每张表以六个二值条件组成 0～63 地址。一个条件直接读可用信息，不取上一张表的输出。训练时的逐层构造无需部署到解码流程。

### 从共享投影到整数实现

对基准概率行 r，取 p₀=(2r+1)/1024。第 j 张表给出针对不同地址的公共形状 θⱼ(a)，四个任务各用一个离散系数 mⱼₜ∈{{−2,−1,0,1,2}}。拟合分数为 logit(p₀)+Σ mⱼₜθⱼ(aⱼ)。同地址函数的四路校正构成秩一矩阵，多个表相加。系数首个非零为正，去掉公因子，消除符号和尺度重复。四任务共 272 种规范方向。零表示跳过该表。

以带权对数损失作二阶展开。对一张表先减去旧项的线性影响，记各任务各地址的目标负梯度和为 gₜₐ、曲率和为 hₜₐ。对方向 m 的一阶项 Gₐ=Σₜmₜgₜₐ，二阶项 Hₐ=Σₜmₜ²hₜₐ。令 s=‖m‖²/4，L 为六位地址相差一位即相连的图拉普拉斯。正则后的近似目标为

`½ θᵀ[diag(H) + s(2I + λL)]θ − Gᵀθ`。

矩阵正定，因为 s>0、H 非负、L 半正定。解线性方程即可得唯一条件最优值，预期局部下降为 ½Gᵀθ。若两任务的梯度在高占用地址方向相反，反号使 G 保留这部分共同结构。同向任务可直接共享，低相关任务可取零。此结论只适用于给定地址和二阶局部模型。地址筛选先对角近似，再精确求解排名前五的方向。贪心选表后进行交替方向扫描，最终五遍浮点坐标更新和两遍离散修正，未声称全局最优。

整数部署计算 `d=Σ mⱼₜ stepⱼ(qⱼ[aⱼ]−zeroⱼ)`。单位 ln(2)/64，步长取 1、2、4、8、16 且与最大任务倍率的积不超过 16。按曲率加权选择步长与零点。Q06 主方案用八位、零点 128，Q14 用四位、零点 0～15 逐表选择。最终取 `clamp(d+194,0,384)>>2` 映射至原有 97 行整数概率映射。单次累计上界可保守取 18×16×255=73,440，代码用 32 位有符号数。Q06 只在已有有效 qp 字段 1～94 时使用短档，字段通常为实际切片 QP 加 64。Q14 不缩短。后续概率状态和算术机沿用原逻辑。

以 S 的 Q06 第二张表为例，系数为 (1,−2,0,−1)，步长 1。若该地址去零点后为 3，则四任务取得 3、−6、0、−3。第三任务省去该表的判断及读取。一个事件只走一项任务。Q14 第四张表的系数为 (2,−2,−2,−1)，步长 2，可由符号及移位实现。零点偏置折入常数，四路局部累加后汇总。

### 数据边界与选型

复用 BVI-DVC 独立 29 源 137 条 Current 码流，共 3,110 帧次。23 源 102 条用于构造地址和筛选，6 源 35 条留作开发。按码流及任务分别作蓄水池抽样，Q06 从 10,559,909 个事件保留 4,683,093 个，Q14 从 3,105,865 个保留 2,257,044 个。训练样本按原始数与保留数之比校正，乘以截断的 √(120000/N)，再平衡 LB、RA 基础权重。Balance 另按任务量调整。测试保留全部事件。

两个地址库以 33、34 个已有候选为起点，在 23 源上学习 48、80 个新地址。训练设计 32 个，另有四个固定旧址的对照，共 36 个开发分支。开发指标是每百万目标事件相对原表的名义比特变化，取 0.35×(LB+RA)+0.30×较差通道。S 在有符号候选中预选，K 在最多 8＋14、短档最多 5＋14 的子集中预选。锁定后使用全部 29 源重新估计权值与允许调整的方向。39 套不同最终库包含同址对照，12 项 S/K/V 设计与定稿复跑的哈希一致。另从两族采集文件重建八批候选地址，重新投影全部 BVI 事件，经独立重编训练程序复算，12 项指纹再次完全一致。

{grid('方案 家族 拟合 表数 位宽 四任务上限 共享 反向 新址 开发LB 开发RA 评分',ftable)}

开发组对本轮新址学习独立。旧 R1 和历史地址带有先前训练经验，其中 R1 用过完整 BVI 集合。所有 CTC 工作点与 BVI 输入无序列名或流指纹重合。本轮没有使用 CTC 训练。测试窗口过去已观察，算法构想也受到此前实验启发。V 的优点属于本轮观察，后续建议在未选用的新内容上确认。

## 有符号机制究竟贡献多少

固定 S 的入选地址，以 Lock 固定最终四个任务系数并从零重估。Abs 取绝对值，Gate 只保留非零开关，Sign 去掉倍数 2，Equal 强制各路为 1，Alone 按固定轮转给每表分配一个私有任务。所有行都重新估计表值。下表以 Lock 为试验，上述删改为对照。Lock 与 S 拟合顺序不同，S 另有方向更新。Alone 只代表一种机械私分，须同时看可自由选择私有地址的 U。

{grid('参照 Q06-LB Q06-RA Q14-LB Q14-RA 合开LB 合开RA 合开LB7 合开RA四片C',locked)}

严格同址时，负号在 Q14 两配置和 Q06 的 LB 有小幅贡献。Q06 的 RA 无明显优势。强制所有表所有任务使用相同倍率损失更大。开放地址重选后，V 可以用其他条件替代原先的反向修正。V 的候选字典包含带符号归纳的地址，最终系数只取 0、1、2，表值仍可正可负。

### 不同限制下的完整对照

各列对同范围原方案。O 为原地址同向重拟合，D 在原地址上学方向，B 从旧地址库重选，A 全同向且可换址，U 每表只给一个任务且可自行选址，G 绑定 Q06 后两路及 Q14 同帧型两路，J 统一 λ=130。H 放开更多历史输入。P 交换两族位宽并减少 Q14 表数，L 为 7＋12，T 为 5＋8。两字母组合依次代表 Q06 和 Q14。计时中 S、K、V 为六轮，其他实测备选仅两轮，横线为未计时。

{grid('方案 合开宏 表数 B 合开LB 合开RA 合开LB7 合开RA四片C 整体LB 整体RA LB时间/原两族 RA时间/原两族',variants())}

## 子任务和内容差异

{grid('单开任务 子任务 配置 对Current 对原任务 族内末加',task)}

TIMD 的作用在 RA 更突出。Q06 预测类型单开对旧任务有退步。Q14 帧间起始判断贡献了多数 LB 独立收益，帧间后续在 RA 主窗族内末加略为不利。单个任务承担了独立标识开销，需结合末加结果判断，尤其在高 QP 和短窗上。下表用更大集合复核两个任务族。

{grid('单开 LB7/Current RA四片C/Current LB7/原族 RA四片C/原族',single)}

{grid('版本 配置 样本 合开/Current 合开/原两族 完整/507 完整/Current 完整/386 完整胜点',joint)}

窗口起点如下。hold 复核 LB 的 BasketballDrill 64、FourPeople 96 及 RA 的 RaceHorsesC 128、BlowingBubbles 256。extra 为 LB 的 BasketballDrill 384、Johnny 352 及 RA 的 BasketballDrill 192、PartyScene 96。later 为 LB 的 PartyScene 320、KristenAndSara 448、RaceHorsesC 32 及 RA 的 BQSquare 96。LBC 与 LBE 分取四片 C 与三片 E，LB7 各取一个位置。RAC 为 RA 四片 C。各汇总有交叠，不能重复平均。三套新方案在 RA 的 extra 上都出现回退，主窗含 Johnny，主窗增量不宜外推到整套 RA。

### 排除主窗两片后的敏感性

前述扩展集合仍含主窗。另一次剔除 BQMall 和 Johnny 的所有位置。剩余 LB 五片共六段，BasketballDrill 两个位置先取平均，RA 五片共五段，包含两片 D。每片等权，轮流再排除一片，表中列出余下四片均值的上下界。此为事后稳健性分析，未新增测试内容。胜片指直接 BD-rate 严格小于零。

{grid('方案 配置 参照 增量 胜片 留一低 留一高 最差片',outside)}

剔除后 V 两族合开仍节省 LB 0.01051%、RA 0.00648%，V 完整版相对 386 仍节省 0.01086%、0.00486%，再去掉任意一片时四项均值仍保持节省。V 的 Q14 单开在 RA 五片反而高出 0.00033%，其中四片节省也没能抵消 BasketballDrill 的退步。K 的 Q14 同项为 −0.00086%。对 RA 应把主要新增收益归于 Q06。建议保留 K 的 Q14 作为低资源备选，尚未验证 V 的 Q06 与 K 的 Q14 的混合版本。

## 解码时间和资源

16 个主窗工作点，固定每点同核，最多六个不同核并行。每点预热两次，主组 18 种身份各六轮。分层打乱并逆序配对，另有补充组 18 项两轮。共 2,336 条对应日志逐帧 MD5 通过。使用进程用户加系统 CPU 秒，先逐点取中位数，再按配置求和后相除。启用相同 MD5 核验，不输出重建。逐轮列为独立一轮在八个点上的比值范围，留一列为每次排除一个点重算的范围。这些范围仅描述敏感性。

{grid('试验 配置 对同版原型 轮低 轮高 留一低 留一高 更快点 最坏比 最坏点',wt)}

相同程序的 R-F 使布局和分派开销可辨认。再把测试的完整版本直接对照旧 Q1 程序运行原 386 的用时。原程序完全独立，输出重建一致。六轮中原两族相对各自工作点中位数的绝对偏差中位数为 LB 0.65%、RA 1.27%，完整原版为 1.07%、1.26%。因此 0.024% 的额外耗时不足以支持提速或变慢的强结论。

{grid('完整版本 LB/旧程序 RA/旧程序',extra_rows)}

{grid('计时身份 LB/Current RA/Current',worst)}

### 访问与存储

{grid('版本 权值表 权值B 目标均读LB 目标均读RA 全常规均读LB 全常规均读RA 单次峰值',cost)}

全常规均读指两族权值访问总数除以整个窗口全部常规 bin 数。一次有效表读有六个地址判据，条件共用时机器指令可能更少。表与表无数据串联，但基础特征读取、任务选择和最终概率映射仍需时间。S、K、V 无新增持久动态预测状态。部署可将任务选择固化为组合逻辑，软件实验还保留多模式分派。按每表四个三位方向系数的直接紧凑表示，28 表需要 42 B，20 表需要 30 B。若另将六对特征编号和阈值各按 8 位和 16 位、步长与零点合为 1 B，则额外预留每表 19 B，再加前述方向。此为可编程硬件的示例预算，不含固定字段生成逻辑、原有映射、状态和控制。部署源码把阈值、方向与倍率编入指令。表数和权值达标不能单独证明净硬件存储下降。

为支持复核，编译的研究程序同时保留原路径及 39 套新库，共新增 507 张物理权值表、22,272 B 权值，另有 214×8 B 任务映射与其他选择数据。实测新解码器相对 Q1 的 .text 从 5,786,565 到 6,045,861 B，.rodata 从 22,586,512 到 22,617,744 B。这是多模式程序的代价。没有把公共滤波或其它优化计入收益，也没有进行 RTL 综合。

## 可复核性与限制

- 固定决策整数量化和 CABAC 重放，221 个实际身份，224 个逻辑名，64 点共 14,144 份。逐点重建原 Current 和六种旧身份，448 份文件逐字节复现。计入每段 24 或 48 bit 的实验 SPS 扩展，去掉核验 SEI。采用同一 PSNR，按每片 Y/U/V 分别 PCHIP 四点，再 6∶1∶1 加权并对片等权。单 QP 敏感性只替换该工作点。完整模型结果仍为短窗固定路径重放。本轮没有进行新一轮全帧或服务器编码。
- 共 636 次原生解码核验，其中 440 个三帧前缀覆盖全部非零身份，16 次整段 YUV 比对，另有 180 次扩展工作点解码。原生复编码仅 9 个 128×128 RaceHorsesC 小样，QP37。含 LB 5 帧、RA 41 帧和从 32 帧 CRA 重入，另验分析器及旧程序拒读新身份。没有在所有测试窗口做原生复编码。宏 0 有十个关键编译单元语法检查及 Current 重放，完整工程重构建采用默认 508。未用宏 0 完整新编编码作为时间锚。
- 使用分层采样、两路拟合、三路采集和构建。BVI 采集、最终拟合、解码计时单进程峰值分别为 {'、'.join(bins)} KiB。计时前环境曾两次中断，重新核验并补齐 6 项重放与 166 条缺失或不完整的解码核验。正式轮次单独执行。原版本未覆盖，DQ8 保持暂停。
- 交付包含 source.zip 内 324 个既有文件，相对 Q1 改 7 个文件。独立工程含宏表、版本表和构建说明。解压后在空目录用 HHI_JOBS=3 make -j 完成全工程构建，抽查 6 个可执行文件的二进制指纹均与计时工作目录的构建不同，已在 apps.csv 分列。重编的 508 编码器复现 LB 5 帧码流和重建，普通解码器复核 7 份小样，分析器复核其中 6 份 LB 重建。计时只采用原测量目录中的程序，未混用两次构建的时间。结果包提供权值、实验快照、逐点与计时数据、可离线复算程序。未随包附带原视频、码流、数 GB 事件文件及构建产物。

## 下一步

若以当前证据挑选整模，优先以 V（567）作为效率候选，K（517）作为资源候选，S（508）保留为开发集选定的有符号参照。只在独立数据中再次观察到反向残差时保留负号。下一轮最值得验证的是保留 TIMD 改善的同时恢复 Q06 预测类型，并在相同地址预算下允许 Q14 帧间后续跳过无效表。须先用 BVI 留源冻结，再用未参与候选比较的新窗口确认，避免对现有 CTC 结果反向调参。
'''
 hand='''# NJ3-Q2 本地实验交接单

1. 本轮目录 NJ3-Q2，报告分支 `codex/atg-e10-mixed`。用 NJ3-Q2-HHI.zip 独立工程，或将 source.zip 放入同版本 NJ3-Q1 宿主。按 Q2-modes.csv 和 Q2-links.csv 选组。
2. 唯一选组宏 `source/Lib/CommonLib/TypeDef.h` 内的 `JVET_BJUT_NJ3_MODE`。0 原始重训练 Current，原 458/462/506/386，S 509/510/511/508，K 518/519/520/517，V 568/569/570/567。依次为 Q06、Q14、合开和完整。默认 508，SPS 0xB103。507 为完整移除两族。
3. 先比较单开与合开对 Current，再比较同范围原模型及完整对 386。额外保留 No、Only 与 507 对照。各版本独立目录，不按配置换模型，使用同一批冻结权值。
4. 复用 cases.csv 64 点，主窗 BQMall、Johnny 的 LB_HIGH 32 帧和 RA_HIGH 33 帧，四点 QP22/27/32/37。开关、位置、输入指纹及帧内周期沿用原设置。逐点保存总码率与 PSNR，逐片分别 PCHIP 再 6∶1∶1，按片等权。失败不补点。
5. `HHI_JOBS=3 make -j`，核验 EncoderApp、DecoderApp、DecoderAnalyserApp。原生核验使用逐帧 MD5，16 点同核六轮交替计时，最多六路。补充两轮单列。原生小样不混入 BD。
6. 结果包解压后运行 `python3 -B recheck.py` 复核全部曲线。使用既有 BVI 事件复训的命令见 README.md。未经另行安排不开展正式全帧及服务器测试。'''
 put(release/'Handoff.md',hand+'\n')
 put(release/'NJ3-Q2.md',body+'\n'+hand.replace('# NJ3-Q2 本地实验交接单','## NJ3-Q2 本地实验交接单')+'\n')
if __name__=='__main__':make()
