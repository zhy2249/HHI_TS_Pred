from details import *
fd=d/'results/atg_e10_mixed/n1';base=d/'atg_e10_mixed'
def safe(target,content):
 if target.exists() and target.read_text()!=content:raise RuntimeError(target)
 put(target,content)
def add(p,needle,insert):
 path=d/p;t=path.read_text()
 if insert not in t:
  z=t.index(needle);put(path,t[:z]+insert+'\n\n'+t[z:])
def report():
 assert clocks
 h=['分支或组合','LB 独立','RA 独立','LB 解码','RA 解码','LB 胜点','RA 胜点','固定 B']
 ar=['# N1-R2　基于 BVI-DVC 的编码树划分分支研究',
 '2026-12-26　[方法与公式](n1_method.md) · [数据与运行记录](../results/atg_e10_mixed/n1/README.md) · [此前 M1 三组拆分](ma1_cross.md)',
 '## 结论',
 'BVI-DVC 单独训练，在相同的两片短窗上，LB 全部五项联合节码 0.5979%，RA 四个基础分支联合节码 0.2944%。五项联合在 RA 节码 0.2902%。LB 单项最强为参考纹理与运动 V，RA 单项最强为空间结构 S。此前 M1 J3-Add 的划分任务 A1 在同窗仍然领先。新模型为分支分析原型。',
 '## 独立结果及代表性组合',
 '独立列为该行整个范围直接对 Current 的 6∶1∶1 BD-rate。胜点按单点码率下降计，每配置 8 点。时间比 100% 为 Current。固定 B 为单模型部署所需节点、97 个整数比值及 4 个索引，不含代码、基础 CABAC 和采集状态。',
 mdtable(h,[[labels[i],*show(i),*times(i),*[cell(c,i,'wins')for c in cfs],nfields(i)]for i in methods+[3,12,11,15,31,32]]),
 'S、P、R、V、J 以外保留公共对照 B。所有版本都可读取上下文 ID 和原概率分桶。J 独立使用时只把一致性字段和公共输入交给预测模型，实际仍需 S、R、V 的观测。其独立收益不会再累计到前三项来源上。',
 '## 在其他来源已知后是否值得添加',
 mdtable(['分支','配置','单开','最后加入','16 个背景中位','均值节码数','两片同向数'],[[a,c,pct(u),pct(w),pct(v),k,n]for a,c,u,w,v,b,e,k,n in extra_rows()]),
 '每项的 16 种背景都包含空集。同片多次比较，计数不代表独立显著性。最后加入时 S、R 或 V 的直接字段虽然关闭，J 仍可能用到同一类底层观测。下表进一步区分去掉输入列与真正取消访问的差别。',
 mdtable(['候选','参考','LB 增量','RA 增量','LB 解码比','RA 解码比'],[[name(i),name(j),*[pct(result(c,t,i,j))for c in cfs],*[rfmt(rel(c,i,j))for c in cfs]]for i,j,t in [(3,1,'conditional'),(12,4,'conditional'),(15,3,'conditional'),(15,12,'conditional'),(15,7,'conditional'),(15,11,'conditional'),(31,15,'last_in'),(31,11,'conditional')]]),
 'SPRV 对 SPV 测量新增参考结构标签路线，SPRV 对 SPR 测量新增参考像素及运动路线。跨组合时间同时包含模型变化。时间比接近 100% 时，不能把小幅波动认定为加速。N1.5 单开虽有收益，但加入已有的 S、P、R、V 之后，LB 再省 0.0090%，RA 增码 0.0043%。它更适合作为小容量模型的结构候选。未证明它在当前预算下稳定增益。',
 '## 重点取舍',
 '无需新增时域访问时，SP 为直接对照。若像素与运动信息可用且不希望维护额外结构图，SPV 的折中值得复核。它在 RA 上相对完整五项的损失较小。SPRV 与 SPRVJ 都应保留作跨内容验证。未比较的新增组合不从分支收益相加推算。',
 '## 训练来源与泛化',
 mdtable(['版本','配置','片名','编码点','累计帧','去重位置','事件','实际拟合'],[[q[k]for k in ('cohort','cfg','titles','cases','frames','unique_positions','events','sampled')]for q in tab('training')]),
 'R2 从 137 条已有 BVI-DVC 码流重新采集划分事件，3,110 帧均通过逐帧哈希。使用 29 个源，按片名和输入帧号计 804 个位置。训练样本增加约 10.9%。R1 为换训练集前的冻结版本，含 Johnny 其他时间位置。R2 没有沿用 R1 参数。',
 mdtable(['模型','配置','R1 对 Current','R2 对 Current','R2 直接对 R1','BQMall 变化','Johnny 变化'],[[name(i),c,pct(basefit(c,i)['bd_611_pct']),pct(mainrate(c,i)),*[pct(tr(c,i)[k])for k in ('bd_611_pct','BQMall','Johnny')]]for i in methods+[3,12,11,15,31] for c in cfs]),
 'R2 全开相对 R1 全开的节码幅度约保留 LB 86%、RA 81%。训练集覆盖扩大后，旧片名上的提升没有同步扩大。输入位深、训练来源、分辨率、每点抽样密度和 QP 结构也改变。当前数据不能证明过拟合是差异的唯一原因。两条测试片此前反复用于项目研究，应另用未参与选择的片名复核。训练侧和测试侧编码程序 SHA-256 不同，已核验配置、训练回执、视频和码流。两版的码率都在同一组测试输入上计算。',
 '## 与原三组仅开启划分的直接比较',
 mdtable(['参考','LB 对 Current','RA 对 Current','R2 五项对该版 LB','R2 五项对该版 RA'],[[g,*[pct(next(t['bd_611_pct']for t in rows(d/'results/atg_e10_mixed/ma1/bundles.csv')if t['cfg']==c and t['run']==g))for c in cfs],*[pct(a0[c,'MA1','bvi31',g]['bd_611_pct'])for c in cfs]]for g in ['G1_A1','G2_A1','G3_A1']]),
 '三组比较的参考范围均为 0～24 号上下文。原组 3 完整模型的 2% 级收益还覆盖其他语法，不能与 N1 的划分收益作直接替代。模型机制和训练集都有变化。',
 '## 四类划分事件的局部区间费用下降',
 mdtable(['分支','配置','是否划分','四叉选择','水平或垂直','二分或三分'],[[name(i),c,*[pct(s0[c,str(i),k]['local_reduction_pct'])for k in ['SplitFlag','SplitQtFlag','SplitHvFlag','Split12Flag']]]for i in methods+[15,31]for c in cfs]),
 '本表正值表示局部费用下降。全模型节省的四类局部费用中，是否划分贡献约 64% 和 77%。RA 的二分或三分几乎没有改善。该结果提示可按实际任务重新分配树深和预测预算，尚未验证减少计算后能保留的收益。',
 '## 解码时间与资源',
 mdtable(['模型','配置','时间比','四轮最低','四轮最高','最慢点','时间比','对回退','对宏0'],[[alias(i),c,*[rfmt(ratio(c,i,h))for h in ['ratio','min_round','max_round']],clockrefs[c,str(i)]['worst'],*[rfmt(ratio(c,i,h))for h in ['worst_pct','vs_fallback','vs_off']]]for i in [-2,-1,*methods,3,11,15,31]for c in cfs]),
 'BQMall 与 Johnny 等权计算 BD-rate。解码按相同配置 8 个点的 CPU 秒数合计取比。每点固定一核，候选 4 轮，每轮穿插 3 次原始 Current，反序成对。分子为候选各点 4 次中位数之和，分母为原始 Current 各点 12 次中位数之和。最高与最低为按轮配对的总比。原生解码打开哈希校验，不落重建。两种回退独立列出，未采用公共优化抵扣。实测每个解码进程峰值不超过 331,032 KiB，6 个物理核各 1 路。短窗小差别受布局、系统和处理器频率影响。',
 'Current 单次 CPU 时间相对本点中位数的 P10～P90 范围为 '+'，'.join(q['cfg']+' '+rfmt(float(q['P10']))+'～'+rfmt(float(q['P90']))for q in tab('jitter'))+'。该区间用来展示单次测量波动，不是显著性检验。'.replace('，不是显著性检验','，不能当作显著性检验'),
 mdtable(['模型','每划分 bin 判断 LB','RA','每常规 bin 判断 LB','RA','观察最大','每划分 bin 叶读取 LB','RA'],[[name(i),*[fmtqr(r0[c,str(i)][k])for k in ['tests_per_N1','tests_per_any']for c in cfs],max(int(r0[c,str(i)]['max_tests'])for c in cfs),*[fmtqr(r0[c,str(i)]['leaves_per_N1'])for c in cfs]]for i in methods+[3,11,15,31]]),
 '运行时使用固定三字节节点。单模型四个索引 32 B、映射 388 B，实验二进制全部模型的逻辑表为 59,016×3＋132×8＋388＝178,492 B。每个活动节点输入 128 个字节加两枚 32 位标志，另有临时局部变量。R 或 J 还需要每图每 4×4 亮度支持一个字节，按 832×480、1280×720 的可见尺寸分别为 24,960 B 和 57,600 B，按实际分配的参考图及对齐面积计。V 的 16 个采样点及四处运动场带来额外带宽。最多 16 条独立树路径，每棵最多 5 个内部判断。无额外跨 bin 更新，原 CABAC 状态、算术区间及合法分支依赖仍在。未做硬件综合、分片并行和分辨率切换合规验证。',
 '## 验证状态',
 '整段 16 条 Current 逐字节复原。BVI 模型 32×16 个点全部完成整数逆解与普通解码逐帧 MD5，R1 的 32×16 点按离线结果登记。两处各 13 种版本另查 10 位全重建哈希。N1-R2 默认 31 与宏 0 各做原生编码的 RaceHorsesC 中心裁剪 QP37，128×128，LB 5 帧、RA 41 帧。默认模型复现离线整条码流，宏 0 复现原始 Current，RA 另核验 CRA 重入后 9 帧。分析器通过 LB 裁剪。R1/R2 互拒与宏 0 拒读 R2 均通过。全工程默认目标构建成功。测试版只在打包之前校正了控制宏旁的版本注释。未测试正式全帧、全部片名或在所有掩码下逐一原生复编码。']
 return '\n\n'.join(ar)+'\n'
