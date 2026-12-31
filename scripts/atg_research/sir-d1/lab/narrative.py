from means import *
def number(x,d=5):
 return '—'if x==''else f'{float(x):.{d}f}'.replace('-','−')
def percent(x,d=5):return number(x,d)+'%' if x!='' else'—'
def grid(h,ls):
 a=h.split();ls=list(ls);assert all(len(y)==len(a)for y in ls)
 return '\n'.join('| '+' | '.join(map(str,x))+' |'for x in [a,['---']+['---:']*(len(a)-1),*ls])
def performance():
 s=idx(get('main'),'scope','cfg')
 w=lambda t:t['scope']in ('LB7','RAC')
 tags=[('主窗 LB','main','LB'),('主窗 RA','main','RA'),('LB 四片 C','LBC','LB'),('LB 三片 E','LBE','LB'),('LB 七片','LB7','LB'),('RA 四片 C','RAC','RA'),('剔除主片 LB','outside','LB'),('剔除主片 RA','outside','RA')]
 a=[]
 for label,n,c in tags:
  r=s[n,c];a.append([label,*[percent(r[j])for j in ['gain508','gain567','567_sig','without_sig']],f"{r['better']}/{r['points']}",f"{r['seqs_better']}/{r['seqs']}"])
 mtx=[]
 for q0 in get('perseq'):
  if w(q0):mtx.append([q0['cfg'],q0['seq'],*[percent(q0[k])for k in ['gain508','gain567','567_sig']],q0['better']+'/'+q0['points']])
 freq=[[q0['cfg'],q0['qp'],q0['points'],percent(q0['gain567']),percent(q0['567_sig'])]for q0 in get('perqp')if w(q0)]
 packet=idx(get('packing'),'method');r=idx(get('replacement'),'scope','cfg','method')
 aggregate=[]
 for n in ['off','replace','front','C0','D0','L1','L2','L4','D1','D2','D4','D4y','D4r','full','fullr','keep14']:
  left=r['LB7','LB',n];right=r['RAC','RA',n]
  a0=packet.get((n,),{})
  aggregate.append([n,a0.get('records',0),a0.get('net_B',-480),*[percent(y['gain567'])for y in [left,right]],*[number(y['net'],3)for y in [left,right]]])
 prices=idx(get('packed_check'),'model','scope','cfg')
 b=[]
 for n,d in [('D4','D4'),('D4-P','pairFilter'),('D4-Y','pairAll')]:
  eq=[prices[d,h,j]for h,j in [('LB7','LB'),('RAC','RA')]]
  b.append([n,*[percent(q0['gain567'])for q0 in eq],*[percent(100*float(q0['select']),3)for q0 in eq],*[q0['winseq']+'/'+q0['seqs']for q0 in eq]])
 isolation=[[r['scope'],r['cfg'],r['seqs'],r['points'],*[percent(r[k])for k in ('gain567','other','adv_lo','adv_hi')]]for r in get('separation')]
 p=idx(get('values'),'version','section','scope','cfg')
 split=[]
 for g in [f'N{i:02d}'for i in range(1,10)]+['N09.5']:
  pair=[p['567',g,w,c] for w,c in [('LB7','LB'),('RAC','RA')]]
  split.append([g,*[percent(y[t])for t in ['parent_vs_raw','hist_vs_raw','naive','quarter']for y in pair]])
 f=idx(get('unified'),'model','scope','cfg')
 ms=[]
 for mm in ['all','unshared','common','sig38','sig12','preSig','known','fixed','low','smallPre','tinyPre']:
  u=[f[mm,w,c]for w,c in [('LB7','LB'),('RAC','RA')]]
  ms.append([mm,u[0]['slots'],u[0]['records'],*[percent(x['seq567'])for x in u],*[(number(x['low567'])+'～'+number(x['high567']))if x['amb567']!='0'else number(x['gain567'])for x in u]])
 fB=idx(get('bvi'),'role','cfg','version','reader','policy')
 test=[]
 for label,g,m0 in [('预测模式·原强度','2','full12'),('预测模式·四分之一','2','all'),('预测模式·D4-P','2','D4'),('预测模式·较宽','2','full'),('LFNST·原强度','3','full12'),('LFNST·四分之一','3','all'),('LFNST·小字典','3','smallPre')]:
  u=[fB['bvi_check',cfg,'567',g,m0]for cfg in ['LB','RA']]
  test.append([label,*[number(k['per_million'],2)for k in u],*[k['better']+'/'+k['seqs']for k in u]])
 return f'''## 八　收益能保留到什么程度

### 8.1　在同一批事件上计价

按每条已记录的常规位和原语法真值，若估计行为 r，令 \(p=(r+1/2)/512\)。真值为 1 时对应概率为 p，为 0 时取 1−p。对工作点 k 的两个模型 A、B，用

\\[
G_k(A\\to B)=\\frac{{100}}{{R_k^{{\\rm Current}}}}\\sum_i \\log_2\\frac{{p_B(y_i)}}{{p_A(y_i)}}
\\]

度量名义节省。分母沿用同一 Current 片段的计费量。一个工作点内不同事件互斥、原状态按真值更新，因此可以按目标事件分解上式。分项名义量可加，真实 BD-rate 不可按此相加。按 QP 等权、同片不同位置先平均、再对片等权。按常规事件数统计读取成本，避免把高 QP 与低 QP 的调用密度混淆。

64 个既有短窗包括 LB 36 点和 RA 28 点，共 2,076 帧次。保留重训练 Current 原始概率行。LB_HIGH 连续 32 帧，RA_HIGH 连续 33 帧，QP22、27、32、37。主窗 BQMall 和 Johnny 的 LB 起点均 64，RA 分别为 256、64。扩展 LB 四片 C、三片 E 和 RA 四片 C 每片取一个位置。剔除主片后，两个配置各剩五个内容，RA 含两片 D。各集合有重叠，不能将各行样本量相加。完整位置及指纹见 cases、inputs。

### 8.2　先确认简单叠加在哪些任务上失效

下表的增量在已有 567 输出行上直接评估，强度一致，便于比较各个方向。最后一行是 N09 的子集。

{grid('任务 567对原LB 567对原RA 旧表对原LB 旧表对原RA 全追加LB 全追加RA 四分之一LB 四分之一RA',split)}

N01、N02、N05 的历史修正和原有改进冲突较大。N07 在 LB 与 RA 的方向也不一致。在旧表已经有较好独立效果的情况下，调整作用对象或修正强度仍然必要。

### 8.3　一次映射和二次映射的差别

{grid('策略 槽位 逻辑记录 二次LB 二次RA 一次LB（%） 一次RA（%）',ms)}

all 为两强度全字典，unshared 与 common 为第四节的分配对照。sig38 仅对显著性作用且受 38 位预算约束，sig12 只看最近两个位置，preSig 在 sig38 上消除最新真值依赖。known 只向预测模式、末位置、显著性和 LFNST 加入历史项。fixed 从 common 取这四族，low 又限制候选总量。smallPre 和 tinyPre 在两种不同预算上合并最新真值。smallPre 有 579 项，在两组 44 点上均节省，但见下节的 BVI 反例。表中不同的删减可能改变同一历史标签对多个任务的可用性。

### 8.4　替换和共享分开计费

下表在 567 上使用一次映射。除 off 外，均在 N06.3 和 N08.5 替换原附加概率修正。off 只关闭，replace 直接换成 E4.1，front 同时把首龄真值平均。C0、D0 分别最多再考虑 48、160 个预测模式和末位置单元。L 只补显著性，D 同时考虑两种额外读者。数字 1、2、4 表示显著性允许的历史深度。y 表示保留紧邻真值，r 表示放宽共同位宽限制。full 放开 160 项上限，keep14 还恢复 LFNST 的附加历史试探。这里的 full 只指这条轻量路线。净读表为每个全流常规位的增减，未把新增控制计为零开销。

{grid('模型 记录 净B LB7 RAC LB净读 RA净读',aggregate)}

{grid('结果选择 LB7 RAC LB真值敏感占比 RA真值敏感占比 LB改善片 RA改善片',b)}

D4-P 的预测与 D4 只在滤波与控制任务上不同，那里采用与 D4y 一致的两种结果。D4-Y 与 D4y 的数学输出相同，但将结果放在同一条记录中。最新真值改动会改变附加项的事件占比是确定的静态分支敏感性，尚未测量 CPU 或硬件关键路径。D4-P 是观察各模块结果后选出的工程候选。D4 和 D4-Y 是必要对照。

### 8.5　主要候选 D4-P

{grid('样本 对508 对567 其中N09.5 其余合计 改善点 改善片',a)}

相对 567，N09.5 在 LB7、RAC 分别占新增名义节省的 78.68% 和 73.62%。其余贡献分布见 main.csv。若只看其余任务，即使多个任务复用同一标签，仍未显示很高的额外编码空间。

{grid('配置 序列 对508 对567 其中N09.5 改善点',mtx)}

{grid('配置 QP 点数 对567 其中N09.5',freq)}

64 点中 62 点名义节码。两个回退均在 LB RaceHorsesC 起点 32，QP32 与 37 分别为 −0.00042% 和 −0.00195%。RA 的 BQSquare 位置，显著性之外的任务合计抵消约 0.00657 个百分点，不能只报有利样本。逐 QP 值是该工作点名义价格，不是一点 BD 或替代曲线。

## 九　哪些证据可以外推

### 9.1　旧 E4.1 的片源与时间重叠

原 E4.1 以 13 个 C/E 点拟合，另 11 点参与筛选。当前 508 和 567 主要使用 BVI-DVC 训练，但追加旧权值会重新带入早期内容。尤其 RA BasketballDrill 192、PartyScene 96 与旧 LB 拟合区间重叠，切换配置不等于内容独立。

{grid('排除规则 配置 片数 点数 D4-P 其中非显著性 大字典低 大字典高',isolation)}

all_positions 含当前配置的全部位置。no_fit_overlap 排除任一 QP 与原拟合窗口时间重叠的段，no_fit_content 排除原拟合片名，no_fit_or_screen_overlap 同时排除原开发时段。other_content 还排除所有原筛选片名，只余 RA BlowingBubbles 和 BQSquare。fit_overlap 单列与拟合时段重叠的段。大字典低、高为较强先验的延迟自适应一次映射包络。

排除原拟合片名后，D4-P 的估计降低至 0.02251% 和 0.02833%。进一步排除原开发片名后仅 RA 两片可比，得到 0.02108%，非显著性任务合计 −0.00423%。这些片源此前也做过观察。后者显示资源复用的机制可行，附加节码的跨内容证据仍不足。

### 9.2　BVI-DVC 独立来源的局部反例

读取原先按任务抽取的 29 源 137 条记录。23 源参与旧地址拟合，6 源用于当时的开发选择。使用当时尚未用 29 源重新拟合的开发权值，按每点各任务原事件数除以保留数校正抽样。开发集 LB 19 条、RA 16 条。能准确读取两级历史标签的是原 Q06 与 Q14 两族，故仅分析它们，较老两级贡献归零。不能把分层采样行按文件顺序当成连续编码历史。没有据此验证 N09.5 或 D4-P 全部路径。

下表按每百万本族事件的名义节省 bit 计，正值有利。按片源统计跨 QP 合计节码的片名数。宿主为 567 对应的开发阶段非负倍率模型。

{grid('两级投影 LB每百万 RA每百万 LB改善片 RA改善片',test)}

较宽为 full，LFNST 小字典为 smallPre。LFNST 出现明显反向，不能从短窗的改善推断共享方向在所有内容、所有深度有效。该局部诊断影响了后续分支选择，不能再当作最终独立验收。D4-P 的预测模式只获很小的总体增益。新的高优先级证据是无历史重叠的连续显著性记录，当前材料不足以给出这部分的独立 BVI 全链结论。

## 十　建议与可复核性

- **保留现行完整模型作为基线。** 若优先研究价值，保留全历史方向、37 任务两统计量的延迟自适应。它展示了约 0.07%～0.09% 的增量机会，但表成本和反馈仍高。若优先研究低依赖实现，先保留 D4-P、D4 和显著性单支 preSig，三者可区分双答案、共同历史以及新增预测任务各自的作用。
- 若目标严格限制固定存储，D4-P 尚不满足与宿主等存储。优先减少目标目录与描述符读口，之后再比较压缩权值。新表把大多数历史判断集中到统一规则，原宿主仍在。没有证明可以用一个小型历史引擎完全代替原 354 张表，也没有证明 0.20% 的额外实际 BD-rate。
- 如后续另行决定进行工程验证，优先在没有看过的新片源上冻结新版历史字典和作用域，先做开关一致性、重建核验，再以同核交替计时检查是否值得保留。对参考图管理、WPP、Tile、跨切片边界需要单列。此轮不安排这些测试。

### 本轮分析交接

编号 SIR-D1，目录 sir-d1。原技术登记为 NJ3-Q2，历史资料版本对应 6402ca9、e07d3f1、de126d7 和 a50b8ec。使用 Current 原始概率、508、567 三组固定记录，参数、地址、码流身份原样保留。对应表名、起点和计费量可在数据包中定位。读取概率和费用的数学代码只接受原有事件表与冻结参数，不提供码流生成、视频读写或服务器入口。请勿把模型标签 D4 等当作实际宏号。

证据分为静态全枚举、已记录事件的精确整数行比较、未知中间值包络、实值混合诊断和局部 BVI 名义费用五类。实值与整数路径分别汇总。未测的实际编解码复杂度和 BD-rate 留空。报告、工作簿及复核材料独立交付。
'''
def make():
 write(release/'SIR-D1.md','\n\n'.join((lab/f'part{n}.md').read_text().strip()for n in [1,2,3])+'\n\n'+performance())
if __name__=='__main__':make()
