from query import *
def draft():
 doc=['# N1-V3　划分分支独立收益、联合收益与实现成本',
 '2026-12-27　[方法与交接](n1v3_method.md) · [结果总表](../results/atg_e10_mixed/n1v3/README.md) · [上一轮 N1](n1_results.md) · [ER1](er1_results.md)',
 '## 主要判断',
 '建议保留三种边界。希望避免新增时域依赖时，取查表 SP。允许参考像素和运动信息、但不想维护额外参考结构标签时，优先取查表 SPV。若接受标签图，优先对照查表 SPRV，并保留五项全开作为 RA 对照。不同配置共用同一套模型和判定规则。',
 '独立最强分支随配置变化。LB 以参考纹理和运动 V 为主，RA 以空间几何 S 为主。无论 H 或 L，两个分支的十种组合中都是 SV 最好。再加入 P 时，两个配置均能进一步节码。J 单开的评分较强，但输入已经包含 S、R、V 的派生量，将 J 加在四个基础分支上结果不稳定。',
 '两片为 BQMall、Johnny，每片 QP 22、27、32、37，LB_HIGH 32 帧，RA_HIGH 33 帧。Y、U、V 按 6∶1∶1 加权后两片等权。负 BD-rate 有利，解码时间的 100% 为独立重训练 Current。主结果来自固定编码路径整数重放和普通解码，无补点。每架构 31 个非空子集全部在同一条件下单独拟合，两种架构的 992 个非空候选码率点均比 Current 低。另有 32 个公共条件对照点。',
 md(['版本','宏值','LB BD','RA BD','LB 解码','RA 解码','独立模型 B','额外参考'],[[k,bank[k]['mode'],*both(k),*times(k),amount(bank[k]['fixed_B']),depname(m)]for v in variants for m in [3,9,11,15,31]for k in [e(v,m)]]),
 '本表只列对应单组合的评分数据、地址信息、阶段索引及映射。参考图缓存、代码与动态数据单列。H 只作为较高模型容量下的对照。L 每张表有六个地址条件、64 个有符号 8 位权值，表与表之间不传递分数。',
 '## 1　单项、条件增量及复杂度',
 '单开相对 Current。对 B 是相对本架构只使用原始行和上下文的模型。最后加入是全开直接对去掉该项后重新训练的四项。改善数表示全部 16 种背景中直接 BD-rate 为负的次数，空集取 Current。背景之间并非独立样本。最后一列为单开解码比。']
 for v,t in [('H','高容量'),('L','加性查表')]:
  ar=[]
  for c in cfgs:
   for b in bits:
    k=e(v,b);q=eff[c,k]
    ar.append([c,q['branch']+' '+q['task'],*[pct(q[z])for z in ['independent','vs_common','last','median']],q['positive']+'/16',f"{float(q['shapley_pp']):+.4f}",tshow(clock(c,k))])
  doc+=['### '+v+'　'+t,md(['配置','分支','单开','相对 B','最后加入','增量中位','改善数','分摊 pp','单开时间'],ar)]
 doc+=['单项贡献不能相加。以 L 的 J 为例，LB 单开 −0.3895%，在 SPRV 背景上加入后为 +0.0147%，8 点均回退。RA 单开 −0.1493%，最后加入后为 −0.0068%，6/8 点改善。J 的高单开收益反映了它能浓缩时空输入，并不意味着它在已有输入后还能新增同等收益。',
 '## 2　组合与依赖',
 '每个新增分支都按两条实际四点曲线直接积分，保留率只比较节码幅度。下表的箭头左侧为参考，右侧为候选。',
 md(['直接增量','H LB','H RA','L LB','L RA','L 胜点 LB','L 胜点 RA'],[[name(a)+' → '+name(b),*[x for v in variants for x in both(e(v,b),e(v,a))],*[summ[c,e('L',b),e('L',a)]['wins']+'/8'for c in cfgs]]for a,b in [(1,3),(1,9),(8,9),(9,11),(3,7),(3,11),(7,15),(11,15),(13,29),(15,31),(11,31),(3,31)]]),
 '### S 和 V 是优先评估的两项',
 'L 的 LB 单开 V 节码 0.4658%，RA 单开 S 节码 0.1938%。在 V 基础上加入 S，L 的 LB 和 RA 分别再省 0.1122%、0.1749%。在 S 基础上加入 V，分别再省 0.3885%、0.1344%。两种加入方向都在各自 16 个配置码率点上改善。S 和 V 分别提供当前边界的几何证据和参考位置的纹理、运动证据。',
 '### 将 P 加到 SV 上可以提升三分支表现',
 '加入 P 后，L 的 LB、RA 直接增量为 −0.0541%、−0.0170%。SPV 在 L 的两个配置都取得三分支最高节码率。该组合不读写参考结构标签，但保留参考样本及运动场依赖。按对 Current 的节码幅度，SPV 为 L 全开的 LB 95.9%、RA 94.2%。H 的 LB 三分支中 SRV 略优于 SPV，代价是仍需结构图。',
 '### R 需要额外标签存储，J 是否保留取决于背景',
 'L 从 SPV 加入 R 得到 SPRV，LB 再节码 0.0418%，RA 再节码 0.0145%。LB 的 BQMall 约 −0.0758%，Johnny 约 −0.0078%，说明内容影响明显。RA 两片分别约 −0.0143%、−0.0147%。加入 J 后 L 的 LB 转为回退，RA 还有小幅改善。H 的方向又有所不同。J 由 S、R、V 派生，增量含有限表达能力和重新分配容量的作用。',
 '保留 J 时的“去 R”仍要读取标签图。真正可取消该图的比较是 SPRV 对 SPV，以及 SPRVJ 对 SPV。标签图每幅 BQMall 24,960 B、Johnny 57,600 B，具体总量还取决于同时驻留图数和对齐。无法据此声称省下同等比例的软件时间。',
 '## 3　为什么 LB 和 RA 表现不同',
 '以下只计该分支可用的 N1 常规位。局部每次节省和费用变化用当时整数算术区间评估，不替代整流 BD-rate。'.replace('整流','整条码流的')]
 av=ix(read('cost_available'),'cfg','method')
 doc+=[md(['配置','分支','可用位数','全部划分位','覆盖率','H 节省 bit/次','L 节省 bit/次','L 局部变化'],[[c,name(m),amount(q['available']),amount(q['bins']),tshow(q['coverage_pct']),*[f"{float(av[c,e(v,m)]['bits_per_hit']):.5f}"for v in variants],pct(q['rate_delta_pct'],3)]for c in cfgs for m in bits for q in [av[c,e('L',m)]]]),
 'V 在 LB 的可用比例约为 75.81%，RA 约为 46.23%。L 在可用位置每次约节省 0.05675 和 0.04271 bit。S 在 RA 几乎全覆盖，可用位置的单位节码还略高于 LB。两种现象共同影响相对排序。不能把整体差异全部归给 GOP，窗口中帧内和高层时域内容的比例、块尺寸与可用参考分布也在变化。',
 '对可用参考的分组还提供[条件对照](../results/atg_e10_mixed/n1v3/temporal_delta.csv)。V 不能采集时，加入 V 后仍可能有小幅正负变化，因为每种组合会重新训练，且之前多个事件的整数区间可能已经变化。不能将这部分差异解释为使用了不可用的参考图。',
 '## 4　与原始模型和此前结果比较',
 md(['N1 参考','参考 LB','参考 RA','H 全开对其 LB','H 全开对其 RA','L 全开对其 LB','L 全开对其 RA'],[[k,*both(k),*both('H_SPRVJ',k),*both('L_SPRVJ',k)] for k in ['old_SPRVJ','R0_G2_N1','R0_G3_N1','R1_G3_N1','R2_N1','NT_N1','R3_N1']]),
 'old 是前轮 N1-R2。对前轮全开，H 在 LB、RA 直接再省 0.1767%、0.1006%，L 再省 0.0607%、0.0762%。五项 H 在 LB 接近原组 3 对应范围，RA 仍有少量差距。两配置都未超过 ER1 开放模型 R2。模型使用的信息集合不同，本轮没有扩展到跨语法历史等额外信息。全部均直接比较相同的划分语法，不能视作叠加到旧组的额外收益。',
 '### 将高容量版本改为查表架构',
 md(['组合','L 对 H　LB','L 对 H　RA','节码保留 LB','节码保留 RA','H 固定 B','L 固定 B'],[[name(m),*both(e('L',m),e('H',m)),*[f"{100*value(c,'L',m)/value(c,'H',m):.2f}%"for c in cfgs],*[amount(bank[e(v,m)]['fixed_B'])for v in variants]] for m in bits+[3,9,11,15,31]]),
 '五项全开的 H 与 L 使用相同输入边界，后者保留前者节码幅度约 85.1% 和 93.8%。L 重新学习条件组合和权值，改变了概率和算术码流，并非逐事件等价压缩。原树规模不是理论上界。',
 '## 5　分量、片名和 QP',
 md(['配置','版本','BQMall','Johnny','Y','U','V','6∶1∶1','胜点'],[[c,k,*[pct(bd(c,k,field=j))for j in ['BQMall','Johnny','bd_y_pct','bd_u_pct','bd_v_pct','bd_611_pct']],summ[c,k,'Current']['wins']+'/8']for c in cfgs for k in ['H_SPRVJ','L_SP','L_SV','L_SPV','L_SPRV','L_SPRVJ']]),
 '下表每列为对应 QP 与原始点的真实码率变化。逐个 QP 替换后积分另见[单点诊断](../results/atg_e10_mixed/n1v3/qp.csv)。']
 pts=ix(read('points'),'cfg','method','seq','qp')
 doc+=[md(['配置','版本','片名','22','27','32','37'],[[c,k,s,*[pct(pts[c,k,s,str(q)]['delta_pct'])for q in (22,27,32,37)]]for c in cfgs for k in ['H_SPRVJ','L_SPV','L_SPRV','L_SPRVJ']for s in ['BQMall','Johnny']]),
 '## 6　成本集中在什么地方',
 '原始上、左空间采样每条边至多四个位置，同一个邻块可以复用。R 在主参考图读取五个结构标签。V 采样 16 个主参考位置及梯度近邻，读取四个象限的运动信息，第二参考可用时形成同位与校准差。只在需要实际传输划分位时启动采集。同一节点的多个标签复用采集结果。J 的额外计算包括尺度、覆盖、方向和纹理运动的一致程度。',
 md(['配置','模型','每目标判断','每目标读值','最大判断','每常规位判断','每常规位读值'],[[c,k,*[f"{float(dep[c,k][z]):.2f}"for z in ('test_target','read_target','peak_checks','test_regular','read_regular')]]for c in cfgs for k in ['H_SPRVJ','L_S','L_P','L_R','L_V','L_J','L_SP','L_SV','L_SPV','L_SPRV','L_SPRVJ']]),
 '分母为所测范围的全部 N1 位，含不可用时的原行回退。H 读值指叶分，L 指评分查表。逻辑判断不包括采集、状态门控、通用 CABAC 和最终概率映射。五项全开时，H 有 340 棵树，单次最多读 128 个叶，最长单树路径 27。L 有 68 张表，单次最多 21 次查表、126 个地址条件。每条表地址和评分互相独立，仍保留树内、语法调度和 CABAC 原有的串行约束。没有 RTL 吞吐实测。',
 'L 全开按单组合部署是 68×76＋4×8＋388＝5,588 B。L 的 SPV 因重新分配表预算而使用 70 张表、5,740 B，额外 152 B，但无需标签图。独立编译后 43、63 的权值分别为 4,480 与 4,352 B，另有 388 B 映射和写入指令的阈值。研究版内含所有候选。具体程序体积和只读布局见[编译信息](../results/atg_e10_mixed/n1v3/size.csv)。',
 '划分标志和四叉选择贡献了 SPV 局部节码的 LB 86.5%、RA 90.5%。这里仅涉及局部区间费用，没有直接测到只对这两个标签进行预测时的完整码率收益。具体见[四类事件](../results/atg_e10_mixed/n1v3/symbols.csv)。']
 if live:
  near=ix(read('nearby'),'cfg','method')
  doc+=['## 7　解码计时、敏感性和最慢点',
  md(['配置','程序','主比','邻近校正','对宏 0','轮最低','轮最高','最慢输入','最慢比'],[[c,k,tshow(clock(c,k)),tshow(near[c,k]['nearby_pct']),*[tshow(clock(c,k,j)) for j in ('vs_off','low','high')],tm[c,k]['worst'],tshow(clock(c,k,'peak'))]for c in cfgs for k in ['off','fallback','H_SPRVJ','L_SP','L_SV','L_SPV','L_SPRV','L_SPRVJ','Slim43','Slim63']]),
  '主比使用独立重训练 Current，每个候选按同一输入的非预热 CPU 秒数中位数求和取比。各轮使用当轮参考，总比可以不落在轮间范围内。off 为宏 0，fallback 为研究版读原流，Slim43 和 Slim63 为同身份独立查表版。估计同一公式在不同程序布局下的变化时不能把公共开销抵销。轻微低于 100% 不作为加速结论。',
  f'单独部署的 SPV（43）时间比为 LB {tshow(clock("LB","Slim43"))}、RA {tshow(clock("RA","Slim43"))}，改用邻近参考校正则为 {tshow(near["LB","Slim43"]["nearby_pct"])}、{tshow(near["RA","Slim43"]["nearby_pct"])}。相同输入下单独部署全开查表（63）时间比为 {tshow(clock("LB","Slim63"))}、{tshow(clock("RA","Slim63"))}。这些独立构建以相同模式的码流为输入。不能从小幅计时变化推出节省了某类参考带宽，或在其他平台会有相同的加速。',
  f'高容量全开版的时间比为 LB {tshow(clock("LB","H_SPRVJ"))}、RA {tshow(clock("RA","H_SPRVJ"))}。同一架构内单独开启 R 或 V 与开启组合时，实际生效的划分位数量、每阶段预测容量、采集共享均发生变化。单项开销不能直接相加。',
  '全部峰值与时间明细见[计时表](../results/atg_e10_mixed/n1v3/timing.csv)与[邻近参考复核](../results/atg_e10_mixed/n1v3/nearby.csv)。']
 doc+=['## 8　验证范围和限制',
 '主结果采用 BQMall 和 Johnny 研发窗口，LB 32 帧，RA 33 帧，各四个 QP。64 个候选的 1,024 个码流点均逐帧核验。额外覆盖独立程序和原始程序共 42 份完整 10 位重建摘要抽查。插入标识、字节对齐及防竞争均计费。128×128 RaceHorsesC 在 LB 5 帧、RA 41 帧的原生复编码检查宏 0、研究版 31 及 63，映射和重建均与对应重放一致，RA 还检查 CRA 重入。独立 43 和 63 另验 LB 复编码和 RA 解码。多轮主计时未用原生裁剪片段。',
 '两片曾用于以往研究，严格区分本轮训练隔离与完全未知内容。没有正式全帧或服务器批量试验，不能据此认定在整个 C/E、其他分辨率或并行调度条件下同样有效。继续验证时建议分开看无时域 SP、免结构图 SPV、保留结构图 SPRV 三种依赖，特别关注参考样本带宽、WPP/Tile 下参考就绪时刻和最慢 QP。']
 put(report/'results.md','\n\n'.join(doc)+'\n')
def depname(m):
 z=needs(m)
 return '结构图＋像素＋运动'if z&12==12 else'像素＋运动'if z&8 else'结构图'if z&4 else'无'
if __name__=='__main__':draft()
