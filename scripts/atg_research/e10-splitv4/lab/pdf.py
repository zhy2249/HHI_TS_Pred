from layout import *
def main(ids,labels=None,high=(),h=22):
 table(['模式','输入或方案','LB 码率','RA 码率','LB 时间','RA 时间','模型 B'],[[str(i),labels[a] if labels else prof(i),*both(i),*times(i),amount(desc[i]['fixed_B'])] for a,i in enumerate(ids)],[43,119,74,74,65,65,58],'llrrrrr',9.4,h,high)
def inc(seq,hi=(),h=22):
 def rel(i,j):return [tr(100*clk(c,i)/clk(c,j))for c in cfgs] if live else ['—','—']
 table(['候选 / 参考','LB 增量','RA 增量','节码点 LB / RA','LB 时间比','RA 时间比'],[[f'{i} / {j}',*both(i,j),'  /  '.join(str(wins(c,i,j))+'/8'for c in cfgs),*rel(i,j)]for i,j in seq],[96,78,78,108,76,76],'lrrcrr',9.2,h,hi)
def cover():
 page('研究结论','哪些信息改善了 SplitFlag 预测？','BVI-DVC 独立训练    /    BQMall 与 Johnny 等权    /    6∶1∶1 BD-rate    /    2026.12.27','01   结论依据    ·    display、summary、timing    ·    负数为节码，时间以重训练 Current 为 100%')
 call('优先保留 F。两种配置都能从邻块残差和频率跨度获益。','用 38 张四位表预测是否划分，保留 N1 的其他三个预测头。加入 F 后，相对同预算空集，LB 和 RA 均多省约 0.0301%。相对上一轮 L63，16 个单点全部节码。')
 head('完整 N1 的主要候选')
 main([620,120,121,127,220,221,223,227,327,427,527],['原 L63','八位基准','八位 F','八位 FHA','四位基准','四位 F','四位 FH','四位 FHA','四位同地址','四位同权值预算','树模型 FHA'],(5,7),21)
 note('F 为邻块残差与频域覆盖，H 为跨语法历史，A 为 CABAC 内部状态。Q4/Q8 只表示 SplitFlag 的权值位宽。模型 B 按单个版本计入全部头、索引、阈值、权值和概率映射。')
 head('如何取舍')
 bodytext('221 的收益在两片和两种配置中都比较稳定。223 在 RA 更好。227 在两配置的同预算查表中给出更好的 LB 结果，但相对 221，RA 多用 0.0019%。不按配置切换模型。')
 bodytext('527 用高容量树替换 SplitFlag，码率已略优于原组 3 的相同语法族。它的存储和逐位工作量都显著更高，适合验证仍未提取的统计信息。')
 note('以旧 Current 固定决策做真实整数重放，再由原生解码器复核。LB_HIGH 32 帧，RA_HIGH 33 帧，QP 22、27、32、37。均为研发短窗，未开展正式全帧。')
def source():
 page('单独贡献','只改是否划分，F 与 H 各自有效','只给基础上下文、原概率行和所选新增输入。其他划分位保持 Current。','02   独立收益    ·    B 背景    ·    display、effects、increments')
 head('相对 Current 的整流 BD-rate 与实测解码时间')
 main([*range(100,108),*range(200,208)],[f'{g} · '+(name(m)if m else '空集')for g in ('Q8','Q4')for m in range(8)],(3,11),19)
 head('为什么还要保留空集')
 bodytext('空集也会为当前上下文和概率基点学习一项校准，并承担版本标识。它控制输入之外的训练和标记开销。以四位为例，A 相对空集在 LB、RA 仍增码，因此无法把它的表现仅归因于标识。')
 call('低成本分支筛选先看 FH，再看 A 的背景。','四位 FH 的独立节码为 LB 0.1142%、RA 0.1010%。再加 A，LB 略差，RA 只多省约 0.0003%。在原有五类输入都存在时，结论会变化。')
 note('空集和子集都重新拟合。只评价实际显式发送的 SplitFlag，不改变编码搜索。四位每表共享尺度，字段选择不受原组三字典限制。')
