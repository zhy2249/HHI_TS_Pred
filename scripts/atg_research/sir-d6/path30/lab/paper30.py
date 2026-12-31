from thirty import *
import functools
def show(x,d=5):return ('%.*f'%(d,float(x))).replace('-','−')
def table(head,rows):
 labels=head.split();vals=[labels,['---']*len(labels)]+list(rows)
 assert all(len(r)==len(labels) for r in vals),head
 return '\n'.join('|'+'|'.join(str(z)for z in x)+'|'for x in vals)
@functools.lru_cache(None)
def tab(k):return tab30(k)
def pick(k,**which):
 r,=[q for q in tab(k)if all(q[j]==str(x)for j,x in which.items())]
 return r
def cell(n,s,r='Current',k='bd_611_pct'):return show(pick('bd_summary',label=n,ref=r,scope=s)[k])
names=['Slim30','Byte30','Open30']
tested=['567','Joint27','Lean29',*names]
def devtable(tag,pairs):
 rows=[]
 for n,key in pairs:
  v=[pick(tag+'_summary',label=key,feedback=j,cfg=c)for j in (0,1)for c in ('LB','RA')]
  rows.append([n,*[show(r['increment'])for r in v],*[r['wins']for r in v[2:]]])
 return table('方案 无适应LB 无适应RA 有适应LB 有适应RA LB胜点 RA胜点',rows)
def first():
 out={}
 out['mom']=table('已控制列 H单独 F单独 差值 和值 独立两列 相关系数 和值保留率%',[[q['remove'],*[show(q[k],3)for k in ('H','F','HminusF','HplusF','separate','corr','fraction')]]for q in tab('cancellation')])
 out['early']=devtable('early',[('维持原输入重训','M0d0e6'),('只读观测','M255d0e6'),('固定去均值','M255d1e6'),('独立写入','M255d2e6'),('只用局部四项去均值','M15d1e6'),('只用通用四项去均值','M240d1e6')])
 out['flex']=devtable('flex',[('逐槽写入，双调制','G0r3m255e6'),('共享写入，双调制','G2r3m255e6'),('固定去均值，双调制','G1r3m255e6'),('只读观测，双调制','G3r3m255e6'),('共享写入，无调制','G2r0m255e6'),('逐槽写入，只用原始行','G0r1m255e6'),('逐槽写入，只用基础表和','G0r2m255e6'),('共享写入，局部四项','G2r3m15e6'),('共享写入，通用四项','G2r3m240e6')])
 out['qat']=devtable('qat',[('八项，步长1/4直接','G2r3m255e6q4e0'),('八项，步长1/4再训练','G2r3m255e6q4e4'),('八项，步长1/8直接','G2r3m255e6q8e0'),('八项，步长1/8再训练','G2r3m255e6q8e4'),('八项，步长1/64再训练','G2r3m255e6q64e4'),('Slim30','G2r3m15e6q8e4'),('Byte30','G2r3m15e6q64e4'),('Open30','G0r3m255e6q8e4')])
 out['verify']=table('版本 LB节省 RA节省 LB相对Lean29 RA相对Lean29 LB胜点 RA胜点',[[n,*[show(pick('bvi_summary',label=n,cfg=c)[k])for k in ('total','vsLean')for c in ('LB','RA')],*[pick('bvi_summary',label=n,cfg=c)['wins']for c in ('LB','RA')]]for n in ('567','Lite28',*names)])
 out['example']=table('维 X H F A γ Z W 分项 H新 D新',[[q['j'],q['x'],q['H'],64*sum(int(q[k])for k in ('F0','F1','F2','F3')),*[q[t]for t in ('a','gamma','Z','W','term','after','Dafter')]]for q in tab('lanes')])
 out['pilot']=table('程序 LB两点% RA两点% 四点% 对Lean29% 快于Lean29次',[[n,*[show(pick('pilot_roll',label=n,cfg=c)['time'],3)for c in ('LB','RA','all')],show(pick('pilot_roll',label=n,cfg='all')['vsLean'],3),pick('pilot_roll',label=n,cfg='all')['pair']]for n in ['Current','567','Lean29',*names]])
 return out
