from thirtytwo import *
def num(x,d=5):return f'{float(x):.{d}f}'.replace('-','−')
def matrix(h,rows):
 hdr=h.split()
 assert all(len(r)==len(hdr)for r in rows),h
 return '\n'.join('|'+'|'.join(map(str,u))+'|'for u in [hdr,['---']*len(hdr),*rows])
def tables():
 pair=('LB','RA');p={}
 def cell(table,key,**info):
  q,=[v for v in tab32(table)if all(v[k]==str(t)for k,t in info.items())]
  return q[key]
 defs=[('0','全初值，冻结'),('2','零初值，快速'),('3','零初值，标准'),('6','50%，标准'),('9','75%，标准'),('12','100%，标准'),('15','100%，慢一档'),('18','112.5%，标准'),('22','100%，缓慢回归'),('24','100%，逐步放开')]
 for kind in ('Z','S'):
  p[kind]=matrix('方案 开发LB 开发RA 复核LB 复核RA LB增量 RA增量',[[v,*[num(cell(key,'total',name=kind+k,cfg=c))for key in ['prior_select_summary','weigh_summary']for c in pair],*[num(cell('weigh_summary','increment',name=kind+k,cfg=c))for c in pair]]for k,v in defs])
 p['static']=matrix('初始方案 Tiny31·LB Tiny31·RA Pair31·LB Pair31·RA Quad31·LB Quad31·RA',[[n,*[num(cell('hold_summary','increment',base=n,online=t,cfg=c))for t in ('Tiny31','Pair31','Quad31')for c in pair]]for n in ('Current','567','Z4','Lite28','Lean29','Cold30','Slim30','Joint24')])
 p['online']=matrix('学习方式 LB增量 RA增量 LB胜点 RA胜点',[[title,*[num(cell('readout_summary','increment',label=n,cfg=c))for c in pair],*[cell('readout_summary','win',label=n,cfg=c)for c in pair]]for title,n in [('仅稠密','Dense_8'),('仅分组','Sparse_8'),('两支各自更新','Mixed_8_sep'),('统一后只保留稠密','Mixed_8_onlyX'),('统一后只保留分组','Mixed_8_onlyY'),('切断反馈求导','Cut_8'),('统一更新','Mixed_8'),('保留已有稠密步长','Mixed_8_old'),('复用观测地址','Direct_8_old')]])
 p['budget']=matrix('选择 动态B 条件数 LB写入 RA写入 LB增量 RA增量',[[name,*[cell('front',k,name=name,cfg='LB')for k in ('bytes','terms')],*[num(cell('front',k,name=name,cfg=c))for k in ['reads','earned']for c in pair]]for name in ('B64','B128','B256','B512','B512M','B512T','Large')])
 p['shape']=matrix('单项条件 Current·LB Current·RA Slim30·LB Slim30·RA Joint24·LB Joint24·RA',[[f,*[num(cell('shape_summary','increment',field=f,base=b,cfg=c))for b in ('Current','Slim30','Joint24')for c in pair]]for f in ('Mask','Near','Diagonal','Count','AxisSigned','Radius','Step')])
 p['transport']=matrix('输入 Current·LB Current·RA Slim30·LB Slim30·RA Joint24·LB Joint24·RA',[[f,*[num(cell('transport_summary','increment',code=f,base=b,cfg=c))for b in ('Current','Slim30','Joint24')for c in pair]]for f in ('B','BR','BPDE','BPDELFK','BPDELRFGK')])
 p['allocation']=matrix('方案 表项状态B 行数 LB写入 RA写入 LB增量 RA增量',[[tag,*[cell('policy',k,name=tag)for k in ('state','count')],*[num(cell('project_check_summary',k,name=tag,cfg=c))for k in ('writes','increment')for c in pair]]for tag in ('Z22','ZB','ZD','ZE','ZF','S22','SA','SD','SE','SF','SU')])
 cards=tab32('cards')
 p['time']=matrix('版本 活动地址 权值B 状态对象B 最多写入 对Current% 对Slim30% 删轮下界% 删轮上界%',[[q['label'],q['weights'],q['bytes'],q['object'],q['maxOps'],*[num(cell('pilot_roll',k,label=q['label'],cfg='all'),3)for k in ('time','vsSlim')],*[num(cell('timing_check',k,label=q['label'],cfg='all'),3)for k in ('low','high')]]for q in cards])
 p['points']=matrix('编号 配置 片源 QP Current秒 567% Slim30% Warm32% Few32% Rare32%',[[v['i'],v['cfg'],v['seq'].split('_')[0],v['qp'],num(v['seconds']),*[num(cell('pilot_points','time',i=v['i'],label=n),3)for n in ['567','Slim30','Warm32','Few32','Rare32']]]for v in tab32('pilot_points')if v['label']=='Current'])
 p['file']=matrix('方案 配置 对Current节省 对Slim30增量 载荷增量 封装差 改善 持平 总点',[[q['label'],q['cfg'],*[num(q[k])for k in ('total','increment','core','wrap')],q['wins'],q['ties'],q['n']]for q in tab32('fee_check_summary')])
 return p