def joint():
 page('联合与消融','原有输入会改变新增信息的价值','N 为仅改 SplitFlag 且提供 V3 的五项输入。ALL 再启用冻结的四叉、方向和二分三分预测。','03   联合与增量    ·    直接重新积分    ·    每配置共 8 个原始 QP 点')
 head('四位模型，保持相同的 SF 预算')
 table(['新增','N · LB','N · RA','ALL · LB','ALL · RA','增量 LB','增量 RA'],[[name(i)if i else '空集',*both(210+i),*both(220+i),*(both(220+i,220) if i else ['—','—'])]for i in range(8)],[50,77,77,77,77,77,77],'lrrrrrr',9.4,22,(1,7))
 note('最后两列是对 220 重算的 BD-rate。N 不包含其他头带来的码率变化，N 与 ALL 中相同子集共用 SF 模型。S、P、R、V、J 分别描述空间、路径、参考结构、参考纹理与运动、时空一致性。')
 head('指定参考后的直接变化')
 inc([(221,220),(223,221),(227,223),(227,221),(227,220),(221,620),(227,620)],(0,6),21)
 call('F 在四种加入背景中都改善了两种配置。','四位完整 N1 中，H 加入 F 在 LB 增码、RA 节码。A 加到 FH 时方向正好相反。不同背景重新分配了有限表位，不能把单项节码直接相加。')
 note('“节码点”统计码量严格下降的序列和 QP 组合。每一对 BD-rate 均重新指定参考曲线。时间比按相同分子和分母直接相除。')
def effects():
 page('增量归因','把每一项放到四种不同背景中','四种背景分别为空集、另外两项各自单用和另外两项联用。分摊按全部六种加入顺序平均。','04   条件效应    ·    effects、zones、banks    ·    pp 为百分点，bit 为区间费用差')
 head('完整 N1 下的新增收益')
 table(['配置','宽度','项','从空集加入','最后加入','改善背景','节码点','分摊 pp'],[[t['cfg'],t['architecture'],t['add'],pct(t['first']),pct(t['last']),t['improve']+'/4',t['wins']+'/32',f"{float(t['shapley_pp']):+.4f}".replace('-','−')]for t in read('effects')if t['background']=='ALL'and t['architecture']in ('Q8','Q4')],[46,47,33,85,85,72,66,68],'llcrrccr',9.2,19,(0,3,6,9))
 note('最后加入等于全开对去掉该项的直接比较。分摊只分解相对 Current 的 BD-rate 百分点变化。四种背景共享相同片源，32 个点并非独立样本。')
 head('F 的新增价值主要来自不能用参考纹理的区域')
 z=ix(read('zones'),'cfg','mode','part')
 def one(c,p):
  cur=z[c,'220',p]
  return [c,'有 V'if p=='temporal'else '无 V',amount(cur['bins']),tr(cur['coverage_pct']),*[f"{float(z[c,str(i),p]['saved'])-float(cur['saved']):+.1f}".replace('-','−')for i in (221,223,227)]]
 table(['配置','区域','SF 次数','占比','F / bit','FH / bit','FHA / bit'],[one(c,p)for c in cfgs for p in ('temporal','local')],[50,60,97,81,76,76,76],'llrrrrr',9.5,22,(1,3))
 bodytext('以 220 为参考，正数为局部区间费用减少。RA 的参考纹理不可用比例更高。仅加入 F 让这部分减少约 816 bit，同时有参考纹理的部分增加约 222 bit。')
 note('V 可用性从共同的原始轨迹读取。分区值受先前算术区间状态影响，不能当作独立启用一个区域的码流收益。')