def second():
 out={}
 out['main']=table('方案 LB七片 LB四片C LB三片E RA四片C CPU% 固定B',[[n,*[cell(n,s)for s in ('LB7','LBC','LBE','RAC')],show(pick('time_summary',cfg='all',label=n)['time'],3)if n in tested else '未复测',pick('unit',label=n,cfg='LB')['rom']if n in tested else '见历史记录']for n in ('567','A4','Joint27','Lite28','Lean29',*names)])
 out['bd']=table('方案 范围 Y U V 6∶1∶1 改善片数',[[n,s,*[cell(n,s,'Current','bd_'+k+'_pct')for k in ('y','u','v','611')],pick('bd_summary',label=n,ref='Current',scope=s)['wins']]for n in names for s in ('LB7','LBC','LBE','RAC')])
 out['direct']=table('方案 直接参照 LB七片 LB四片C LB三片E RA四片C',[[n,b,*[cell(n,s,b)for s in ('LB7','LBC','LBE','RAC')]]for n in names for b in ('567','Lean29','A4','Joint27')])
 out['seq']=table('配置 片名 567 Lean29 Slim30 Byte30 Open30 Slim30对Lean29',[[g,t,*[show(pick('bd',label=n,cfg=g,seq=t,ref='Current')['bd_611_pct'])for n in ['567','Lean29',*names]],show(pick('bd',label='Slim30',cfg=g,seq=t,ref='Lean29')['bd_611_pct'])]for g,t in sorted({(q['cfg'],q['seq'])for q in tab('panel')})])
 out['frames']=table('配置 范围 权重% 局部节省% 贡献 对Lean29增量 对Joint27增量',[[g,r,*[show(pick('frame_summary',label='Slim30',cfg=g,segment=t)[k],4)for k in ('pct','local','gain','vsLean','vs27')]]for g in ('LB','RA')for r,t in [('开头两幅','start2'),('剩余各幅','rest'),('帧内','intra'),('帧间','inter'),('所有图像','allVCL')]])
 out['cost']=table('实现 观测B 方向B 写入B 固定合计B 实体参数B 对齐B 子流状态B 全部状态B 额外读取B',[[q[k]for k in ('label','book','direction','gate','model','bank','pad','active','dynamic','read')]for q in tab('layout')])
 out['section']=table('实现 文件B 代码段B 只读段B 未初始化段B',[[q[k]for k in ('label','size','code','rodata','bss')]for q in tab('sections')])
 out['timing']=table('配置 片名 QP Current秒 567% Joint27% Lean29% Slim30% Byte30% Open30%',[[q['cfg'],q['seq'],q['qp'],show(q['seconds'],4),*[show(pick('time_points',label=t,cid=q['cid'])['time'],3)for t in tested]]for q in tab('time_points')if q['label']=='Current'])
 out['eff']=table('版本 配置 时间% 时间效率% 删轮下界% 删轮上界% 存储效率% 持平时间%',[[v['label'],v['cfg'],*[show(v[k],2)for k in ('time','unit','minimum','maximum','unitB')],show(pick('unit',cfg=v['cfg'],label=v['label'])['goalTime'],2)]for v in tab('effect')if v['cfg']!='all'])
 return out
