from analysis import *
def build():
 body=[(lab/'report_top.md').read_text()]
 def put(s):body.append('\n'+s.strip()+'\n')
 def table(keys,arr):
  head=keys.split();r0=[head,['---']+['---:']*(len(head)-1),*arr]
  assert all(len(z)==len(head)for z in r0)
  put('\n'.join('|'+'|'.join(map(str,line))+'|' for line in r0))
 def f(x,k=4):return f'{float(x):.{k}f}'
 def show(q,k,d=4):return ' / '.join(f(v[k],d)for v in q)
 sc=idx(get('scorecard'),'model','part','cfg')
 def row(n,part='pair'):return [sc[n,part,c]for c in ['LB','RA']]
 gains=idx(get('gains'),'model','part','cfg','sample')
 whole=idx(get('whole'),'model','cfg')
 size=idx(get('sizes'),'model','part')
 cost=idx(get('cost'),'model','part','cfg')
 a='F2_6-safe';p0='P1_6-auto';b='F1_6-auto';m0='tI_F8-skip'
 tags0={old:'567',a:'D3-F',p0:'D3-P',b:'D3-B',m0:'D3-M'}
 name=lambda n:tags0.get(n,n)
 table('模型 满秩项 非常量字符 一阶能量% 前二阶% 前三阶% 最好四位% 最好五位%',[[name(r['model']),r['all6'],r['terms'],*[f(r[k],2)for k in ['degree1','degree2','degree3','r4','r5']]]for r in get('rank')if r['part']=='joint'])
 put('分母为这 120 个原位置各自去掉常量后的频谱能量之和，每张表的 64 个地址等权。没有按真实访问次数或角色增益重新加权。X14 原位置最多十四个非平凡字符，仍有 119 个位置满秩，解释了直接继续裁剪布尔项的困难。')
 put((lab/'notes.md').read_text())
 put(r'''
## 5　计量方法和统计范围

设工作点 \(i\) 的 Current 整点比特为 \(R_i\)，\(p=(u'+1/2)/512\)，\(\ell=-y\log_2 p-(1-y)\log_2(1-p)\)。技术方向 \(A\) 的独立贡献和相对原版的增量为
\[
 S_{i,A}=\frac{100}{R_i}\sum_{e\in A}(\ell_{\mathrm{Current},e}-\ell_{\mathrm{new},e}),\quad
 \Delta_{i,A}=S_{i,A}-S_{i,A}^{567}.
\]
对每点的概率读出独立替换，既有输入行和后续真值序列不变。事件不重叠，因此两方向在固定轨迹下可相加。完整版本为 \(S^{567}+\Delta_{N07}+\Delta_{N02}\)。每配置每个 QP 及每段等权。保留率用平均值之比。正值表示节省，差值为百分点。分量、失真、实际算术区间、字节终止、模式变化与后续传播都未重测，不将这些百分数作实际 BD-rate。

## 6　实验结果

### 6.1　哪些信息必须联合表示

M4 与 S4 均为四个公共条件及每格最多 12 个整数投票，M4 依赖均值，S4 依赖条件斜率。A4 逐原位置直接删位。L4 允许异或空间。I4 允许有符号计数。C4 取两种联合构造，U4 额外允许回收一个线性投票。后两行扩大为 32 格。后缀 four 代表对多值响应使用四位整数。表中保留率为 LB / RA。
''')
 ms=['S0v96b0','M4v12b3','S4v12b3','S5v112b0','A4_four','L4_four','I4_four','C4_four','U4_four','C5_four','U5_four']
 table('方法 N07保留% N02保留% 合计保留% 响应B 含控制B',[[n,*(show(row(n,k),'ret',2)for k in ['N07','N02','pair']),row(n)[0]['payload']or'—',row(n)[0]['size']or'—']for n in ms])
 put('S0 为不分区的一次项近似，S5 每格允许稠密读出。两者仅作为表达能力对照，未混报部署字节。四位的 A4、L4、C4 响应同为 960 B，控制开销并不相同。计数法允许非二次幂的标签数。相同响应预算下，N07 的 C4 在两配置均优于简单删位，而 N02 的 LB 没有相同结论。U4、U5 额外付出了线性斜率和连线的代价。')
 put('### 6.2　同一候选上的两项收益与全模型估算')
 noms=[old,'cX14','cY11','rH25_18','tI_F8-T3','P1_6-T3','F1_6-T3','F2_6-T3','F2_6','U5_6-T3',p0,b,a,'F2_6-auto','J2_6-safe',m0]
 table('版本 批次 N07节省% N02节省% 两项加总% 两项保留% 完整节省%',[[name(n),'补充'if n in follow+analytic else '初始',show(row(n,'N07'),'saving',5),show(row(n,'N02'),'saving',5),show(row(n),'saving',5),show(row(n),'ret',2),show(row(n),'total',5)]for n in noms])
 put('每个数对依次为 LB / RA，完整节省包括未改的其他七个方向。D3-P 的两项合计略超过原 567，N07 仍有损失。D3-B 的 LB 也略有提高，RA 略降。D3-F 接近保留原有能力，在两种配置下均有小幅损失。原版 567 加同类校准也是必要对照，避免把校准收益全部归给降维。')
 put('### 6.3　剥离压缩效果与校准效果')
 ct=idx(get('factorial'),'base','rule','part','cfg')
 tb=[]
 for n in [p0,b,a,'F2_6-auto','F2_6-skip']:
  A,rule=n.split('-')
  q=[ct[A,rule,'pair',c]for c in ('LB','RA')]
  tb.append([name(n),*[show(q,k,5)for k in ['approx','added','net','teacher_added','interaction']]])
 table('版本 只压缩 加校准增量 相对567净值 原版同类校准 交互差',tb)
 put('单位为百分点。交互差把压缩后的校准增益减去原版同类校准增益。不同底座的 W 和 auto 会各自重估系数与启用位置，交互差也包含重拟合。skip 为同一固定公式，归因更直接。D3-M 没有替换旧查询，仅检验合并索引机制。')
 put('### 6.4　逐语法和内容稳定性')
 u=idx(get('breakdown'),'model','group','cfg')
 tab=[]
 for g in core:
  getg=lambda tag:[u[tag,str(g),c]for c in ['LB','RA']]
  tab.append([kind[g],title[g],show(getg(old),'saved',5),*[show(getg(n),'increment',5)for n in [p0,b,a,m0]]])
 table('方向 语法 原贡献% D3-P差 D3-B差 D3-F差 D3-M差',tab)
 put('多数配置下，压缩 g19、g5 的困难比只看原贡献大小更突出。D3-F 的合并索引对 LB 有正增量，足以抵消同方向的另两项损失。RA 的合并索引也改善，但增量更小。不能把 N02 的结果外推到 N07。')
 c0=by(get('sensitivity'),lambda q:(q['model'],q['cfg']))
 tb=[]
 for n in [p0,b,a,m0]:
  for r in row(n):
   qs=[float(v['change'])for v in c0[n,r['cfg']]if v['omitted']!='-']
   tb.append([name(n),r['cfg'],f(r['main'],6),f(r['extra'],6),f(r['change'],6),str(r['win'])+'/16',f(min(qs),6),f(max(qs),6)])
 table('版本 配置 主窗差 追加窗差 合并差 改善点 剔一片最小差 剔一片最大差',tb)
 put('敏感性先在片源内合并时间窗，再按片源等权并逐个剔除。它检验样本组成，不能充当统计置信区间。D3-P 的 RA 主窗增加、追加窗减少。D3-M 的 LB 改善主要来自 Johnny，保留的负例包括 BQMall。')
 put('### 6.5　单独检验概率、Skip 与证据的作用')
 table('数据集 状态 LB估计 RA估计 合并估计',[[lab,role,*(f(mom[stg,str(s),cfg]['rate'],4)for cfg in ['LB','RA','pooled'])]for mom in [idx([m for m in get('moments')if m['base']==old],'stage','skip','cfg')]for stg,lab in [('fit','BVI拟合'),('dev','BVI开发'),('check','CTC诊断')]for s,role in [(1,'明确Skip'),(0,'其余')]])
 put('此处为 g4 全部可用记录中低原始概率半区的梯度与曲率之比，按事件池化。CTC 列只用于验证方向，不能回流成参数。Skip 的缩放在各列为正，其余状态跨配置方向不稳定。这里没有把先验的 3/8 宣称为所有样本的最优系数。')
 mc=idx(get('lift_stats'),'base','kind','sample','cfg')
 table('原始567上的校准 LB主加追加 RA主加追加 LB七片 RA四片C',[[nm,*[f(mc[old,k,w,c]['change'],6)for w,c in [('both','LB'),('both','RA'),('LB7','LB'),('RAC','RA')]]]for k,nm in [('flat','两类都用1/8'),('both','两类都用3/8'),('lift','Skip用3/8其余1/8'),('skip','只开Skip的3/8')]])
 put('表中以第一档斜率标记，第二档全部减半。单位为相对旧版额外节省的百分点。D3-M 在完整两窗中作用于 22.66% / 24.14% 的合并索引事件，真的改变概率行约 17.87% / 17.79%。主窗与追加窗共 11/16、15/16 点改善。扩展到 LB 七片、RA 四片 C 分别为 16/28、14/16 点。C++ 和 Python 对 8 个底座、4 种假设和 64 个记录共 2,048 个费用对照独立计算，覆盖数和行变化数一致，累计费用最大差异小于 0.00000001 bit。')
 put('### 6.6　可以手工复算的例子')
 put(r'''
取 BQMall 的 LB 起点 64、QP22，第一个 g4 事件。原始行为 172，真值 0。局部编号 3 的原始六位地址为 49，从零开始的第 3 位为 0，所以 `q7<=1` 为假，Skip 已明确。567 原分为 −104。在本例 \(j=1,v=-64\)，于是
\[
 \Delta d=\lfloor(-192+8)/16\rfloor=-12,\quad d'=-116 .
\]
档位从 22 降至 19，最终行从 72 变为 64。真值为 0 的名义费用由 0.220281 降到 0.194256 bit。本次事件节省 0.026025 bit。若在相同预测下真值反过来，费用就会上升。当前真值不参与判断。`steps.csv` 保留该事件各读者的地址、读数及运行和。
''')
 put('## 7　成本和实现边界')
 table('模型 联合项 线性票 载荷B 局部总B 降幅% 峰值判断 峰值主读 峰值累加',[[name(n),v['branches'],v['linear'],f(v['payload'],2),v['size'],f(v['drop'],2),v['tests_max'],v['reads_max'],v['add_max']]for n in [old,'C4_four','U5_6-T3',p0,b,a,'F2_6-auto','J2_6-safe',m0]for v in [size[n,'pair']]])
 put('占用采用同一数值接口实打包，六个语法组各有长度、组号、标志与段描述。局部问题用九位字段编号和十五位阈值或复合谓词表示，另列每项的条件连线、投影基、符号、响应、门控倍率、起始值和对齐。没有必需的 4,649 张投影表，它们只用于离线选择。二值响应按解析票实现，实际保留的数值位已计入。解析特例用四字节的规则标记。公共概率映射只在全模型计一次。D2 和本轮的控制格式略有差别，不能把 D2 的 22,235 B 直接作为本轮布局分母。')
 table('模型 条件判断 主响应读 含控制读 累加项 异或 位计数 校准乘法 可变移位',[[name(n),*[show([cost[n,'pair',c]for c in ['LB','RA']],k,2)for k in ['tests','reads','with_control','add','xor','pop','multiply','variable_shift']]]for n in [old,'C4_four','U5_6-T3',p0,b,a,'F2_6-auto','J2_6-safe',m0]])
 put('每个数对为每次命中两方向的 LB / RA 逻辑平均次数。主响应按一个多值槽一次计数，常驻系数的单票单列并计入累加。含控制读另按一个活跃参数对一次计费，G 型实验还存在串行地址。表内移位是校准用可变移位，基础尺度移位、限幅、符号选择、输入布线、门控及最终行映射的代价需另计。D3-M 的算术路径只在合并索引的规定条件上有额外成本。')
 put('就两项而言，X14 在同批样本的标量解释下需约 226.96 / 202.00 个贡献项和 359.86 / 318.17 次二输入异或。Y11 需 12.33 / 10.99 次响应读取、17.87 / 15.80 个累加项和 4.47 / 3.83 次异或。D3-F 的关键取舍是少用异或和累加，并提高保留率，主响应读仍高于 Y11。X14 的位并行实现可减少标量工作量，需要另计数据重排。这些数字均不代表编译器实际指令。')
 table('模型 全部联合项 全布局B 全布局降幅% 条件降幅% 含控制读降幅% 全部每bin读',[[name(n),v[0]['all_terms'],v[0]['all_bytes'],f(v[0]['all_drop'],3),*[show(v,k,3)for k in ['drop_tests','drop_reads','new_reads']]]for n in [old,p0,b,a,'F2_6-auto','J2_6-safe',m0]for v in [[whole[n,c] for c in ['LB','RA']]]])
 put('完整 567 的两项覆盖率按全部常规事件数计为 23.55% / 21.32%。其余 234 项原样计入，全布局另计 97 对 16 位整数共 388 B。全布局比较不含外部字段生产代码、缓存、特征生命周期、原有运动及参考信息访问、传输带宽和指令空间。这些成本不会因缩小局部表示自动消失。D3-F 的主查询峰值仍为 26，和原值相同。整体平均读减约 4%～5% 不能推算成整机解码时间同幅下降。')
 put(r'''
## 8　结论与可证伪的下一步

**本轮得到的最有价值的规律是原始概率、Skip 与合并索引证据强度之间具有可以简化的条件关系。** 原有每项只作加法贡献，对相同证据的不同置信度没有显式的形成准则。联合变量使有效作用从修改一长串布尔乘积，转变为改变一条有符号证据的尺度。D3-M 的幅度虽小，输入因果性、精度、作用条件和效果均可直接检验。

对 N07，不能照搬合并索引结论。D3-F 的主要剩余损失之一是 g19。同一组中混有不同的预测工具，预先对它们共享同一缩放压力过大。最值得补充的证据是保留现有条件的同时，确定具体语法子类型及当前概率状态的可信度。先在能同时看见这些字段的独立内容上验证条件斜率的符号一致性，若符号不稳定就不保留该方向。N02 的 g5 仍有明显损失，应单独核验其多种高级合并路径的证据是否具有不同作用方向。

工程优先级建议先独立验证 D3-M 的低成本触发，再检查 D3-F 省下的读取是否足够支付布线和可变移位。D3-P 留作性能参考。如果独立样本上增益消失，或硬件关键路径主要由未改的特征提取决定，当前证据不足以推荐按标准工具推进。暂不启动上述验证。

## 9　材料与交接

离线包中的 `python3 -B recheck.py` 可重新计算汇总、紧凑参数、全地址等价、概率公式和算例。工作簿共 16 页。`scorecard.csv` 含 140 个数值读法。`sizes.csv` 为采用本轮格式的 127 个实例在三个范围的资源量。其余为前期参照或反例。原始轨迹、视频和参考码流不随包重复分发。

**脚本交接单，仅离线复核。** 轮次 SIR-D3，文档分支 `codex/atg-e10-mixed`。参考 Current 和主对照 567 复用既有记录，参照 X14、Y11，方法表见 `scorecard.csv`，主要候选为 D3-F、D3-P、D3-B、D3-M。输入配置 LB_HIGH 32 帧、RA_HIGH 33 帧，QP22/27/32/37，既有 64 点内按可用性分组。无新增编解码宏，无新视频程序，无采集、编码或服务器任务。顺序为输入指纹、数学读出、门控与紧凑表示、费用及工作簿复算。验收只检查离线材料及失败点标记。
''')
 write(release/'SIR-D3.md',''.join(body))
if __name__=='__main__':build()