def publish():
 assert clocks
 fd.mkdir(parents=True,exist_ok=True)
 keys=['bvi_sources','bvi_verified','traces','banks','training','bvi_points','prior_points','summary','curves','qp','qp_mean','transfer','range','marginal','marginal_curves','contribution','clock_summary','clock_points','rounds','jitter','symbols','resources','recon','reject','bvi_native','off_native','programs']
 for k in keys:safe(fd/(k+'.csv'),(tables/(k+'.csv')).read_text())
 safe(fd/'catalog.csv',(meta/'catalog.csv').read_text())
 safe(base/'n1_method.md',(root/'N1-method.md').read_text())
 safe(base/'n1_results.md',report())
 mini=mdtable(['模型','配置','Y','U','V','6∶1∶1','解码时间比'],[[name(i),c,*[pct(cell(c,i,k))for k in led.BD],rfmt(ratio(c,i))]for i in full_order for c in cfs])
 links=' · '.join(f'[{k}]({k}.csv)'for k in ['catalog',*keys])
 summary='2026-12-26　BQMall 和 Johnny。LB_HIGH 32 帧，RA_HIGH 33 帧，QP22/27/32/37，片名等权。每模型 16 点。原始重训练 Current。BVI-DVC 拟合 R2 的 32 个模型为固定路径整数重放及原生解码，历史拟合 R1 为整数重放。无补点，无正式全帧。'
 safe(fd/'README.md','# N1-R2　数值与复核入口\n\n'+summary+'\n\n[方法](../../../atg_e10_mixed/n1_method.md) · [报告](../../../atg_e10_mixed/n1_results.md) · [MA1 参考点](../ma1/points.csv)\n\n'+links+'\n\nbvi 后接 R2 模式，prior 后接 R1 模式。0 为 Current，32 为公共条件。S、P、R、V、J 依次对应 1、2、4、8、16。R1 的 prior_points.csv 仅作训练迁移对照。候选与参考在同一窗口共用 Y、U、V PSNR。qp 中 delta_pct 为单点实际码率变化，分量 BD-rate 只替换相应 QP。symbols 中正值为该符号局部区间费用节省，和整体 BD-rate 符号不同。marginal 按当前组合直接比较，contribution 中 mean_order_pp 是顺序平均分摊百分点。\n\n'+mini+'\n')
 add('README.md','- 2026-12-26 · [MA1 三组同范围','- 2026-12-26 · [N1-R2 BVI-DVC 划分实验](atg_e10_mixed/n1_results.md) · [方法](atg_e10_mixed/n1_method.md) · [核验明细](results/atg_e10_mixed/n1/README.md)')
 add('atg_e10_mixed/README.md','2026-12-26 · [三组同范围','2026-12-26 · [N1 五分支与 31 种组合](n1_results.md) · [方法](n1_method.md)')
 add('results/README.md','- [MA1 三组同范围','- [N1-R2 BVI-DVC 划分实验](atg_e10_mixed/n1/README.md)')
 add('results/atg_e10_mixed/README.md','2026-12-26 · [三组同范围','2026-12-26 · [N1 划分建模独立与联合收益](n1/README.md)')
 add('TS_Predictor_Experiment_Log.md','## 2026-12-26 · MA1 三组同','## 2026-12-26 · N1-R2 分支独立训练及计时\n\n[方法](atg_e10_mixed/n1_method.md) · [分析](atg_e10_mixed/n1_results.md) · [数值](results/atg_e10_mixed/n1/README.md)。用 137 条 BVI-DVC 存量码流拟合，训练片名与短窗分离。主版本 R2 不继承历史对照 R1 的权值。重新拟合全部 31 个组合加公共对照，分别核算独立收益、条件增量和时间，区分显式时空特征与底层访问。')
 add('TS_Predictor_Results_Ledger.md','## 2026-12-26 · MA1 三组同','## 2026-12-26 · N1-R2 划分信息分支\n\n'+summary+'\n\n[全部组合分量](results/atg_e10_mixed/n1/README.md) · [逐片](results/atg_e10_mixed/n1/curves.csv) · [逐点](results/atg_e10_mixed/n1/bvi_points.csv) · [QP 替换](results/atg_e10_mixed/n1/qp.csv) · [计时](results/atg_e10_mixed/n1/clock_points.csv)\n\n'+'\n'.join(mini.splitlines()[:2]+[z for z in mini.splitlines()[2:]if z.split('|')[1].strip()in [name(i)for i in methods+[3,11,15,31]]]))
if __name__=='__main__':publish()
