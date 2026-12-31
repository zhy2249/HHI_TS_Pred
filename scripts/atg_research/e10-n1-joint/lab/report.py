from catalog import *
from rate import led
def pc(t,n=4):
 return f'{float(t):.{n}f}%'.replace('-','−')if t not in (None,'')else '—'
def row(l):return '| '+' | '.join(map(str,l))+' |'
def grid(title,a):
 h=title.split();assert all(len(v)==len(h)for v in a)
 return '\n'.join([row(h),row(['---']+['---:']*(len(h)-1)),*[row(z)for z in a]])
def handoff():
 return """## 脚本需求交接单

本轮只核验短窗，不提交服务器作业。

1. 轮次 NJ1，文档分支 `codex/atg-e10-mixed`，工程为单独交付的 NJ1-HHI.zip。以 packages.csv 及 files.csv 的指纹为准，旧程序不覆盖。
2. 宏 `source/Lib/CommonLib/TypeDef.h` 中 `JVET_BJUT_NJ1_MODE`。0 为 Current，1 为 R，5、6、7 为 H、B、L，8 为 H56，9 为 L28，13 为 B56，17 为 Pr。其余按 NJ1-modes.csv 查表，共 290 个不同模式。核对 mode 及 identity，别名由 NJ1-aliases.csv 追溯。
3. 参考为原始重训练 Current，另外直接对原组三 R1 N1、同程序 R 及上一轮 SF。禁用与实验无关的公共优化，不重训，不按片切换模型。旧组三解码器对 R 识别模式 7，本工程为 1，同一 0xD311。
4. 使用 cases.csv 中 48 个主、补、追加短窗点。主窗 BQMall、Johnny。LB_HIGH 32 帧，RA_HIGH 33 帧，QP 22/27/32/37。主、补每点 290 模式，追加 218 模式，按表复用程序和参考。所有实验先在独立副本预检。
5. 使用 `HHI_JOBS=4 make -j`，检查 EncoderApp、DecoderApp、DecoderAnalyserApp。逐帧 MD5、每进程 CPU 秒、峰值内存、码流、版本和计费比特需核验。同点同核交替计时，正式计时不输出 YUV，不叠加编译或训练。最多六个独立解码进程。
6. 每组汇总到 reports/。回传身份、日志指纹、逐点码率与 Y/U/V PSNR、PCHIP 分量及 6∶1∶1 BD-rate、时间和异常清单。分别对 Current 和同范围旧版重新积分，不混用不同窗口的平均。
7. 已完成本地短窗。优先在已交付数据目录执行 `python3 -B recheck.py` 离线复核。后续复现请记录构建与启动命令及输出位置，暂不开展正式全帧。""".replace('`',chr(96))
def generate():
 cat0=idx(get('catalog'),'name');d0=idx(get('direct'),'trial','ref','window','cfg');hub=idx(get('complete'),'family')
 t=idx(get('attribution'),'family','window','cfg','task')
 timing=idx(get('timing'),'block','trial','ref','cfg')
 def pair(name,ref='Current',win='main',digits=4):return [pc(d0.get((name,ref,win,c),{}).get('bd_611_pct'),digits)for c in cfgs]
 def clock(name,ref='Current',stage='main'):return [pc(timing.get((stage,name,ref,c),{}).get('pct'),2)for c in cfgs]
 def tp(n):return [pc(cat0[n,][c+'_cpu'],2)for c in cfgs]
 def names0(ids):
  ans=[]
  for name in ids:
   r=hub[name,];u=name+'-ALL'
   ans.append([name,r['title'],r['mode'],r['allocated'].replace(' ','/'),r['distinct'],r['weight_B'],*pair(u),*pair(u,'R-ALL',digits=5),*tp(u)])
  return grid('代码 方案 宏值 各项配额 并集 权值B 主LB 主RA LB对R RA对R LB时间 RA时间',ans)
 a=names0(['R','SF','H','B','L','Pr','B56','H56','L40','L28','L27','H78'])
 b=names0(['A','W','BX','CX','UX','X32','X28'])
 perf=[];mx=[]
 for j in range(4):
  for test in ['R','H','B','L']:
   z=[t[test,'main',c,str(j+1)]for c in cfgs];n=z[0]['solo']
   perf.append([f'N1.{j+1} '+zh[j],test,n,z[0]['mode'],z[0]['n'],*[pc(v[k])for k in ('alone','vs_old','last')for v in z],*tp(n)])
  for test in ['H','B','L','B56','Pr','L28']:
   z=[t[test,'main',c,str(j+1)]for c in cfgs]
   mx.append([zh[j],test,*[pc(v[k],5)for k in ('in_original','without_header','last')for v in z]])
 units=grid('语法 档位 实际开关 宏值 表数 LB独立 RA独立 LB对原项 RA对原项 LB末加 RA末加 LB时间 RA时间',perf)
 inc=grid('语法 档位 LB替换 RA替换 LB扣标识 RA扣标识 LB末加 RA末加',mx)
 win=[];share=[];sc=[]
 for n in ['R','SF','H','B','L','Pr','H56','B56','L40','L28','L27','H78']:
  u=n+'-ALL';q=hub[n,]
  win.append([n,*[v for f in sets for v in pair(u,'Current',f)],sum(int(d0[u,'R-ALL',wd,c]['wins'])for wd in sets for c in cfgs),sum(int(d0[u,'R-ALL',wd,c]['ties'])for wd in sets for c in cfgs)])
  share.append([n,q['summed'],q['distinct'],q['shared'],q['triple'],q['duplicate'],q['weight_B'],q['history'],*[f"{float(q[c+'_avg_per_n1']):.2f}"for c in cfgs],*[f"{float(q[c+'_avg_per_regular']):.3f}"for c in cfgs],max(int(q[c+'_peak'])for c in cfgs)])
  if n in ('R','SF','H','B','L','Pr','B56','L28','L40'):
   for z in ['Six','Full']:
    k=n+'-'+z;sc.append([n,z,*pair(k),*pair(k,'R-'+z,digits=5),*tp(k)])
 check=grid('方案 主LB 主RA 补LB 补RA 追加LB 追加RA 胜点 同码点',win)
 usage=grid('版本 相加 去重 共享 末三项共用 重复数 权值B 额外历史 LB每事件 RA每事件 LB每bin RA每bin 峰值',share)
 above=grid('版本 范围 LB总 RA总 LB增量 RA增量 LB时间 RA时间',sc)
 core=grid('候选 对Current·LB 对Current·RA 对同构建R·LB 对同构建R·RA 对ER1·LB 对ER1·RA',[[n,*clock(n),*clock(n,'R-ALL'),*clock(n,'ER1')]for n in ['R-ALL','H-ALL','Pr-ALL','L28-ALL']])
 spread=grid('候选 参考 配置 分轮低 分轮高 更快点数 去一点最低 去一点最高 逐点最慢 最慢点',[[n,b0,c,*[pc(q[k],2)for k in ['low','high']],q['faster']+'/8',*[pc(q[k],2)for k in ['leave_low','leave_high','peak']],q['worst']] for (st,n,b0,c),q in timing.items()if st=='main'and n in ('Pr-ALL','H-ALL','L28-ALL')and b0 in ('ER1','R-ALL')])
 rel=grid('候选 参考 主LB 主RA 补LB 补RA 追加LB 追加RA',[[n,r,*[a for wd in sets for a in pair(n+'-ALL',r+'-ALL',wd,5)]]for n,r in [('H','SF'),('B','SF'),('Pr','SF'),('B56','SF'),('L28','L'),('L40','L'),('H56','H'),('B56','B')]])
 comp=grid('方案 窗口 配置 Y U V 加权',[[n,panel[w],c,*[pc(d0[n+'-ALL','Current',w,c][f])for f in led.BD]]for w in sets for n in ('R','H','Pr','L28') for c in cfgs])
 hand=handoff();put(release/'Handoff.md',hand+'\n')
 text=f"""# NJ1 · 四个划分语法的独立优化与共享查表

2026-12-27　·　R1 冻结权值　·　290 种模式　·　LB_HIGH 与 RA_HIGH 短窗

## 1　选择建议

**完整 N1 保留三档代表。** 当原组三 56 张表是主要资源预算时选 Pr。追求压缩上限时保留 H。偏重减少表和逻辑读取时保留 L28，若更看重 RA，可改看 L40。所有档位使用同一套规则跑 LB 与 RA，未针对配置另外切换模型。

{a}

主窗 BD-rate 以原始重训练 Current 为参考。增量列以原组三的 R1 N1 为参考，单独重算分量曲线。负数节码，时间以 Current 为 100%。权值 B 只统计所用表的原始紧凑权值。R 是完整划分族，SF 仅用上一轮 U6 替换 SplitFlag。H、B、L 是四个子项独立选表后直接合开的结果。H56、B56、L28 等另考虑物理表复用。代码表示设计意图，不按测试收益事后改名。

- **H** 在每套窗口的两项平均都超过 R。48 个实际点中节码 42 个、同码 2 个。H 的四项共需 78 张不同表，较 R 多 22 张，权值多 1,088 B，需维护 W1 的一部分历史。放宽单项资源能带来额外收益，尚不能将该版压缩到 56 张表同时保留全部收益。
- **Pr** 共用 56 张表，比 R 多 96 B 权值。主窗相对 R 再省 LB 0.01597%、RA 0.00139%。这个差异中大部分来自前一轮 U6。仅对 SF，Pr 的主窗增量为 −0.00080% 与 −0.00034%，补窗分别回退约 0.00026% 与 0.00017%。不宜把 Pr 的全部增量算作本轮新增成果。
- **B56** 重选了后三项的共享表，在主窗两配置都有改善，补窗 LB 有回退，适合保留作独立的结构对照。H56 在主窗两配置均未超过 R，说明只按开发集的整体损失重新分配表数存在风险。
- **L28** 的物理表数减半。主窗取其独立 BD-rate 节省量绝对值除以 R，对 LB、RA 分别保留约 89.7% 和 90.3%。L27 的权值正好减半，RA 损失更大。这些比例只描述本样本。软件解码时间没有随表数等比例下降。

## 2　四项单开和条件贡献

{units}

“独立”是本项单开对 Current。“对原项”是本项对同语法的 R 版本。“末加”是四项合开对删掉这一项的三项合开。每项取自己的精确整数码量，独立和条件贡献不相加。时间为对应单开方案的主窗实测。B 的首项最终与 R 相同，B 的第四项与 H 相同，复用相同标识和测量。

- 是否划分（SplitFlag）贡献最大。原版 30 张表，H 放宽到 37 张表仍与此前 30 张表的 U6 接近。Pr 延用 U6 的 A08、A09、A15，保留 27 张 C。
- 四叉划分（SplitQtFlag）具有最清楚的额外潜力。H 用 31 张表。单独放回 R 时，相对完整 N1 主窗再省约 0.0146% 和 0.0073%。L 单开只需 12 张表，接近原 26 张表的节码能力。这里的 12 张与原后三项共用的集合不同，不能把局部减少的 14 张直接当作整族节省。
- 水平或垂直（SplitHvFlag）与二叉或三叉（Split12Flag）在 RA 单开时要独自承担实验信令。H 的方向单开轻微增码，合开后末加仍改善。第四项在 Pr 中不再访问 C46，四叉和方向两项仍要使用 C46。这样只省部分读取，物理表数维持不变。
- 相对 R 的“放回原版”只变更一个任务，其余三个任务完全相同。下面把这一实验与扣除独立标识的诊断以及末加实验并列。扣除标识只用于解释极小的收益，不是可直接交付的合法码率。

{inc}

对具备完整非空子集的方案，另计算顺序平均归因。在四项的全部 24 个加入顺序中，记录每项加入前后各自对 Current 的 BD-rate 数值之差。若背景已有 k 个其他任务，每个具体背景的权重为 1 / [4·C(3,k)]。该列以百分点表示，四项合计复原合开版的数值。直接增量仍以两条曲线重新积分为准。缺子集时不做估计。

## 3　资源如何共享

{usage}

“相加”为四项局部表数之和，“去重”为来源与原始表号构成的物理并集。“共享”是至少两项使用，“末三项共用”是三个次级语法都使用。“额外历史”指是否需访问 W1 额外历史。每事件平均以所有 N1 常规 bin 为分母，每 bin 平均以全部常规 bin 为分母。峰值为本窗口单个 N1 事件的最大逻辑读数。

原组三中的 N1.1 使用 C00～C29，后三项使用 C30～C55。按分支相加得到 108，实际只有 56 张。独立优化 B 的四项总数仅 105，重合减少后物理并集却升至 70。L 的总数为 51，实际有 43 张。L28 的总数为 44，实际只有 28 张。由此可以量化为什么独立压缩每张表和全局优化的目标常常不同。

资源范围只计本次划分任务。通用验证工程内保留 R1 全部 791 张表及可切换分派。部署指定候选可以保留其实际访问子集，但本文不把 28 张表当作通用二进制的全部只读数据。字节数未包含地址逻辑常量、路由、指令、概率投影、上下文和参考标签图。时域模型沿用原有参考访问与标签支持。原组三的历史、空间和时间统计最多提取一次，各子项独立决定哪些表参与。每张表原有 6 个二值条件，H 最多 37 次查表，Pr 最多 30 次，L28 最多 18 次。条件可能复用，不等价于实际执行指令。未做 RTL 测量。

## 4　跨窗口核查与放回整模

{check}

每项均为相对 Current 的独立 6∶1∶1 BD-rate。胜点和同码点以同范围 R 的 48 个计费码量为参考。同一序列的几个 QP 相关，胜点不等价于独立统计样本数。不同片段保持分开。

{rel}

上表为直接参照比较，特别区分相对早期 U6 的新增价值以及合并压缩预算所付出的代价。

{above}

Six 在原组三的 N1～N6 中仅替换 N1。Full 还保留了 Q。总收益相对 Current，增量相对原来对应的 R-Six 或 R-Full。其它模块早已有的收益不能计入 NJ1。横线为未单独计时。

把 Pr 放进整个原组三后，同批两轮解码时间对原 R-Full 为 LB 100.99%、RA 100.07%。H 放回整模后依次为 100.64% 和 100.75%。这些时间是整模的直接对照，与仅开启 N1 的六轮数据分开。两轮不能确认整模也满足零增时。

### 其他对照

{b}

A、W 分别用旧时域与非时域表。BX 保留原 SplitFlag，CX 只替换首项，UX 将 U6 接上 H56 的次级部分。X32、X28 用于观察把表在首项与后三项间重新分配的代价。详见各模式表号和实际有效分配，数字后缀是候选名称。

## 5　测量条件与时间波动

{core}

{spread}

ER1 读取原组三旧 N1 码流并运行此前的专用程序。R-ALL 由 NJ1 工程读取同一条流，使用同一套原始权值。两者与 Current 均在同批主试验中测量。每点任务固定核心，六轮平衡顺序，包含逐帧哈希，不输出 YUV。每点取进程 CPU 秒中位数，再按同一配置的八点时间合计相除。没有通过公共滤波优化抵扣本算法成本。去一点的两列为依次去掉一个点再算比值的最小和最大值。实测相差几个千分点时不据此认定稳定加速。

Pr 对 ER1 的时间均值满足不高于原程序的目标。同构建对 R，LB 低约 0.52%，RA 高约 0.09%。结果支持时间基本持平，不足以说明严格的零增时。H 的表数、权值和历史成本高于预算，不能用偶然出现的低耗时抵扣资源差。其它合并版、34 种不同单开及 10 种整合路径均用各自的两轮正反顺序，适合筛选。相同配置下负载、调频与程序布局仍会产生波动。

## 6　构造、评价与复现边界

1. **选表集合。** 保留三套 ER1-R1 既有地址、阈值、原始单元、量化步长和激活条件。A 使用八位值，B 与 C 在 N1 使用四位值。首项可选 20＋32＋30 张，后三项来自另一个共享字典 20＋16＋26 张。总计 144 张。本轮沿用此前不重新训练的边界，未拟合新的权值。
2. **共同分值。** 对共同启用的一段原始整数表，以每张表 64 个地址的均值 μⱼ 和原总截距 b 定义中心 zⱼ＝μⱼ＋(b−Σμᵢ)/m。这是总和为 b 时距均值平方和最小的唯一解。选中子集的中心先求和再舍入。B 的公共与扩展段分开。合开时将 A、B、C 去中心分数转换到 ln(2)/64 的相同单位，以 4a＋⌊(1477b＋512)/1024⌋＋c 累加，沿用 R1 的 97 级赔率映射。这里小写 b 代表 B 的分数。原 W 对照沿用其原有概率投影。N1 不使用额外反馈校准槽。全部已完成事件推进相同的原始历史，按需维护额外语法轨迹。
3. **联合分配。** 二元事件的基准概率为 p、真值为 y，表的加入或删除在对数几率上引入 u。以 [(p−y)u＋p(1−p)u²/2]/ln2 作名义费用变化的二阶近似。u 是按 0/1 开关选中的分数变化，交叉项保留同一事件内表的相关性。对子项独立搜索添加、删除和等数换表。合并时维护任务与物理表的关联矩阵。删除一列会同时改变所有使用它的任务，重新检查每个任务的开关，允许另一项保留同一列。对每个可用预算保留多个表集合，再用整数概率行的名义费用复核。未证明全局最优。按筛选流程，先评价 206 条独立内核记录，再以 498 个去重后的内核检查 279 个字典分配方案。最终 290 个模板模式实际使用 56 个不同内核，内核编号与物理查找表的数量分开统计。
4. **筛选目标。** 既有 BVI-DVC 码流 29 个源、137 点、3,110 帧实例、8,967,392 个 N1 事件。按源编号将 02、08、12、17、25、28 分为开发检查，其余用于初筛。对每个配置按 N1 事件数的平方根近似平衡片段，开发检查对最终名义评分占 33%，两配置平均与较差配置按 70% 与 30% 综合。该检查集参与选择，原 R1 也曾在全部 29 个源上拟合。实际候选表在读取本轮 BD-rate 之前生成，Pr 用了此前已有的 U6。各方法的报告和推荐充分考虑本轮观测，不视作全盲验证。
5. **测试范围。** 主窗 LB 为 BQMall 与 Johnny 从 64 起，RA 分别从 256 与 64 起。补窗 LB 为 BasketballDrill 64、FourPeople 96，RA 为 RaceHorsesC 128、BlowingBubbles 256。追加窗 LB 为 BasketballDrill 384、Johnny 352，RA 为 BasketballDrill 192、PartyScene 96。阶段内均用 LB_HIGH 32 帧、RA_HIGH 33 帧，QP22/27/32/37。Johnny 的 RA 为补充条件，BlowingBubbles 属 D 类。均为项目历史位置，追加窗属于早期结构研究的历史拟合点。先按各片 Y/U/V 分量 PCHIP 积分，再按 6∶1∶1 加权并在同一窗口配置内两片等权。没有补点或正式全帧。
6. **编码证据。** 主、补各 290×16 点，追加 218×16 点，共 12,768 个固定决策整数重放点，逐事件逆校验，原始 Current 逐字节还原。1,328 个历史参照点的码流文件指纹一致。全部 290 个模式各验 BQMall LB 和 Johnny RA 的 QP27 前 3 帧。H、Pr、B56、L28 在两套后续窗口另验整段重建哈希，部分主窗 QP32 另核对输出 YUV。H、H56、B56、Pr、L28 用 RaceHorsesC 128×128 QP37 原生复编码 LB 5 帧，Pr 另做 RA 41 帧和 CRA 入口。编码重建、独立解码与 Current 均一致。四点结果没有逐版重新跑原生编码。
7. **交付。** 主计时工程初次完整编译的默认模式为 8，原生切换使用相同构建条件重编编码器入口和模式初始化单元。交付源码仅将默认值设为已验证的 17，另作干净目录完整构建和重建验证。关闭实验的宏 0 在关联编译单元做语法检查，未单独重新链接宏 0 的完整程序。原始 Current 用已有独立二进制，新解码器可以读取该对照流。只将冻结的相同语义沿用旧标识，原程序会拒绝未知组合。选择宏与编号按本轮方法表执行。

### 主要版本分量结果

{comp}

{hand}
"""
 put(release/'NJ1.md',text.replace('表。','表。').replace('N1。','N1。').replace('延用','沿用'))
if __name__=='__main__':generate()