def text32():
 return r'''# SIR-D6-32　如何平衡初始权值、同步纠偏与更新成本

## 一　先看实测

**建议保留完整的基础表初值，只允许部分地址按最终预测误差轻度修正。** 本轮比较的三种原生实现都以 Slim30 为基础。Warm32 使用全量更新。Few32 只更新 24 张表。Rare32 只更新 8 张表。三版的初始概率表、输入、八维短历史、任务更新和实际算术引擎一致；只改变新增的地址更新范围及选中地址的步长。预训练表本身只读，各子流维护自己的偏差。没有逐帧传递模型权值。

@@time@@

CPU 时间采用 4 个开发点同核交替计时。相对 Slim30 的一列可直接看出新增成本。删轮区间表示每次删掉一轮数据、重新计算时间后的最小值和最大值。额外状态对象包括权值、地址、更新方向、计数和对齐，另有 Slim30 原来的 608 B 预测状态及 1,104 B 基础状态。三版共用原 26,704 B 有效模型，选择范围和增益常量写入生成的代码，实际程序大小另计。

**35 条复核流的实际文件码量**如下。正数表示节码，统一按 Current 原始文件比特归一。对 Slim30 的增量由同一条流的文件长度直接求差。先片内、再片间等权。复核为 6 个 BVI-DVC 历史片源，LB 19 条、RA 16 条，分别覆盖 6 源和 5 源。

@@file@@

Few32 取得全量更新约 52% 的额外收益，四点平均新增解码时间约为全量的 28%，额外状态对象约为 8%。它在历史复核流上 34 条改善、1 条持平。Warm32 有 33 条改善、2 条回退。Rare32 的时间增量对轮间波动敏感。复核和计时使用不同片源，这些结果只用于本阶段的工程取舍。没有将两组数据混算为正式性价比。

@@points@@

每个配置只用两个已有短点。LB 和 RA 分别绑定逻辑核 2、6。每点六个程序先预热一轮，再用六轮平衡顺序，使每个程序在每个位置各出现一次。逐点先取进程 CPU 秒数的中位数求比，再等权汇总。所有点保留。本轮没有测完整视频编码时间，未使用公共解码优化抵扣新增工作。

## 二　权值更新的数学构造

### 2.1　先验锚定的条件赔率

记 \(a_{jt}\) 为事件 t 在有效表 j 上的地址。实际使用的表集合只包含本次语法真正读取的项。原表的固定贡献为
\[
 b_{jt}+m_{jt}W^0_{j,a_{jt}}.
\]
不同语法任务可能共用同一表，并使用不同符号和尺度。令 \(\sigma_{jt}=\operatorname{sign}(m_{jt})\)，每个有效表地址另有计数单位为基础分数 1/256 的有符号偏差 \(D_{j,a}\)。以 \(\alpha\) 缩放初值，令
\[
 S_t=\operatorname{clip}_{[-192,192]}
 \operatorname{round}\left(\alpha\sum_j (b_{jt}+m_{jt} W^0_{j,a_{jt}})
 +\frac{1}{256}\sum_j \sigma_{jt}D_{j,a_{jt}}\right).
\]
C 的计算再乘原有左右分组的符号。初始强度作用于整项，含原点偏差。两个分数进入同一 Slim30 读出，沿用其任务适应和短历史。若选择只保留基础表，则由 Z4 的原始映射直接生成行。新偏差已经在入口影响当前概率、方向和后继状态，无需再次修正最终行。

令 q 为本次实际使用的概率行，y 为真值。对数赔率方向下的二元似然梯度与 \(y-p\) 相同。把可观察的预测误差写为
\[
 e_t=1024 y_t-2q_t-1.
\]
以 \(n_t\) 表示当前所有非零倍数的有效表项数。令
\[
 B_b(x)=\operatorname{sign}(x)\left\lfloor\frac{|x|+2^{b-1}}{2^b}\right\rfloor,\quad
 B_0(x)=x,\quad
 d_{jt}=\max(0,1+\lfloor\log_2 n_t\rfloor-r_j).
\]
无有效项时跳过。更新选中的地址
\[
 D_{j,a}\leftarrow\operatorname{sat}_{16}\{D_{j,a}-B_{10}(D_{j,a})+\sigma_{jt} B_{d_{jt}}(e_t)\}.
\]

三版都用完整初值 \(\alpha=1\)，Warm32 的加速指数 r 为零，其他版本对稀疏选择的表取 0、1 或 2。步长分母取决于原始可用表项数。即使只更新一项，仍需知道原始激活数量。估计单项成本时不能丢掉这部分工作。

### 2.2　为什么不固定一个新旧比例

在同一地址按命中顺序编号，忽略饱和和取整时，若每次释放比例为 \(\lambda\)，则
\[
 D_m=\sum_{i=1}^m (1-\lambda)^{m-i}\sigma_i 2^{-d_i} e_i.
\]
这直接来自线性递推。固定初值提供子流开始的判断，偏差项只保留与后续结果相关的误差。回归作用于偏差而非初始表。当没有可学习的系统性误差时，偏差的条件均值趋向零。固定误差序列下早期写入按几何级数被遗忘。实际误差取决于更新后的概率，不能把该展开理解成对完整系统收敛性的保证。整数舍入有死区，本版 \(|D|<512\) 时回归项取零。

若各项方向同号，步长未经归一，更新后的总扰动可随 n 等比例扩大。全量版取 \(2^{-1-\lfloor\log_2 n\rfloor}\)，使 \(n\) 倍步长落在 \([1/2,1)\)。这是选择该尺度的直接依据。原始特征、裁剪、上下文转移和取整会改变有效响应，最终仍以整流实际写入为准。

### 2.3　因果性和实例

子流入口将所有偏差清零。只用已经获得的特征选择地址。静态表和偏差共用同一地址，先读再算 q，得到真值后用同一组地址回写。编解码两端有相同的初始参数、取整、状态重置和信令，逐个符号归纳即得同样的概率行及后继状态。没有跨帧延续新增状态，旁路沿用原批量执行。

```text
start()
    reset_original_contexts_and_Slim30()
    clear_all_deltas()
regular_bin(context)
    active, addresses, signs = prior_addresses(context)
    S,C = sum_initial_and_selected_deltas(active)
    q = Slim30_read(context, S, C)
    y = arithmetic_write_or_read(q)
    error = 1024*y - 2*q - 1
    for j in selected_active_addresses
        decay_and_add(j, error, signs[j], active_count)
    update_Slim30_and_original_context(context,S,C,q,y)
```

真实示例取开发流 30 的首幅图像，事件从零计数。Warm32 在第 3 个事件的上下文为 1206。命中 15 个地址，更新移位为 4。未裁剪基础和为 45，对比分为 −399。行 384，真值 0，误差 −769。第 321 号基础行的展开地址 56 符号为正，偏差由 0 变为 −48。第 4 个事件再次命中它，未修正总和 29，全部地址的带符号偏差之和 −480，故总和为 \(B_8(29\times256-480)=27\)。行 257，真值 1，更新量 32，该偏差从 −48 变为 −16。代码用对称舍入，不能用负整数截断代替。

## 三　初始强度与学习速度

比较 19 个独立片源的既有训练轨迹、4 个开发片源的 25 条短流以及 6 个历史复核片源的 35 条短流。筛选见开发列。初值测试方案在历史复核前单独登记。历史数据在以前的项目阶段已经见过，不能当成全新内容盲测。CTC 不参与本轮训练、筛选或评测。

下表以整数算术载荷计量，按每条 Current 文件比特归一，单位为节省的百分点。前四列相对原始重训练 Current，后两列相对同一结构完整初值且关闭本轮写回。标准移位为 \(1+\lfloor\log_2 n\rfloor\)，慢一档再加一，快速则用 \(\max(0,\lfloor\log_2 n\rfloor-1)\)。标准更新不回归，缓慢回归额外减去 \(B_{10}(D)\)。逐步放开按该地址此前命中次数与 16 的比值限制读出，最多为 1，计数器另外占用存储。

### 3.1　单独考察基础表

@@Z@@

即使从零逐项学习，仍保留原来的表地址、阈值、任务划分和符号，不属于完全从零发现预测规律。完整初值加适度回归，在本次历史复核中比原表额外省 LB 0.15672、RA 0.11871 个百分点。放大初值在开发分区表现较好，在复核分区没有延续优势。逐渐放开并未显示值得为每地址增加计数器的稳定收益。

### 3.2　进入 Slim30 的完整预测

@@S@@

更新会影响基础总和、对比分和后继历史。S 列只将基础表初值置零时，原有历史读出和在线校准仍保留。不能把该行称作完整模型从零训练。完整初值加缓慢回归的额外收益约为 LB 0.05870、RA 0.05819 个百分点。初值减半时两种配置都有回退。以上差别说明不能用单独基础表的改善来预测完整版本。
'''
def experiments():
 return r'''
## 四　只更新少数表

### 4.1　筛选准则

一次事件中，表 j 在全量更新时对自然对数几率的直接贡献近似为 \(d_{jt}=\sigma_{jt}D_{j,a}\ln2/16384\)。以冻结基础模型的概率 p 为展开点，累加
\[
 g_j=\sum_t(y_t-p_t)d_{jt},\qquad
 H_{jk}=\sum_t p_t(1-p_t)d_{jt}d_{kt}.
\]
对保留强度向量 b，用 \(G(b)=g^\top b-b^\top H b/2\) 估计训练轨迹的直接改善。已有集合 b 时加入强度 s 的新行，边际项为
\[
 s(g_j-(Hb)_j)-s^2H_{jj}/2.
\]
这使共同命中的相似修正相互扣减。以原始文件比特和 \(\ln 2\) 归一，分别在配置内按片源等权，LB 和 RA 对半。访问率另按常规位数归一。只在 77 条拟合流上构造矩阵。

从空集依次贪心选择，候选强度为 1、2、4。每步减访问率的加权费用，再除以表项数量的指定次幂。Few32 允许 1,024 个偏差地址，规模指数 0.3，每个基础语法族最多 6 个候选。Rare32 允许 512 个地址，规模指数 0.5，每族最多 2 个，访问惩罚系数为 0.015。实际选择的地址数量可低于预算。选择结果在生成时固化，运行中不做矩阵运算。

该近似只估计基础分数的直接一阶与二阶效应，未计入真实轨迹因重新更新和调制引起的变化。对完整 Slim30，其全量预测的代理值甚至与真实结果异号。因此仅用于缩小候选范围，不能将数值视作可实现的码率或最优性证明。

### 4.2　复核整数载荷

Z 为单独基础表，S 为完整 Slim30。行数包含 20 个常量响应与 9 个单条件响应。旧口径只把剩余 325 组称为多条件查找表。Few32 和 Rare32 选入的 24 和 8 组均为多条件表。额外字节只计偏差值，写入为每个常规位平均需要更新的地址数。

@@allocation@@

D、E、F 按状态预算增大。比较同一类候选时，不应将 Z 版的收益与 S 版的时间拼为一个方案。实际程序把逻辑地址压紧，只为保留的偏差分配空间，未按 354×64 展开保存。对每个常规位，命中地址需要暂存到真值产生后。左、右小计使用有符号 32 位，最坏单次访问 30 项。更新分支仅在 n 非零时计算对数移位。偏差更新用 32 位中间整数后饱和到 16 位。常规位后继若访问同一地址，存在真实的读写相关。旁路位不读取这批地址。并行度、缓存行、端口需求和最坏吞吐仍需专门分析，软件时间无法代替硬件综合。

### 4.3　实现核对和失败记录

原生程序集成到既有编译路径，保留相同编译器、SSE4.1 条件和原有滤波工具。没有通用加速抵扣。第一次生成时代码内部的语法分组与选表清单使用同名变量，编译后首个常规位应写入 15 项而实际为零，第二次读出即出现差异。该构建未参加计时。修正了变量作用域，对生成的全部偏差基址集合做相等检查，再逐流核验。修复不改变预测参数和离线选择结果。

三版分别为 0xD741、0xD742、0xD743。8 条开发流与 35 条历史流逐点回放。Current 逐字节回退，Slim30 复现原码流哈希。三版共 129 条新流，3,084 帧次原生解码重建与原编码 MD5 相同，15 次标识负例全部拒绝。固定了原始编码决策，未测完整视频编码耗时。未验证多子流交错、WPP 状态转移、跨平台位精确性与 RTL。不自动开展服务器、正式全帧或 DQ8。

## 五　为什么原有在线模型不能直接叠加

### 5.1　独立读出与共同误差

将第 31 轮的三个零初值读出作为诊断。对给定算法冻结原始内部更新，使用新行进行对外算术计价，附加状态从对外预测误差更新。原模型仍保留自己的概率轨迹。增量相对每行自己的原模型，25 条开发流，单位为原始文件百分点。

@@static@@

Cold30 为去掉任务在线偏差的 Slim30。关闭原有在线适应时，第四项观测可以多省约 0.05 个百分点。保留原适应再叠加时则小幅回退。这说明两个模型共享部分误差信息。不能把两项独立节省直接相加。

把同一个语法任务的连续输入写作 x，将四个离散条件各自激活一个坐标，合成稀疏向量 h。设基础几率为 \(\ell_t\)，统一模型的预测和状态为
\[
 p_t=\sigma(\ell_t+D^\top x_t+V^\top h_t),\qquad
 (D,V)'=(D,V)+(y_t-p_t)(K_D\odot x_t,K_V\odot h_t).
\]
每种语法任务分开维护。D 和 V 从同一份误差中学习。对任意输入向量 X 与下一步状态梯度 b，贯穿误差的当前得分导数为
\[
 y-p-p(1-p)\,b^\top(K\odot X).
\]
据此在训练流上学习各方向的步长。固定八轮，从零偏差出发，分任务保持帧内次序。部署试算用 16 位整数和单个最终概率行。对照保留同一批步长，改变写入所采用的误差。下表以 Slim30 为参考。

@@online@@

保留旧的八个稠密步长、只加入共同误差训练得到的分组步长，增量优于重新学习全部参数。每组保留四个十六项偏差需要 \(37\times4\times16\times2=4736\) B。因增量较小，继续分析可删减部分。

### 5.2　按任务计算动态状态预算

在保持基础概率轨迹和主历史不受新偏差影响时，任务 g 的观测序列、当前输入和预测误差只由本任务选项决定。对同一串真值，名义费用按任务可加。令 \(d_{ga}\) 为任务 g 采用选项 a 的名义费用改善，\(b_{ga}\) 为偏差数量，\(u_{ga}\) 为访问成本，动态规划为
\[
 V_g(B)=\max_{a:b_{ga}\le B}
 \{V_{g-1}(B-b_{ga})+d_{ga}-\lambda u_{ga}\}.
\]
对有限候选及该训练目标，按最后一个任务分解即可证明最优。实际算术区间跨任务传递，文件码长不满足这一可加条件。已逐任务检查组合后的名义费用与单独求和一致，最后完整回放整数载荷。

@@budget@@

B64 等版本的新增状态只计偏差向量，B512M 允许每任务多项，B512T 加入访问惩罚，Large 不限制额外预算。即使多达 2,920 B，也只多省 LB 约 0.022、RA 约 0.029 个百分点。这一结果促使后续把更新直接移到已有条件地址。

## 六　系数方向的证伪检查

### 6.1　同一非零数及幅值和下的不同排列

使用先前的真实二元轨迹，从已完成的显著性、幅值档位和必要的奇偶位恢复可见邻域。普通二维路径取右一、右二、右下一、下一、下二。非分离变换按原扫描顺序取后五个已知位置。只使用当前位置前已完成的信息，在变换段和子流起点复位。全部 43,375,864 次普通和 12,807,171 次非分离判断的总和、非零数量都与原采集一致。扫描距离达到记录截断值的次数为零。核验的是两个聚合量，不能由此推断原记录存储过完整五元组。

先固定扫描类型、幅值阶段、非零数 O 与模板和 M。对基础概率 p 按类累加 \(g=\sum(y-p)\) 和 \(h=\sum p(1-p)\)，基础补偿为 \(a=g/(h+16)\)。对子类按 \(a+(g_s-h_sa)/(h_s+16)\) 做一次收缩，转成整数几率移位。下表比较单独增加一项与控制组之间的整数载荷差，25 条开发流。

@@shape@@

Mask 是五个非零位置的掩码。Near、Diagonal 和 Count 是近邻和、对角值及距离分组的命中数。AxisSigned 是利用坐标方向校正的强度差。Radius 与 Step 分别为扫描半径及组内进度与状态。Current 对位置和进度有明显响应，两个更完整预测器中的对应增量已很小。

### 6.2　块内方向是否相互抵消

对预测前可用的通道 \(\phi_i\)，用 \(\sum_{i<t}(y_i-p_i)\phi_i\) 或其指数衰减版积累同一变换段的历史。将当前通道与历史做交叉乘积，方向同时取反时乘积保持不变。显著性和同一系数的各档幅值判断读取同一份入口快照，不用当前系数尚未结束的判断预测它自己。以训练流约八分之一相关事件做二阶拟合，再在开发流按实际顺序验证。

@@transport@@

B 为常数、原始行相关项。P、D、E 为局部活跃度、方向及边缘。L、R 为幅值与方向的块内相关。F、G 是带遗忘的对应项，K 是累计曲率相关项。完整组合在 Joint24 上增量约 0.004～0.012 个百分点。只对这些观测、拟合规模和具体交叉方式成立，不能当成所有方向性表示的理论上限。本轮未把额外模板缓存列入正式候选。

## 七　后续判断与脚本交接

时间实验说明，更新项数、实际访存和实现布局都影响开销。若以压缩效率和单位额外时间同时改善为标准，目前的全量更新不具有足够的性价比。Few32 保留为后续轻量对照。值得研究的是用有限的活动权值替代一部分静态分支，并在读取时直接获得更新后的有效权值。不能用从零更新的结果替代强基线上的增量验证。

1. 路径 `sir-d6/path32`，独立实验名 Warm32、Few32、Rare32。模型分别使用 S22、SF、SU。各自生成单独解码程序和表地址，载入原 Slim30 的同一份静态模型。原始 Current 和既有实验程序保留。
2. `prior32.py`、`weigh32.py` 和 `adj32.py` 记录初始比例、更新与稀疏选择。`emit32.py` 生成整数写入器，`native32.py` 生成原生解码器。`check32.py` 做文件与重建核验，`speed32.py` 测量开发四点。
3. 只复用 BVI-DVC 旧短流，未使用 CTC 拟合或选版，未开展新的 CTC 实测。报告中正值表示原始文件节省的百分点，均不能当成 CTC 四点 BD-rate。没有达到同版 LB、RA 各 3% 且单位资源收益不低于 567 的证据。
4. 不需要新的服务器脚本或排队任务。后续若进入大规模验证，需先完成实时编码器终编路径和并行边界接入。以上未运行任何视频搜索或正式全帧编码。
'''
def write(save=True):
 s=text32()+experiments()
 for k,v in tables().items():
  assert '@@'+k+'@@'in s,k;s=s.replace('@@'+k+'@@',v)
 assert '@@'not in s
 s=s.replace('一致；只改变','一致。只改变').replace('关闭原有在线适应时，第四项观测','关闭原有在线适应时，四项观测')
 if save:put(pub32/'SIR-D6-32.md',s)
 else:assert s==(pub32/'SIR-D6-32.md').read_text()
 return s
if __name__=='__main__':print('chars',len(write()))
