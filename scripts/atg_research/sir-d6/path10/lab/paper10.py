from ten import *
def fmt(q,n=5):return f"{float(q):.{n}f}".replace('-','−')
def find(q,**kw):
 r,=[v for v in tab10(q)if all(v[k]==str(x)for k,x in kw.items())]
 return r
def grid(columns,rows):
 h=columns.split()
 def line(x):
  assert len(x)==len(h)
  return '| '+' | '.join(map(str,x))+' |'
 return '\n'.join([line(h),line([':---']+['---:']*(len(h)-1)),*map(line,rows)])
def curve(l,s,ref='Current',k='bd_611_pct'):return fmt(find('bd_summary',label=l,scope=s,ref=ref)[k])
def col(q,**kw):return [fmt(find(q,cfg=c,**kw)['bits'])for c in ('LB','RA')]
def report10():
 intro=r'''# SIR-D6-10　让权值训练与整数表示服从同一预测代价

## 一　结果与建议

**相对重训练 Current，Scale8 的 LB 七片为 −2.90712%，RA 四片 C 为 −1.98572%。** 距离各自达到 −3.00% 还差 0.09288、1.01428 个百分点。与上阶段 Flow8 的四点曲线直接积分，分别再省 0.08035% 和 0.05413%。Scale4 固定表比 Scale8 少 24,448 B，只损失约 0.01 个百分点的 LB 收益。同一候选在两种配置的结果均保留，未按配置选择不同模型。

@MAIN@

BD-rate 单位为 %，先对每个分量按四点曲线独立积分，再按 6∶1∶1 加权。配置内片名等权。解码时间为本批六个代表点 CPU 时间比等权均值。固定量按统一压紧布局估算，包括实际用到的 567 及辅助表。A4 的名义和短窗效率来自原记录，没有将其它时间批次的数字填入同一列。更小的 Scale4 值得保留为紧凑实现的参照，Scale8 用于衡量当前预测能力。两版离 567 的工程性价比还有明显距离。

本次最重要的发现是，训练后期有一部分能力被与步长不协调的参数收缩抵消了。对相同条件下的输入行和读出行，计算一次取值变化在未来条件分布中还能被观察到多少，可以帮助确定哪些取整误差值得避免。两项改动都在训练端完成。实际解码器沿用 Flow 的计算结构和读写频率。没有新增时域标签、逐项语法校准器或逐事件矩阵运算。

**实验范围**　本次复用固定编码决策的原轨迹，按整数算术编码重新生成完整码流，再以独立的原生 HHI 解码程序逐帧校验。没有重新编码原始视频、更新 RDO、测试完整编码时间或运行正式全帧实验。新参数仅从 BVI-DVC 拟合，CTC 不参与本次结构、参数或检查点选择。原 567 与历史研究见过一些 BVI 片源，CTC 短窗也多次用于此前研究。下文“复核”指与本次拟合及开发片源分开，不能解释为全新盲测。
'''
 theory=(lab10/'theory10.md').read_text()
 tail=r'''
## 五　冻结算法与实现

### 5.1　共享状态与算术编码

编解码双方依次处理每个算术子流。只用本事件真值出现前已知的上下文、已解析的分支及有效空间与参考信息。Current、567 负责原始行和先验行。沿用原来的熵编码路径，常规系数的显著性与连续大于阈值事件组成一条路径，遇零或第七级时结束。其它参与预测的事件各自成路径。两类直接符号保持等概率。子流入口重置新增状态，节点入口按既定几何和已访问边界合成共享向量。没有改变 Current 的既有上下文传递规则。

1. 按 12 个条件构造 X，其中同一路径内有 10 项可复用。4 个读出项对应上下文、任务、概率分档和偏移分档。非系数常规事件将节点摘要加入输入，其它激活类按既有规则修改方向。若当前行与 567 行的整数对数几率刻度差为 e，读出方向再加 \(\lfloor 23R\operatorname{clip}(e,-16,16)/256+1/2\rfloor\)。直接建模的旁路事件将 e 置零。设 RN 为最近整数，半格时远离零。只算一个点积 \(k=\operatorname{clip}_{48}\operatorname{RN}[(X+h)^\top V'/2^{14}]\)。
2. 复用原有按任务校准、节点边界、路径投影和上下文均值约束。校准与路径、边界给出的整数档位一并作用于原 97 档几率映射，然后执行均值约束。新模型没有引入预测分支的二次选择。编码端按该行切分区间并写入实际位，解码端由同一前缀选择同一行并读回。旁路仍可保持等概率。双方按实际读回的位提交状态，只有路径结束才写短向量。
3. 在末端令 \(z=\operatorname{clip}_{128}[\operatorname{RN}(355k/128)+8e]\)。对每个坐标，令 U 为由 16 个值组成的码本中取出的偏置，K 为 15 档保留门，C 为按任务和真值选择的反馈强度，\(\kappa\) 为原条件抵消系数。更新为
\[
 W=\operatorname{clip}_{16128}\{8U-\operatorname{RN}[\kappa\operatorname{clip}_{6000}(X)/4]+\operatorname{RN}(Cz/8)\},\quad
 h^+=W+\operatorname{RN}[K(h-W)/256].
\]
下标 t 表示截断到 \([-t,t]\)。以 \(e=4,k=-7,X=300,\kappa=3,C=-16,U=10,K=192,h=100\) 为算例，得到 \(z=13,W=80-225-26=-171,h^+=-171+203=32\)。两端的初始状态、语法路径及本步输入一致时，区间和下一状态由确定函数唯一给出，按事件归纳即可。测试还把传入查询的当前真值取反，独立核对每行及路径结束行为。

部署所需的既有几何条件、校准、路径和边界的逐位定义见研究包内 `lab/atom.hpp`、`path9/lab/sparse9.hpp`、`path10/lab/flat10.hpp` 与依赖头文件。`path10/lab/replay10.cpp` 是固定决策的算术写出与独立回读实现，`decoder10.cpp`、`make10.py` 在既有 567 宿主上接入独立解码。新 SPS 实验标识 Scale4 为 0xD65A、Scale8 为 0xD68A。原版对应 0xD659、0xD689。Current 和原流由原程序恢复，未重用旧码流身份。13 个负例均在读出首帧前拒绝。冻结清单保留了生成阶段的 `build10.py`，该文件错误地把沿用的路径表名替换为 Flow8.dat。实际构建入口 `make10.py` 只修正这一处指纹路径，指向清单早已固定的 `path8/work/Proj4.dat`。模型、预测和码流定义均未改。

### 5.2　冻结后复核

冻结身份 `SIR-D6-10-R1`，清单 `frozen.json` 的 SHA-256 为 `caaaec6c6bcfbe848875dbc9d89af3d7d91271776716a20d6aa541aa3446f013`。BVI 历史复核另取六个片源 35 流，按配置分别为 LB 19 流六源、RA 16 流五源。冻结后重新生成完整文件，Current、567 和 Flow8 与原文件或归档摘要逐字节匹配。下表前四个数均以 BVI Current 完整文件比特为分母，按源等权，**正数表示节省的百分点**。

@BVI@

CTC 沿用原窗口。LB_HIGH 的四条 C 和三条 E 均 32 帧，RA_HIGH 为同名四条 C 各 33 帧。QP 22、27、32、37。实际计费去掉 SEI，保留新增标识带来的 24 或 48 bit。44 个窗口共 1,424 帧、66,076,500 个事件。两套新码流 88 点、2,848 帧由原生程序解码，每一帧 MD5 都与原重建相同。原有五组 220 点校验历史文件、日志、程序与码流身份。分别计算直接曲线，避免用相对不同参考的 BD-rate 相减。

@BYSEQ@

@DETAIL@

分量表中的比较基线均为 Current。每个 QP 的计费、Y/U/V PSNR、窗口起点及程序身份在工作簿与 `ctc.csv` 中。逐 QP 分析仅替换对应实测点，其它三点用指定参考保持，四项结果不能求和。Scale8 的 LB 七片有四片超过 3%，RA 四片无单片超过 3%。按结果差值分解，0.92140 个百分点的配置差距中，约 0.31776 来自是否计入三片 E，另外 0.60364 来自同名四片 C 窗口之间。起点、帧数和预测结构均有变化，该分解不作因果解释。

### 5.3　收益出现在什么位置

两版相对 Flow8 的计费码量在 44 点逐一降低。Scale8 在 LB、RA 分别多省 0.07493、0.05342 个百分点，按各点 Current 码量归一。直接四点 BD-rate 的积分权重不同。以下按预测事件的名义对数费用分解，后续帧占 Scale8 名义增量约 69% 和 73%。任务之间共享状态，分支贡献只能解释费用发生位置。

@TASKS@

## 六　资源约束和标准化判断

同机同编译条件，LB 固定 CPU 2，RA 固定 CPU 6，各点先预热一轮，五种方法交替五轮，每种在五个顺位各出现一次。每点先取进程 CPU 秒中位数，再计算相对时间，最后各点等权。180 次含预热的计时共核验 5,850 帧。未加入其它滤波或公共程序优化。

@SPEED@

Scale8 与 Flow8 的六点时间比平均为 100.009%，逐次删掉一个轮次给出的平均下限和上限分别约为 99.73% 和 100.12%。它们反映对轮次的敏感性，不是置信区间。六点中没有 Class E 计时。最差点为 LB BasketballDrill QP22 的 123.74%。固定模型参数的训练与量化均不在解码热路径上执行。

按 567 自身的紧凑固定数据 22,235 B 计，Scale4 和 Scale8 分别另有 70,504、94,952 B 核心权值及辅助表，另含 321 B 校准表、637 B 边界映射、796 B 路由描述。合计 94,493 和 118,941 B。单个软件对象分别为 80,224 和 104,672 B，已经内含各自核心参数，不能重复相加。沿用原 567 的参考数据需求，动态部分另含 4,096 B 路径计数、按前期口径的 3,821 B 其余历史和随宽度分配的上边界摘要，原受测最大宽度布局上边界为 6,528 B。不含 567 原有动态参考标签。程序只读段、指令段和运行时载入的参数文件分开记录。

每个激活事件最多 12 个条件向量和 4 个方向向量，16 个坐标乘积。各向量内部可并行。路径入口最多 6 个计数器读，路径末端最多 6 个写。按 44 窗口所有事件合并，计数器平均各 @ACCESS@ 次。重复项跨级复用，反馈与保留门依赖已解真值。边界信息需按节点顺序发布。Scale4、Scale8 的点积绝对值保守上界分别为 527,027,386 和 593,459,021，状态差上界 32,256。限幅前偏置、条件抵消和反馈合计绝对值不超过 17,552。冻结参数满足实现使用的整数位宽。与 Flow 两个同位宽实现相比没有新计算层，仍需要解决多端口访问、短历史写回和前一节点边界依赖。未做 RTL 综合、吞吐率测量、跨编译器校验或 WPP、Tile 与随机接入组合的穷举验证。

以下在相同配置内以 567 的效率为 100，分别计算 \(100(g/g_0)(t_0/t)\) 和 \(100(g/g_0)(B_0/B)\)，其中 g 是实际短窗节省，t 是相对 Current 的额外时间百分点，B 是完整固定字节。这里使用每种配置三个点的计时。

@VALUE@

如果恰好达到 LB 3%，按本批 567 比例推算，需将 LB 代表点的平均时间降到约 109.74%，完整固定量降至约 33,892 B。它是相同测试条件下的工程参照。当前方案尚不足以作为完整标准化提案。更有迁移价值的是按实际训练步长控制收缩、按误差的可见度确定码字这两个离线步骤。前者可能适用于原 567 的离线学习，但尚未单独验证。保留现有概率业务逻辑的情况下，优先研究不依赖完整大表的状态表示。

## 七　下一步与脚本交接

完整目标保持 active。下一轮先检验步长处理改善之后，哪些方向仍有跨片源可复现的未解释信息。优先从联合概率路径中的共享坐标、状态与原有上下文的重复计算入手。验证时应当将更长拟合与新机制分开。只有 LB 七片整体达到 −3% 后才触发以性价比为首要任务的阶段。RA 的差距明显更大，不能把 LB 的结果代入。

### 脚本需求交接单

1. 轮次 `sir-d6/path10`，报告和索引归档于 `codex/atg-e10-mixed` 的 `docs/experiments/atg_e10_mixed/sir_d6_10.md` 和 `docs/experiments/results/atg_e10_mixed/sir_d6_10/`。
2. 既有 NJ3-Q2 567 宿主，程序和码流指纹见 `catalog.csv`、`matrix10.json`。入口 `make10.py`，解码程序 Read10，Scale4 和 Scale8 分别识别 0xD65A、0xD68A。回退用原 Current 程序和原码流。
3. 参考为 Current，工程对照 567，效率对照 A4、Flow4、Flow8。D4 只列原同窗名义费用。BVI 复核不计算 BD-rate。
4. 沿用 `panel.csv` 44 点的片源、起点、帧数和配置。LB 七片、RA 四片 C，QP 22、27、32、37。逐点和逐片记录见 `ctc.csv`、`bd.csv`、`qp.csv`。
5. 验证按材料包说明运行 `verify10.py`。原生重放需既有历史工作区。六点同核测量见 `times.csv`，cycle 0 只用于预热。
6. 本轮没有原视频编码、正式全帧、服务器或 DQ8 作业。无需提交批量任务。'''

 text=intro+'\n'+theory+'\n'+tail
 def put1(key,x):
  nonlocal text
  tag='@'+key+'@';assert text.count(tag)==1; text=text.replace(tag,x)
 mem={r['label']:int(r['fixed'])for r in tab10('memory')}
 def cpu(k):
  q=[v for v in tab10('time_summary')if v['cfg']=='all'and v['label']==k]
  return fmt(q[0]['timepct'],2)+'%'if q else '未同测'
 put1('MAIN',grid('方案 LB七片 LB四片C LB三片E RA四片C 解码时间 固定B',[[k]+[curve(k,c)for c in ['LB7','LBC','LBE','RAC']]+[cpu(k),f'{mem[k]:,}' if k in mem else '未同计']for k in ['567','A4','Flow4','Flow8','Scale4','Scale8']]))
 put1('BENDS',grid('规则 LB RA',[[f'C{i}']+col('int_gradea6',model=f'C16_{i}_6')for i in range(8)]))
 data=[('原收缩','more','0_8'),('同步收缩','sc','0_8'),('原收缩','more','0_11'),('同步收缩','sc','0_11'),('同步收缩','sc','0_12'),('从零、半强度','fr','1_13'),('从零、完整强度','fr','0_13')]
 put1('CHAINS',grid('方法 轮次 LB RA',[[k,u.split('_')[1]]+col('int_grade'+j,model='C16_'+u)for k,j,u in data]))
 put1('EVENTS',f"{sum(int(r['scored'])for r in tab10('Btrain16_0_0')):,}")
 loss={v['label']:v for v in tab10('metric_loss')}
 put1('QUANT',grid('规则 加权损失估计 欧氏平方误差 LB节省 RA节省',[[k]+([fmt(loss[k][f],1)for f in ['weighted','squared']]if k in loss else ['—','—'])+col('int_gradepack',model=k)for k in ['V0','V1','V2','V8']]))
 put1('BVI',grid('候选 配置 对Current 对567 对Flow8 对A4 胜Flow8点数',[[r['label'],r['cfg']]+[fmt(r[t])for t in ['total','vs567','vsFlow8','vsA4']]+[str(r['beatFlow8'])+'/'+r['n']]for r in tab10('bvi_charges')if r['label'].startswith('Scale')]))
 r=sorted([x for x in tab10('bd')if x['label']=='Scale8'and x['ref']=='Current'],key=lambda x:(x['cfg'],x['seq']))
 put1('BYSEQ',grid('配置 序列 Flow8对Current Scale4对Current Scale8对Current Scale8对Flow8',[[v['cfg'],v['seq']]+[fmt(find('bd',cfg=v['cfg'],seq=v['seq'],label=k,ref=j)['bd_611_pct'])for k,j in [('Flow8','Current'),('Scale4','Current'),('Scale8','Current'),('Scale8','Flow8')]]for v in r]))
 put1('DETAIL',grid('候选 范围 Y U V 6∶1∶1',[[k,c]+[curve(k,c,'Current',t)for t in ('bd_y_pct','bd_u_pct','bd_v_pct','bd_611_pct')]for k in ('Scale4','Scale8')for c in ('LB7','LBC','LBE','RAC')]))
 put1('TASKS',grid('位置 Scale4-LB Scale4-RA Scale8-LB Scale8-RA',[[n]+[fmt(find('task_gain',sample='ctc',unit=n,cfg=c,label=k)['gain'])for k in ('Scale4','Scale8')for c in ('LB','RA')]for n in ['N%02d'%j for j in range(1,10)]+['EP']]))
 speed=[x for x in tab10('time_points')if x['label']=='Scale8']
 put1('SPEED',grid('配置 序列 QP 567 Flow8 Scale4 Scale8',[[v['cfg'],v['seq'],v['qp']]+[fmt(find('time_points',cid=v['cid'],label=k)['timepct'],2)+'%'for k in ['567','Flow8','Scale4','Scale8']]for v in speed]))
 put1('VALUE',grid('配置 方案 单位额外时间 单位固定存储',[[v['cfg'],v['label'],fmt(v['value_time'],2),fmt(v['value_fixed'],2)]for v in tab10('value567')]))
 sites=[v for v in tab10('traffic')if v['sample']=='ctc'and v['label']=='Scale8']
 put1('ACCESS',fmt(sum(int(r['read'])for r in sites)/sum(int(r['n'])for r in sites),4))
 assert not re.search(r'@[A-Z]+@',text)
 put(pub10/'SIR-D6-10.md',text.strip()+'\n')
 print(len(text))
if __name__=='__main__':report10()