def widths():
 page('位宽与预算','省下的空间能否弥补四位量化损失？','固定新信息为 FHA，其他 47 张表完全相同。22 表八位与 38 表四位的 SF 参数均为 1,680 B。','05   位宽    ·    widths、width_summary、sf_distinct    ·    判断为每个 SF 的查表条件数')
 head('四种容量口径')
 table(['模式','表数 × 位宽','权值 B','SF 合计 B','全模型 B','判断','独立判断'],[[str(i),desc[i]['units']+' × '+desc[i]['precision'],*[amount(desc[i][k])for k in ('SF_weights_B','SF_model_B','fixed_B')],str(int(desc[i]['units'])*6),ix(read('sf_distinct'),'mode')[str(i),]['distinct']]for i in [127,327,227,427]],[55,93,68,79,87,57,79],'lcrrrrr',9.5,24,(0,2))
 bodytext('每张表有六个字段号和六个阈值，占 12 B。八位另需 64 B 权值，四位需 32 B。22 × 76 和 38 × 44 均为 1,672 B。加上 8 B 表头后精确相等。只对齐权值会多用 264 B。')
 head('同一特征组合的直接重算')
 inc([(327,127),(227,327),(227,127),(427,127),(427,227),(221,121),(223,123)],(2,),22)
 head('跨背景配对核验')
 table(['配置','同地址 Q4 胜','等存储 Q4 胜','ALL 等存储','等存储中位差'],[[c,*[t['wins']+'/'+t['count']for t in [next(r for r in read('width_summary')if(r['cfg'],r['background'],r['contrast'])==(c,b,k))for b,k in [('all','loss_at_22'),('all','equal'),('ALL','equal')]]],pct(next(r['median']for r in read('width_summary')if(r['cfg'],r['background'],r['contrast'])==(c,'all','equal')),5)]for c in cfgs],[56,113,117,100,115],'lcccr',9.5,22)
 call('四位方案的优势来自更高的表容量。','同地址的 22 张表压到四位并回拟会轻微退化。多加 16 张表后，完整 N1 的全部八种输入组合在两配置中都节码。代价是更多判断、读取及解包。')
def references():
 page('外部对照','与原组 3 的差距缩小了多少？','只对照原 J3-Add 的划分语法族 R0_G3_N1。其他语法族保持 Current。','06   历史参照    ·    history、curves、qp_mean    ·    相同窗口，未混合不同配置')
 head('每个版本相对原组 3 划分族直接积分')
 table(['版本','LB 对组 3','RA 对组 3','LB 对 Current','RA 对 Current'],[[str(i)+'  '+prof(i),*both(i,'R0_G3_N1'),*both(i)]for i in [620,121,127,221,223,227,427,520,527]],[140,86,86,100,100],'lrrrr',9.45,21,(5,8))
 note('组 3 划分族对 Current 的 LB、RA 分别为 −0.7761% 和 −0.4085%。正数为落后。树版 527 的 157 棵树只用在 SF，另外三头仍是 V3 原表。')
 head('减少参考信息的代价')
 main([640,247,630,237,227],['旧版 SP','SP + FHA','旧版 SPV','SPV + FHA','ALL + FHA'],(1,),21)
 bodytext('SP 加 FHA 无新增参考访问。SPV 免参考结构标签图，仍访问参考亮度和运动。ALL 继承参考结构图，每 4×4 亮度格一个字节。单模型固定存储不含这些随分辨率变化的开销。')
 call('高容量仍有空间，RA 查表结果更接近原组 3。','223 在 RA 只落后约 0.0006%，在 LB 仍落后约 0.0825%。527 两配置均领先，但需约 160 KiB，且每个 SF 平均有 1,170 多次条件判断。')