def intro():
 return r'''# SIR-D6-30　历史状态与当前观测的联合读出

## 一　结果和判断

**本轮从两种信息在旧模型中互相抵消的现象出发，推导同时参与预测与后继状态的观测量。** 主版 Slim30 在 44 个已有短窗点上相对重训练 Current 的 6∶1∶1 BD-rate 为 LB −2.5212%、RA −1.7213%。直接对 Lean29 的进一步改善为 0.1111%、0.0901%。11 条曲线均有改善。距离两个配置各 −3% 的目标还有约 0.479 和 1.279 个百分点。

@@main@@

LB 七片含四片 C 和三片 E，32 帧。RA 使用同名四片 C，33 帧。各片 QP 22、27、32、37。Y、U、V 四点分别积分后按 6∶1∶1 加权，配置内按片名等权，单位 %，负数较好。CPU 为本批 6 点独立解码时间相对 Current 的百分数。未计时的版本仅复用已经核验的曲线。D4 不具备本次相同条件下的完整四点对照。

@@conclusion@@

## 二　从条件抵消到状态构造

### 2.1　一个可以复算的二次投影

沿用第 29 轮的非 CTC 拟合样本二阶矩。设 \(p_t\) 为 Lite28 在当前二元事件上给出的概率，\(p_t^\star\) 为较完整模型 Joint24 的对应概率。训练时可以访问后者的中间变量。用 \(h^\star_t\) 表示其历史向量，\(f^\star_t\) 表示输入向量，后者包括已保存的路径起点信息。把两者分别与同一预测方向做内积，按原有刻度变为自然对数几率分量，记为 H 和 F。它们均在本次读出真值前可用。

取二次代理
\[
 J(w)=w^\top g-\tfrac12w^\top A w,\qquad
 g=\sum_t x_t(p_t^\star-p_t),\quad
 A=\sum_t p_t(1-p_t)x_tx_t^\top.
\]
在每个读出槽内，把 x 分成已有量 B 和候选两列 U。按 B 消元，得
\[
 S=A_{UU}-A_{UB}A_{BB}^{+}A_{BU},\quad
 r=g_U-A_{UB}A_{BB}^{+}g_B.
\]
这里 \(+\) 表示伪逆。在正概率曲率下，设计矩阵的零方向也消去相应得分。固定 U 的系数后对 B 求极值，配方即可得到以 S、r 为二次项和线性项的剩余目标。若只允许方向矩阵 L 所张成的子空间，新增二次目标为
\[
 \tfrac12(Lr)^\top(LSL^\top)^+(Lr).
\]
分槽独立求解后相加。取 \(L=(1,1)\) 可检查两个分量共用系数的代价，\(L=I\) 给出分别拟合。相关系数由各槽剩余矩阵相加后归一得到。

@@mom@@

共 20,510,639 个训练事件。1、8、16 列依次控制常数、八个当前输入和全部十六个原读出量。最后一行的负相关约 −0.576，共用和值保留了分别拟合时约 99.84% 的二次目标增量。保留比例只适用于给定教师两项内积和固定训练轨迹。它不承诺能以同样精度恢复原向量，也不代表实际码率。

### 2.2　把变化量写回个别状态通道

设 h 是更新前的轻量历史，f 是本次可见条件映射到同一八维坐标的观测。若只需要 \(z=h+f\)，一种平移等变的写入规则是
\[
 h'=a\odot(h+f)-f+b_y+k S,\qquad
 z'=a\odot z+b_y+k S+(f'-f).
\]
S 为已有两部分基础表的有符号总和，副输入 C 为两部分之差，在本节已将数值刻度并入 k。保持 z 初值时，把所有 f 同时平移常量并将 h 反向平移同一常量，在未饱和的线性域内不影响后续 z。若在零 h 下直接平移 f，第一步仍然不同。重复观测时，差分项为零。该构造消除了不随时间变化的绝对偏移，也可能会丢掉有用的绝对强度。

由此产生三个可检验的替代方案。只读观测令 \(h'=a\odot h+b_y+kS\)。自由写入增加独立 \(c_i\odot f\)，其中 i 为 160 个上下文槽之一。共享写入把系数限制为
\[
 c_{i,g}=a_i-1+\gamma_g,
\]
其中 g 为 37 个语法任务之一。它只学习偏离固定差分的部分，相对自由写入减少 \(8(160-37)=984\) B 的写入参数。共同解耦条件为同一任务内 \(c_i-a_i+1\) 相同。若这些差值不同，按未来使用情况加权的误差决定能否近似共享。

另让当前方向随原始行和基础和变化，取 \(w_t=r_i+u_g R_t+v_g S_t\)。R 是原始 CABAC 行中心化值。最终只计算 \(w_t^\top(h_t+f_t)\) 和原八项直接输入的贡献。展开可同时得到原始概率与历史、基础分数与历史、当前条件与两种分数的交互。通道数不变，增加两个方向向量的逐维乘法。

### 2.3　训练与可证伪条件

用 \(e\) 表示当前似然对自然对数几率的导数，\(\lambda'\) 表示未来目标对更新后状态的导数，遇到饱和需先乘未饱和指示。共享式的梯度为

\[
 \lambda=e w+a\odot\lambda',\qquad
 \nabla_f J=e w+(a-1+\gamma)\odot\lambda'.
\]
\[
 \nabla_a J=(h+f)\odot\lambda',\qquad
 \nabla_\gamma J=f\odot\lambda'.
\]

两条方向的梯度来自 \(e(h+f)\) 乘各自标量。把 \(\nabla_f J\) 加给产生 f 的每项表行。连续训练的公共目标为 80% Joint24 软标签加 20% 真实符号，预热 96 个常规事件，块长最多 2,048，批量 32 块，两线程，统一随机种子 30712。原 160 槽从 Lite28 的 BVI 连续模型起步。观测、调制和任务写入参数从零起步，自由写入的起点取 \(a-1\)。先六轮连续训练，再做四轮量化感知更新，后者前向使用取整权值，反向按连续近似，量化后另算真实顺序的整数费用。未重训 Z4 及 Lean29 的 296 个在线步长。

## 三　开发集检验

77 条 BVI-DVC 训练流来自 19 个独立片源。开发为不同 4 个片源 25 条流，其中 LB 14 条、RA 11 条。每次先以单流 Current 原始文件的比特数归一，先片内、再配置内等权平均。下表单位为百分点，正数表示额外节码。无适应以 Lite28 作参考，有适应以 Lean29 作参考。两者在同一观测上各自顺序重放，使用实际整数区间、结束和字节对齐。这里未计新增码流标识。

### 3.1　固定差分是否必要

@@early@@

只读和固定差分各有胜负。完全固定差分没有稳定的额外价值。自由写入可以保留绝对量，因此继续检验可学习的偏离项。

### 3.2　读出方向和写入共享

@@flex@@

两个方向同时调制对 LB、RA 的作用均可见。八个观测与四个局部观测的差距小于它们在有无调制时的部分差距。因此后续把输入成本和作用方式分开比较。以上结果来自开发分区，不能凭多次比较后的最大值判断未见内容的真实增益。

### 3.3　权值精度和表宽

@@qat@@

直接压为步长 1/4 的四位表损失较大。步长 1/8 时，再训练没有同时超越直接取整。最终没有按单一最优点挑版本。冻结主版 Slim30 保留局部四项，使用步长 1/8 的四位权值和共享写入。Byte30 只将局部表改用步长 1/64 的八位权值并按相同过程训练。Open30 采用八项、四位及自由写入，作为容量对照。后者同时更改两项，不能归因为单一机制。
'''
def mechanism():
 return r'''
## 四　实际算法

### 4.1　地址、任务与输入

继承 Lean29 的常规位路径，保留 Current 的概率状态及其更新。子流开始时清零新增历史 H 及任务增益偏差 D。旁路沿用原始批量处理，不查询新表，也不推进新状态。

对常规位，取得已有上下文 c、槽 i、任务 g、原始概率行 u、基础表两个小计的和 S 及差 C。37 个任务的划分、160 个槽和原八项观测与 Lean29 一致。g 为 31 或 13～16 时取系数向量，其他任务取编码结构向量。每个表项是八维有符号向量。令 \(\operatorname{clip}_m(x)=\max(0,\min(m,x))\)，\(\operatorname{pair}(x,y)=8\operatorname{clip}_7(x)+\operatorname{clip}_7(y)\)。

|局部表|结构任务，地址 0～63|系数任务，以下索引再加 64|
|---|---|---|
|0|左右上邻接尺寸差的两项编码|组内步数减一乘 4，叠加 DQ 状态并截到 0～63|
|1|两方向支持量均值与邻接段数的 pair|局部非零数和截断幅值超额的 pair|
|2|左、上最高频带的 pair|扫描坐标和截到 31 后乘 2，加幅值阶段指示|
|3|已有合法分支字节截到 63|此前非零数截到 15 后乘 4，加当前幅值档截到 3|

表 0 的结构地址按左、上两个方向计算。邻接块不存在则该分量为 0，否则取 4 加当前块对数宽高和，减邻块对数宽高和，截到 1～7，再做 pair。表 1 均值向下取整。系数局部非零数和幅值直接用频域统计的第 3、4 项。幅值超额为截断幅值和减非零数。输入来自已有参考实现的当前状态，没有增加参考图依赖。原有基础表引用的参考标签仍需保留。

Open30 另用四个 64 项表。地址分别为对数宽高的 pair、阶段乘 4 加截到 3 的模式并截到 63、已有帧间和质量联合字段、原始概率行右移三位。各表在同一事件内可独立寻址，只有表项求和。

### 4.2　紧凑求和的精确性

局部表与通用表的码字先加 8，将四位有符号整数变成 0～15。一个 32 位无符号字的每个字节含两个不同维度，低半字节是前四维，高半字节是后四维。设每个打包字为 \(w_i=l_i+16h_i\)，其中 \(l_i=w_i\mathbin{\&}\mathrm{0x0F0F0F0F}\)。用无符号 64 位累加

\[
 U=\sum_i w_i,\qquad L=\sum_i l_i,\qquad H_4=(U-L)/16.
\]

最多八个向量，每个字节低半部分和、高半部分和都不超过 120，不会在各自的和中产生跨字节进位。即使 U 中有进位，整数恒等式 \(U-L=16H_4\) 仍然成立，只要保留完整进位。将 L 和 \(H_4\) 作为低、高 32 位拼起来，按字节扩展，减去 \(8N\)，即可恢复八维分量和。N 是本版同时读取的表数。最后左移六位转成与 H 一致的刻度。八位版直接读有符号字节并左移三位。

**反例**。把两个 0xffffffff 直接累加在 32 位容器，结果丢掉第 33 位。即使每个半字节之和只有 30，不能从截断结果恢复最高字节。原型使用 64 位完整和。另实现先将每个字的高、低半字节分别放入 64 位的上下半部再累加的算法。逐位对照同时包含逐维标量版本。

### 4.3　定点规则

令 \(R_k(x)=\lfloor(x+2^{k-1})/2^k\rfloor\)，用有符号算术右移。H 是八维公共历史，F 是当前观测表的八维和。D 是 37 组各 8 个有符号 16 位的在线偏差。原始观测 X 为 64、S、C、\(l=\lfloor u/2\rfloor-128\)、质量字段减 32、对数宽高和减 8 后乘 8、对数宽高差乘 8、深度减 3 后乘 16。运算以下标表示逐维。

\[
 Z_j=R_3(H_j+F_j),\qquad
 W_j=r_{i,j}+R_7(u_{g,j}l)+R_6(v_{g,j}S).
\]
\[
 O_j=64v^0_{i,j}+R_2(D_{g,j}),\qquad
 z=64S+R_6\left(\sum_j O_j X_j+64W_j Z_j\right).
\]

和号覆盖括号内两个点积。取 \(t=\operatorname{clip}(R_8(z),-96,96)\)。t 为零直接输出原行。其余值使用继承的 196 B 正倍率常量表，指数为 t，超过 48 的正幅值先减 48 查表、再乘 8，负数取倒数。设此有理倍率为 \(\rho\)，输出行为
\[
 q=\left\lfloor512\frac{(2u+1)\rho}{(2u+1)\rho+(1023-2u)}\right\rfloor .
\]
用同一 q 进行实际算术写入或解码。Lean29 在线偏差更新保持整数规则
\[
 T_j=R_{11}(K_{g,j}X_j),\qquad
 D'_{g,j}=\mathrm{sat}_{16}(D_{g,j}+R_{10}(T_j(1024y-2q-1))).
\]
单步末项可拆为 \(R_{10}(-T_j(2q+1))+yT_j\)，在得到当前真值前完成乘法。

Slim30 与 Byte30 的写入为
\[
 M_j=R_8(a_{i,j}(H_j+F_j))-F_j+R_6(\gamma_{g,j}F_j).
\]
Open30 则为 \(M_j=R_8(a_{i,j}H_j)+R_6(c_{i,j}F_j)\)。最后统一执行
\[
 H'_j=\operatorname{clip}(M_j+R_3(k_{i,j}S)+16b_{i,y,j},-12288,12288).
\]
继续按真值更新原始 CABAC 及历史。当前概率输出只影响 D 的后续更新，不进入 H 的转移。静态部分、F 和 H 的轨迹在 D 开关改变时可复用，算术区间和 D 的轨迹必须重算。

```text
start()
    H = 0
    D[0..36] = 0
regular(context)
    i,g,u,S,C,X = observations(context)
    F = sum_packed_vectors(available_inputs)
    Z = round3(H + F)
    W = change_direction(slot[i], directions[g], u, S)
    O = merge(slot[i], D[g])
    q = map_once(u, S, dot(O, X), dot(W, Z))
    next_common = prepare_history(H, F, S, i, g)
    error0, error_step = prepare_adaptation(q, X, g)
    y = arithmetic_write_or_read(q)
    D[g] = sat16(D[g] + error0 + y * error_step)
    H = sat_history(next_common + branch_bias(i, y))
    original_update(context, y)
```

### 4.4　可复算实例与边界

Slim30 使用开发流 30 的首幅图像，从零计数第 115 个事件。上下文 321，槽 3，任务 13。原始行 114，S 为 8，C 为 10。四个加上基址的查表地址为 97、208、335、461。第 0 维四个符号为 −1、−2、3、−1，因此 F 为 −64。详见逐维数据。A 为固定保留系数，分项为读出求和前的单维整数。

@@example@@

读出八项相加为 28,869，分数 \(512+R_6(28869)=963\)，t 为 4，得到 q 为 130。真值为 1，误差整数为 763。第 0 维的 H 由 611 变为 510，D 由 −74 变为 −51。该事件会改变同一任务将来的概率，还会改变其他任务可见的公共历史。

三版 H 限在 ±12,288。按合法地址，四项四位 F 的绝对值不超过 2,048，四项八位或八项四位不超过 4,096。故 Z 的绝对值不超过 2,048。逐版枚举参数的保守方向绝对界为 197、206、181。左移六位仍可用有符号 16 位。现有观测绝对值用 192 作界，合并系数绝对值至多 16,384。整个点积和的绝对界为 \(8(16384\cdot192+64\cdot206\cdot2048)\)，低于有符号 32 位上限。预先限幅前的共享差分可以视为 \(a/256\) 加权的 H 与 −F 的凸组合再取整。加伽马、基础项驱动及偏置后仍在有符号 16 位内，最后按规范饱和。D 必须采用饱和写回，开发轨迹观察到过正饱和值。

新增 24 个标量乘积用于两条方向和一条写入系数。编译器可将这些运算以向量指令执行。实际时间还取决于取数、压紧读出与基础分支，不能仅从操作数推算。
'''
def evidence():
 return r'''
## 五　冻结与验证

### 5.1　开发流与历史复核

在 25 条开发流上对照标量参考、两种紧凑求和和目标实现。共核验 78,078,147 次常规事件更新。每一步都核对预测行、下一历史、被命中任务的动态偏差，并在查询前翻转当前事件的真值字段，防止把未解码真值作为条件。开发版三套读取器在 8 条流共 588 帧次原生重建通过。四点试跑每版先预热，再做六轮同核位置平衡。

@@pilot@@

试跑结果用于比较成本，未与任何其他测点混算。冻结记录 `01bbdd9b064f7839153efb46dc6fb2c9044677699f004548158db09477a61e44`。冻结后使用与拟合和开发片源分离的 6 个历史 BVI 片源共 35 条流，按 Current 全文件比特归一。下表正数代表节码，胜点相对 Lean29。旧记录在前轮已经观察过，不当作完全首次遇见的盲测。

@@verify@@

### 5.2　直接短窗曲线

采用固定决策整数写入、相反当前真值字段的回读检查和独立原生解码。四点计费含新增标识，沿用原 SEI 扣除口径。Current 和已有版本均做字节或摘要对照。新候选标识分别为 0xD721、0xD722、0xD723。单个版本每点的编码重建和独立解码重建一致，共核验三版 132 点、4,272 帧次。120 次不匹配或未知标识均在第一幅图像输出前拒绝。全部三版未改变旁路类别，原有参考结构、分量 PSNR、量化和模式选择保持不变。

@@bd@@

直接比较使用同一窗口的参考曲线分别积分。所有参考方案在逐点表中保留身份、帧数、起点、码率、PSNR、程序哈希及重建校验数量。

@@direct@@

@@seq@@

### 5.3　新节省来自哪些图像

把 Slim30 的码流按真实解码次序和图像类型分解，分别看开头两幅与其余、帧内与帧间，两种划分不能累加。RA 的 16 个点中第二幅仅 4 个为 I，其余为 B。各行权重为原 VCL 比特占 Current 总计费比特的比例。局部节省在相应段的 Current VCL 比特上计算，后三列用同点 Current 总计费比特作分母，再片内、片间平均。正数为节码的百分点。这些是实际计费分解，不是对 BD-rate 的分项积分。

@@frames@@

RA 对 Lean29 的新增节省来自帧内和帧间两部分。当前首要差距仍是帧内图像码量占比大、每单位局部节省较低。单纯强化时域字段只能覆盖其中一部分。比较时还应同时查看 LB 的同名四片。两套配置的参考关系和窗口起点不同。

## 六　存储、速度与标准化

### 6.1　有效数据与程序布局

@@cost@@

固定合计包括沿用的 13,918 B 有效基础模型与 196 B 赔率常量、Lite28 的 9,042 B 读出及转移记录、592 B 在线步长、20 B 任务补充分派，再加观测、方向和写入。实体参数指程序中模型对象，另有对齐填充，未含共同的 14,114 B 和 20 B 分派。子流状态为 16 B 历史及 592 B 在线偏差。全部状态另计已有 1,104 B 基础状态，不包括 Current 共有对象和原来的参考标签图。每个常规位额外读取为对 Lean29 新增的逻辑字节，实际访存端口和缓存行视布局而定。旁路额外读取为零。

@@section@@

同一事件的观测表可并行取数，量化模型不用展开成第二份表。F 在读出和写回各使用一次。写回中的真值依赖仍是偏置选择和 D 的误差写入。连续命中同一任务存在读后写和写后读约束，H 每个常规位都推进。没有做硬件综合。原生接入仍使用线程局部单活跃算术子流，实际部署要另验波前同步、多 Tile、子流交错、跨平台定点运算、参考标签带宽和错误恢复。不应根据本次测试声称已经具备标准兼容性。

### 6.2　同核计时

保持与上一轮同口径，七程序分别在 LB 核 2、RA 核 6 的三个固定点轮换，预热一次、正式七轮。各程序在每个顺位恰好出现一次。共 336 条计时，含预热共 10,920 帧次。按点取进程用户态与内核态 CPU 秒数之和的中位数求比，最后点间等权。未运行无关公共优化或竞争性的高负载任务。

@@timing@@

用节码量绝对值除以额外 CPU 比例或有效固定字节，相对同批 567 的两个比值以百分数报告。100 表示持平。删轮区间每次删掉同一正式轮再按原规则求比，用于评估对轮间波动的敏感性。

@@eff@@

@@interpret@@

## 七　应用边界与脚本交接

1. 目录 `sir-d6/path30`。三个程序分别采用 Slim30 (4,4,0)、Byte30 (4,8,0)、Open30 (8,4,1) 的模板组合，依次为输入项数、表项位宽、是否逐槽自由写入。参数和身份以 `cards.csv`、`frozen.json`、`matrix30.json` 为准。没有改动默认工程开关。
2. `pack30.py` 生成模型、固定路径写入器及三个原生解码器。`integer30.cpp` 与 `instance30.cpp` 验证实现。`bvi30.py` 复核非 CTC 轨迹。`ctc30.py`、`proof30.py` 在旧短窗上核验码流、逐帧 MD5 和错误信令。
3. `rd30.py` 复用项目台账程序按 Y、U、V 和 6∶1∶1 积分，`rate30.py` 分解图像码量。`clock30.py`、`time30.py`、`effect30.py` 记录与复算单位资源效率。窗口身份见 `panel.csv`。
4. 已完成固定决策短窗，暂不安排正式全帧或服务器任务。未复测完整视频编码时间，未部署改变 RDO 的编码器，未恢复 DQ8。独立实现包括原生解码与真实算术写入、回读和拒绝逻辑。后续需要完整终编码路径和多子流验证。
'''
def write(save=True):
 fields=first();fields.update(second())
 fields['conclusion']='Slim30 只增加 2,936 B 有效模型、没有增加常驻子流状态。相对同批 Lean29 直接测得 CPU 时间比 100.791%。以 567 的单位额外 CPU 及单位存储节省为 100%，其 LB 的两项结果分别为 94.89% 和 106.66%，RA 为 116.42% 和 123.81%。本轮三版在 LB 均未同时通过两个指标。保留结构与压缩效果供后续研究，仍以较轻的 Lean29 为性能取舍对照。'
 fields['interpret']='Slim30 在这一批数据中要在 LB 追平 567 时间效率，时间比需由 108.371% 降至 107.944% 左右。Byte30 在 LB 两项点估计接近 100%，固定模型比对应持平量多约 233 B。它的时间在四点试跑和六点完整计时中与 Slim30 次序相反，多轮及布局影响都要考虑。Open30 的额外四次向量读取没有带来足够的 RA 改善。下一步优先检验能否让少量整数状态从零开始在线学习条件差异，减少预训练常量、地址构造及反馈负担。'
 s=intro()+mechanism()+evidence()
 for k,d in fields.items():
  assert '@@'+k+'@@'in s,k
  s=s.replace('@@'+k+'@@',d)
 assert '@@' not in s
 s=s.replace('以前','以前').replace('先片内、再配置内','先片内平均、再配置内').replace('在零 h','在零初值 h')
 s='\n'.join(x.rstrip()for x in s.splitlines())+'\n'
 if save:put(pub30/'SIR-D6-30.md',s)
 else:assert (pub30/'SIR-D6-30.md').read_text()==s
 return s
if __name__=='__main__':print('report',len(write()))
