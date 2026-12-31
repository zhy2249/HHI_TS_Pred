from assemble import *
def pc(a,n=4):return (f'{float(a):.{n}f}%'.replace('-','−') if a not in ('',None)else '—')
def row(t):return '| '+' | '.join(map(str,t))+' |'
def table(h,rr):
 x=h.split();assert all(len(t)==len(x)for t in rr)
 return '\n'.join([row(x),row(['---']+['---:']*(len(x)-1)),*[row(q)for q in rr]])
def handoff():
 return """## 脚本需求交接单

本次无新增服务器作业。以下规则用于后续获准的同条件复核。

1. 实验目录 SF1，文档分支 `codex/atg-e10-mixed`，独立工程 SF1-HHI.zip。对照 SF1-modes.csv、catalog.csv 和 packages.csv 验证身份。
2. 在 `source/Lib/CommonLib/TypeDef.h` 设置 `JVET_BJUT_SF1_MODE`，0 为重训练 Current，1/2/3 为 A/B/C，17 为 T9，207 为 U6，208/209/210 为替换后的 N1、六项和整模。SPS 身份按方法表核验。保留 CABAC_RETRAINED_INIT=1，禁止重新训练或运行时按配置换表。
3. 主要参照为原 Current 和同范围原 R1 联合模型 C，另对原 FD2 解码程序交错计时。优先复用已验证结果。原 FD2 程序读取 C 码流显示模式 27，SF1 程序显示 3，身份同为 0xC81B。
4. 窗口、起点、帧数、刷新周期、输入码流、日志指纹用 cases.csv。LB_HIGH 32 帧，RA_HIGH 33 帧，主、补、追加各 16 点。QP 22/27/32/37。主窗和补窗各 214 种模式，追加 47 种。逐序列逐分量四点直接比较，配置内两片等权。三套窗口分开。
5. 编译 `HHI_JOBS=4 make -j`，核对 EncoderApp、DecoderApp、DecoderAnalyserApp。每个解码点比对每帧 MD5。同点同核，交替反序，不写 YUV，不混入编译或训练。最多六个独立解码进程，压力大时降低并发。统计只收集实验范围。
6. 汇总 reports/，回传逐点比特、码率、Y/U/V PSNR、模式、参考、程序与码流指纹、校验状态、分轮解码 CPU 秒和峰值内存。临时码流、原视频与重建不上库。
7. 本轮只验收本地短窗、精确整数重放和原生小样。数据包运行 `python3 -B recheck.py` 可离线复核。正式全帧需要后续单独决定。"""
def build():
 z=idx(get('rd_summary'),'short','window','cfg')
 times=idx(get('timing'),'part','id','ref','cfg')
 fact=idx(get('factor_direct'),'trial','ref','window','cfg')
 entries=idx(get('catalog'),'short')
 def dual(u,key='bd',s='main',n=4):
  return [pc(z[u,s,w][key],n) if (u,s,w)in z else '—'for w in countries]
 def time(u,y='Current',st='ext'):
  return [pc(100 if u==y else times[st,u,y,c]['pct'],2)for c in countries]
 core=table('方法 模式 A B C 总表 权值B 主LB 主RA 补LB 补RA 追加LB 追加RA',[[n,entries[n,]['mode'],*[entries[n,][k]for k in ('a','b','c','tables','weight_B')],*[i for p0 in windows0 for i in dual(n,'bd',p0)]]for n in ('A','B','C','T1','T2','T7','T8','T9','T11','U1','U5','U6')])
 rows0=[]
 for k in ('T7','T9','U1','U5','U6','N1-U6','Six-U6','Full-U6'):
  q=entries[k,];rows0.append([k,q['ref'],*[a for p0 in windows0 for a in dual(k,'increment',p0,5)]])
 mat=table('候选 直接参考 主LB 主RA 补LB 补RA 追加LB 追加RA',rows0)
 focus=table('设计 原方案LB 联合LB 直接增量LB 原方案RA 联合RA 直接增量RA',[[name,*[r for j in range(2)for r in [dual(b)[j],dual(n)[j],dual(n,'increment',n=5)[j]]]]for name,b,n in [('SplitFlag','C','U6'),('N1','N1-C','N1-U6'),('六项','Six-C','Six-U6'),('整模含Q','Full-C','Full-U6')]])
 detail=table('比较 测试 参考 主LB 主RA 补LB 补RA 追加LB 追加RA',[[ex,u,b,*[pc(fact[u,b,f,c]['bd_611_pct'],5)for f in windows0 for c in countries]]for ex,u,b in [('留存27张','U6-K','Current'),('原3张单开','U6-O','Current'),('新3张单开','U6-A','Current'),('原3张放回','C','U6-K'),('新3张放回','U6','U6-K'),('净替换','U6','C')]])
 trip=table('来源 表数 主LB独立 主RA独立 主LB末加 主RA末加',[[g,k,*dual(h),*[pc(next(r['bd_611_pct']for r in get('rd_increments')if r['window']=='main'and r['cfg']==c and r['name']=='T7'and r['component']==g and r['context']=='ABC'),5)for c in countries]]for g,k,h in [('A',2,'T6-A'),('B',3,'T7-B'),('C',25,'T7-C')]])
 price=table('实现 LB对Current RA对Current LB对同版C RA对同版C LB对FD2原程序 RA对FD2原程序',[[q,*time(q),*time(q,'C'),*time(q,'FD2')]for q in ('C','T9','U1','U5','U6')])
 more=table('版本 参考 范围 轮数 LB时间 RA时间',[[r,b,t,int(times[t,r,b,'LB']['rounds']),*time(r,b,t)]for t,r,b in [('head','T9','C'),('head','T9','FD2'),('more','T9','C'),('more','T7','C'),('scope','N1-T9','N1-C'),('scope','Six-T9','Six-C'),('scope','Full-T9','Full-C')]])
 var=table('版本 参考 配置 分轮最低 分轮最高 逐点最慢 最慢点',[[u,b,c,*[pc(v[k],2)for k in ('low','high','peak')],v['worst']]for (s,u,b,c),v in times.items()if s=='ext' and u in ('U6','T9')and b in ('C','FD2')])
 call=table('方案 权值B LB每标志 RA每标志 LB每常规bin RA每常规bin 峰值',[[r,entries[r,]['weight_B'],*[f"{float(z[r,'main',c][k]):.3f}"for k in ['per_flag','per_bin']for c in countries],z[r,'main','LB']['peak']]for r in ['A','B','C','T7','T9','U1','U5','U6']])
 v6=[float(times['ext','U6',b,c]['pct'])for b in ('C','FD2')for c in countries]
 v6msg='U6 在本批四项平均时间比中都不超过 100%。'if max(v6)<=100 else 'U6 未在两种配置和两个 C 参照下同时满足时间比不超过 100% 的要求。'
 notes=handoff().replace('`',chr(96));put(release/'Handoff.md',notes+'\n')
 s=f"""# SF1 · R1 三组 SplitFlag 查找表级交叉研究

2026-12-27　｜　冻结权值　｜　主、补、追加短窗分别评价

## 1　建议保留什么

**压缩效率优先保留 U6，复核时保留原版 C 和首批候选 T9。** U6 在同一个 SplitFlag 上保留原联合模型的 27 张表，移除 C12、C15、C21，换入时域模型的 A08、A09、A15。所有表号从 0 起。静态仍为 30 张，权值从 960 B 增至 1,056 B。主窗对原组三同范围的直接改善为 LB 0.01247%、RA 0.00543%。{v6msg} 窄幅差值不宜解释为确定的速度优势。

U6 对原 C 的 48 个 QP 点有 39 个节码、2 个持平、7 个回退。主、补、追加共六项配置平均都改善，但 U6 是看过主窗和补窗后选出的方案。追加窗也来自项目历史数据。当前证据支持小幅增量，尚不能外推为正式 CTC 收益。

{focus}

整模的约 2% LB 收益包含全部已有效果。表中直接增量才是本次更换 SplitFlag 带来的变化。其余语法家族、原始量化、模式决策及重建保持不变。

## 2　为什么能交叉，哪些地方不能直接相加

A 为纯时域 VRM-L，B 为 W1，C 为 J3-Add。均采用 ER1 在 29 个 BVI-DVC 源、137 条码流上从中性权值拟合出的 R1 版本，仍保留早期模型的表结构和筛选历史。全程未重新训练，所有单元值、表地址、阈值、各表步长与短长路径条件冻结。选表本身依赖数据，需单独说明选型和复核范围。

原模型把多个表的常数部分合并成一个截距。任意删掉一张四位表却保持整个截距，等价于平白加入固定的负修正。为使任何子集都有明确语义，以下按表的全部 64 个地址均匀分配常数。令第 j 张表原值乘步长为 vⱼ，均值为 μⱼ。一段共同启用的表集合 L 对应总截距 b。要求偏置之和等于 b，同时最小化各表中心与均值的平方差。由拉格朗日乘子立即得到唯一分配

$$z_j=\\mu_j+\\frac{{b-\\sum_{{k\\in L}}\\mu_k}}{{|L|}}.$$

对子集先把相应 z 求和，统一向最近整数舍入，半数向上。该定义只读表的常数，不使用标签。若共同启用的表彼此平移常数且总和平衡，中心同步平移，子集的校正不变。原表全开必然复原。该分配是一种可复算的选择，单张表的独立效果对中心定义仍可能敏感。

- A 为有符号八位表，固定零点，单位 ln(2)/16，只有原先适用的帧间事件才访问。B 由 16 张前缀和 16 张可选扩展组成，截距分别为 230 和 168，单位 1/64。C 为 30 张四位表，截距 495，单位 ln(2)/64。B 的 SplitFlag 没有在线校准槽，仍存在部分额外历史字段。
- 对选中各段，令 a、b、c 表示已扣相应截距的整数和。交叉模型使用 `4a + floor((1477b+512)/1024) + c`。1477/1024 近似 1/ln(2)。最后把整数和加 194，夹至 0～384 后右移两位，调用 R1 的 97 级赔率映射。原版 B 对照仍走原有概率映射，B-map 另测统一投影造成的差异。U6 和 T9 无 B 项，单位换算精确。三组间没有逐表地址串联。
- 例。U6 的联合表子集截距为 {entries['U6',]['tables'] and next(x['biasC']for x in get('all_modes')if x['short']=='U6')}。当其扣除截距后的分数为 5，三张 A 的原始输出合计为 −2 时，总分为 −3，映射索引为 47。此例用于说明整数运算。实际地址、值和码流可在所附实现中复算。
- 规模筛选对原 C 的对数几率近似做二阶展开。若改换表引起的变化记作 u，目标真值为 y，参考概率为 p，名义代价变化近似 `[(p−y)u + p(1−p)u²/2]/ln(2)`。交叉项能识别两个表对同一误差的重复修正。此式只筛选整表开关，最终结论采用真实整数区间和终止、转义、标识费用。

## 3　独立、联合、增量

{core}

以上均为 **SplitFlag 单开、相对重训练 Current** 的 6∶1∶1 BD-rate。原始 B 的固定表数 32 超出候选预算，仅用作对照。下表直接对同作用范围的 C 版重新积分，负值节码。

{mat}

### U6 三张表的净贡献

{detail}

在相同 27 张表上，换入的三张表能再省 0.03023% / 0.01355%，但被换掉的三张表原本也能贡献 0.01777% / 0.00812%。独立效果有相当部分已被其他表解释。两条直接比较的差值可以直观说明量级，最终使用 U6 对 C 的曲线重算值。分块对照为分析用的整数重放，非独立工程模式。

### 三种来源同时参与

{trip}

T7 为两张 A、三张 B 和 25 张 C 的同事件混合。每个来源单开均有用，B 在另外两组已有时主窗 RA 末加略有增码。表级互补性与完整模型的强弱不能相互替代。T11 保留 A+B，去掉全部 C，两个主配置均不及 C。

### T9 怎样得到 U6

T9 用 A08、A09、A15、A19 替换 C12、C15、C16、C21。保留 26 张 C 表后，分别枚举新旧四张表的全部子集。A08 在主窗 LB、RA 末加分别为 −0.01457%、−0.01360%，A09 为 −0.02576%、−0.00011%。C16 的 RA 末加为 −0.00870%，A19 的边际作用不稳定。因此在 T9 的基础上尝试保留 C16，减少部分 A 表的使用。U 系列属事后探索。

诊断表另按四张表全部加入顺序做平均。给定背景大小 k，每个具体背景的权重为 1 / [4·C(3,k)]。被分配的是同一 Current 基准上两条 BD-rate 数值的百分点变化。四张表的归因相加等于全开与固定 26 张表之间的数值差。跨方法的真实增量仍用指定参考直接计算。

## 4　表数、开销和复杂度

{call}

静态表数按取用的原表计，运行均值按主窗实际事件统计。A 在帧内不读取。U6 的峰值 30 张表、每表 6 个原始二值条件，最多 180 次逻辑判断，与 C 等规模。其帧内路径仅 27 张表。A 的原始地址不涉及联合模型重排过的特征槽，复用同一份时间邻域采样，无需再复制一份输入或额外参考图。U6 的 96 B 额外权值来自三张八位表替换三张四位表。权值量未计地址生成代码、上下文、参考标签、概率映射和路由。通用研究工程包含三套表共 791 张，表数预算指单一候选的有效需求。未做硬件综合。

### 扩展工程，主窗四轮

{price}

{var}

FD2 是上一轮未改程序，读取同一份 C 码流。C 是本轮同程序的原表对照。精简计算对全部 SplitFlag 单开方案一视同仁。无分裂选择的节点跳过预测采集，非 SplitFlag 事件跳过额外选路，仍推进真实历史，关闭无消费者的系数游标。C 与交叉版使用相同的静态分派方式。没有计入滤波和其它公共优化。

### 首版保留记录

{more}

首版 149 种模式，扩展版 214 种。head 六轮直接比较，more 与 scope 为两轮筛选；不同批次独立计算。T9 在首版六轮相对同程序 C 为 100.52% / 100.21%。同构建两轮的数值也有变化。各批使用同核、交替反序、统一逐帧哈希，不写重建，最多六个并行解码进程。每点先取进程 CPU 秒中位数，再将同配置 8 个点的时间相加求比。分轮范围不等于置信区间。未计时的版本不推断耗时。没有对 U6 的完整整模进行独立计时。

## 5　样本、证据与边界

- BVI-DVC 选型。92 条未截断记录可直接对齐。另 45 条使用已有原始流只读复核，按原来的抽样索引逐个验证地址，三方共 2,658,992 个匹配事件。23 个源用于选型，6 个源用于检查。R1 历史权值已见这 29 个源。枚举 30×(20+32) 种单表替换，按每点样本数平方根加权的名义费用，只有 5 种在选型 LB、RA 同时改善，检查组无一同时保持。这些估计与之后的整流结果有差异，不能当作实际 BD-rate。
- 主窗 LB 为 BQMall 与 Johnny 从 64 起，RA 从 256、64 起。补窗 LB 为 BasketballDrill 64、FourPeople 96，RA 为 RaceHorsesC 128、BlowingBubbles 256。追加窗 LB 为 BasketballDrill 384、Johnny 352，RA 为 BasketballDrill 192、PartyScene 96。主、补窗使用了已有观察位置。追加窗未用于最初选表，属于早期结构研究的历史片段。U 系列提出前已看过 T 系列的追加结果。无全盲或全帧结论。三套窗口分列。
- 全部 LB_HIGH 32 帧、RA_HIGH 33 帧，QP22/27/32/37。Johnny 的 RA 属补充条件。依项目规则排除 NAL 类型 5、6，保留实验信令。每片按 Y/U/V PSNR 各自用 PCHIP 积分，6∶1∶1 加权后配置内两片等权。主窗与补窗各 214×16 点，追加 47×16 点，共 7,600 个固定决策整数重放点。分块解释另有 288 个重放点，其中含重复参照。未将原生小样单点并入 BD-rate。
- 原始 A、B、C 及五个合开对照共 256 条码流逐文件摘要复现，原始 SplitFlag 三路概率逐 bin 相同。首次接入时漏记 B22 所用的 q241 时间戳。T13、T15-BC 的初次解码出错。补齐依赖后重新构建，未改选表、权值或计费流。149 模式和扩展 214 模式分别验证 LB 与 RA 各一个三帧前缀。扩展 U6 另有主窗普通解码计时及补、追加窗全部 32 点哈希。T9 原生短验用 RaceHorsesC 128×128 QP37，LB 5 帧与 RA 41 帧，编码器重建、独立解码和 Current 逐字节一致，另验分析器及 CRA 入口。U6 另做 LB 5 帧原生编码，未对 U6 全部四点重新编码。
- 完整构建和解压配置已验证。宏 0 在 9 个关联编译单元通过语法检查。没有另做完整宏 0 链接。保留原版文件与原有标识，交叉方案另分实验身份。实验代码不兼容标准解码器。

{notes}
"""
 put(release/'SF1.md',s.replace('`',chr(96)).replace('筛选；不同','筛选。不同').replace('整流结果','完整码流结果'))
if __name__=='__main__':build()