def runtime():
 page('解码复杂度','实测同核 CPU 时间与模型开销','每个点先取进程 CPU 时间中位数，再按配置将八点合计求比。低于 100% 的短窗值也如实保留。','07   原生计时    ·    timing、clock_points、nearby    ·    预热不进统计')
 head('对独立重训练 Current 的时间比例')
 def rr(i):
  def t(c):
   if not live:return ['—']*3
   return [tr(clk(c,i)),f"{clk(c,i,'low'):.1f}–{clk(c,i,'high'):.1f}",tr(clk(c,i,'peak'))]
  return [prof(i)if i<0 else str(i),str(4 if i<0 or important(i)else 2),*t('LB'),*t('RA')]
 ids=[-2,-1,620,121,127,220,221,223,227,327,427,527,-3,-4]
 table(['模式','轮','LB','轮间 %','最慢点','RA','轮间 %','最慢点'],[rr(i)for i in ids],[62,28,64,82,65,64,82,65],'lcrrrrrr',9.2,20,(6,8,12,13))
 note('off 是宏 0 重编，fallback 是通用版读 Current。Slim8 和 Slim4 为 127 和 227 的单模型构建。每点 Current 测 28 次。跨轮中位之和与分轮求比采用不同次序，主统计可在轮间范围外。')
 head('冻结权值还能怎样简化')
 bodytext('227 的 228 次判断中有 116 个不同的字段和阈值组合。F 只用了左边和两边最大频带、两边归一化平均跨度取大、残差覆盖率之和四个量。A 只用了更新前慢状态的高位。')
 bodytext('H 只比较上一常规位的上下文编号与当前编号的差。缺失按 0，历史编号截到 38，即可用 6 位保存所需信息。该等价条件已在全部上下文取值中穷举。通用代码仍维护四条历史，表内时间没有扣减理论节省。')
 note('单模型四位对八位的时间比为 LB 100.03%、RA 100.87%。通用程序中排序会变。没有观察到稳定的四位速度优势。')
def audit():
 page('证据与边界','从拟合到逐帧验证','资料包括逐点工作簿、离线查询页、通用源码、两份单模型源码和可复算归档。','08   追溯    ·    data、fix、audit、native、recon、reject    ·    详细算法和复算入口见配套文档')
 head('BVI-DVC 按片源隔离，C/E 只用于评价')
 table(['用途','片源','编码点','累计帧','全部 SF','保留 SF'],[[{'fit':'初始拟合','dev':'开发筛选','train':'最终重估','test':'评价短窗'}[r['role']],*[amount(r[q])for q in ['contents','streams','frames','split','kept']]]for r in read('data')if r['cfg']=='all'],[103,53,72,73,100,101],'lrrrrr',10,24,(2,))
 note('3,110 帧包含跨 QP 和配置重复，约 804 个片名与时间位置组合。前两行之和为最终重估。每个模型共享 LB 和 RA 权值。评价片已在前期研究中观察，不能视作从未见过的测试。')
 head('四位全开与原 L63 的两片结果')
 table(['配置','模式','Y','U','V','6∶1∶1','BQMall','Johnny'],[[c,str(i),*[pct(row(c,i)[q])for q in ('bd_y_pct','bd_u_pct','bd_v_pct','bd_611_pct','BQMall','Johnny')]]for c in cfgs for i in [620,221,227]],[40,39,69,69,69,74,76,72],'llrrrrrr',9.0,20,(2,5))
 bodytext('16 个 Current 点字节一致。100 个候选各 16 点，逐条核对整数重放、原生解码与三分量逐帧哈希。另有 56 份完整 10 位文件比对、10 次裁剪窗原生复编码和 7 项身份拒绝检查。')
 bodytext('首轮小样本发现部分四叉位先于 SplitFlag，导致采集遗漏 F。已改为在真实 SF 处读取，重新采集 153 条输入，重训含 F 版本并重做核验。旧试制标识作废。')
 call('适用范围','BQMall、Johnny 的 LB 取第 64 帧起 32 帧，RA 分别从 256、64 起 33 帧。Johnny RA 为补充窗。没有做正式全帧编码、额外片源的效果验证或硬件综合。')
for fn in [cover,source,joint,effects,widths,references,runtime,audit]:fn()
pdf()
