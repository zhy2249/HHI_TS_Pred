from cells import *
counts=[]
def new(n,t,d,h,a,w,k=2,height=23):
 counts.append(len(a));sheet(n,t,d,h,a,w,k,height)
def raw(n,t,d,which,spec,l=2):
 if not (tables/(which+'.csv')).exists():return
 cols=[s.split('/')for s in spec.split()]
 def get(q,k):
  v=q[k[0]]
  if v in (None,''):return None
  if len(k)==3:return v
  if k[3]=='n':return int(v) if v.lstrip('-').isdigit()else float(v)
  return effect(v) if k[3]=='%'else pct(v)
 ar=[[get(q,k)for k in cols]for q in read(which)]
 new(n,t,d,[s[1]for s in cols],ar,[int(s[2])for s in cols],l)
names=[620,120,121,123,127,220,221,223,227,327,427,527,201,202,204,203,207,217,237,247]
a=[]
for i in names:
 m=desc[i]
 a.append([i,(m['method'],11 if i in (221,227)else 0),*[effect(bd(c,i)) for c in cfgs],*[clock(clk(c,i))for c in cfgs],*[effect(bd(c,i,i-mask(i)))if mask(i) and (i-mask(i)) in modes else '—'for c in cfgs],int(m['fixed_B']),int(m['units']),m['sps']])
new('重点模式','分组比较与建议','先看 221。F 邻块残差与频域覆盖，H 跨语法历史，A CABAC 内部状态。620 为原 L63。负数为节码。总 BD 对 Current，新增 BD 对本行相同位宽及基础信息的无新增项版本。',['模式','SF 版本','LB 总 BD','RA 总 BD','LB 解码','RA 解码','LB 新增 BD','RA 新增 BD','模型 B','SF 表或树','SPS'],a,[12,25,15,15,15,15,17,17,14,12,14])
def view(n,t,d,filename,spec,l=2):
 raw(n,t,d,filename,spec,l)
c='cfg/配置/10 ';m='mode/模式/10 ';v='method/模型/23 ';s='seq/片名/14 qp/QP/10/n ';r='candidate/目标/23 reference/参考/23 ';b='bd_y_pct/Y/15/% bd_u_pct/U/15/% bd_v_pct/V/15/% bd_611_pct/加权/16/% '
view('完整消融','100 个候选 × 2 个配置','LB_HIGH 32 帧，RA_HIGH 33 帧。B 仅两项基础输入，N 增加旧五类。ALL 启用原三头。后缀 B 为本背景空集。对旧版依次比较 610、620、630、640。','display',c+m+v+'background/背景/13 extra/新增/12 bd/加权/15/% Y/Y/15/% U/U/15/% V/V/15/% BQMall/BQMall/16/% Johnny/Johnny/16/% on_background/对空集/16/% on_previous/对旧版/16/% vs_G3/对组3划分/16/% wins/节码点/11/n time/解码/15/t peak/最慢点/15/t fixed_B/模型B/14/n')
view('逐项增量','四种已有输入背景','指定目标和参考重新积分。vs_prior 是时间比，分摊一列是本步按 Shapley 权重加权的百分点贡献。','increment_time'if live else'increments',c+'architecture/位宽/13 background/背景/13 add/加入/11 before/已有/12 ref/参考号/11 mode/目标号/11 increment/直接增量/17/% wins/节码点/11/n attribution_pp/分摊pp/21/n'+(' vs_prior/时间比/16/t cost_change_pp/时间差pp/18/n cpu_delta/CPU差秒/18/n'if live else''))
view('边际归因','先加、最后加与全排列分摊','solo 为该背景加此项相对 Current。first 和 last 是直接增量。分摊仅用于分解相对 Current 的加权 BD 变化。','effects',c+'architecture/位宽/13 background/背景/13 add/加入/11 solo/对Current/17/% first/先加/15/% last/最后加/15/% shapley_pp/分摊pp/19/n improve/改善背景数/13/n wins/节码点/11/n best/最佳/15/% worst/最差/15/%')
view('两项交互','两项同用时的增量','交互 = 联合 − 单项一 − 单项二 + 空集，单位百分点。另列有第二项时加第一项以及相反顺序的直接曲线变化。','pairs',c+'architecture/位宽/14 background/背景/14 pair/组合/13 interaction_pp/交互pp/24/n first_after_second/后加首项/20/% second_after_first/后加次项/20/%')
view('位宽配对','等字节、等地址、等权重','equal 对齐 1,672 B 表内容。22×4 对齐前 22 地址，44×4 只匹配 1,408 B 权重。全部百分数按直接指定的参考重新积分。','widths',c+'background/背景/12 extra/新增/12 mode8/八位号/11 mode4/四位号/11 bd8/八位/15/% bd4/四位/15/% equal/四位对八位/18/% wins/节码点/11/n loss_at_22/同地址差/18/% extra_tables/38对22/16/% raw_equal/等权值差/16/% from38to44/44对38/16/% vs8_BQMall/BQMall/16/% vs8_Johnny/Johnny/16/% time8/八位时间/16/t time4/四位时间/16/t time_ratio/时间比/16/t')
view('位宽统计','成对结果','equal 等总存储，loss_at_22 固定 22 地址，extra_tables 同位宽增加 16 表，raw_equal 等权值，from38to44 再增 6 表。配对共享测试样本。','width_summary',c+'background/背景/13 contrast/对照类型/22 count/配对数/12/n wins/节码数/11/n draws/持平/11/n median/中位差/15/% mean/平均差/15/% low/最优/16/% high/最差/16/%')
view('解码统计','同机同点固定 CPU，交替执行','各点 CPU 秒数先取中位数，再加总。负编号 −1 回退，−2 宏0，−3 单模型八位，−4 单模型四位。Current 每点 28 次，分布在四轮。','timing',c+m+v+'rounds/轮数/10/n cpu/总秒/16/n ref/基准秒/16/n ratio/对Current/16/t vs_off/对宏0/15/t vs_fallback/对回退/15/t low/轮间低/15/t high/轮间高/15/t peak/最慢/15/t worst/最慢点/33 kib/峰值KiB/16/n BQMall/BQMall/16/t Johnny/Johnny/16/t Q22/Q22/15/t Q27/Q27/15/t Q32/Q32/15/t Q37/Q37/15/t')
view('逐点时间','固定核解码明细','每个样本与同一点参考的 CPU 中位时间比较。R1～4 用当轮参考的中位时间，空白表示该模式未安排第 3、4 轮。','clock_points',c+m+v+s+'core/核号/10/n cpu/中位秒/16/n ref/参考秒/16/n ratio/时间比/15/t R1/R1/14/t R2/R2/14/t R3/R3/14/t R4/R4/14/t kib/峰值KiB/15/n')
view('相邻校正','间插基线交叉核对','每次运行相对相邻前后两次参考均值计算，再按逐点中位与基准秒数加权。','nearby',c+v+'main_pct/主统计/19/t nearby_pct/相邻校正/19/t difference_pp/差异pp/23/n',1)
view('全部比较','直接重新指定参考的 2,610 对结果','分量 BD 各自积分再按 6∶1∶1 加权。每配置两片等权，8 个点。header_free 只扣实验标识位，供敏感度分析。','summary',c+r+b+'BQMall/BQMall/16/% Johnny/Johnny/16/% wins/节码点/11/n worst/最差码率/16/% header_free/不计标识/16/% kind/比较类别/24')
view('逐序列曲线','5,220 条直接四点曲线','实验与参考重建相同。每条用四个实际计费点计算，均未补点。','curves',c+r+'title/片名/14 '+b+'measured_points/实测/12/n imputed_points/补点/12/n wins/节码点/12/n status/状态/15')
view('逐点码量','Current 与 100 个模式的 1,616 个点','原始整数码流含实验身份，去哈希。PSNR 来自逐帧重建相同的 Current。','points',c+m+v+s+'start/起点/12/n frames/帧数/12/n bits/实际bit/16/n ref_bits/参考bit/16/n signal_bits/身份bit/13/n delta_pct/码率变化/16/% rate_kbps/kbps/19/n anchor_kbps/参考kbps/19/n y/Y/14/n u/U/14/n v/V/14/n')
view('历史对照','原 ER1 的可比点','R0_G3_N1 只启用第三组中 N1 语法族。未直接引用原三组整套的收益。','history',c+v+s+'bits/实际bit/16/n signal_bits/身份bit/13/n rate_kbps/kbps/18/n y/Y/14/n u/U/14/n v/V/14/n')
view('逐QP替换','单点替换敏感度，共 20,880 行','直接变化为该点相对指定参考的实际码率差。其余分量仅把该 QP 换入参考四点曲线，不能用这列替代四点 BD-rate。','qp',c+r+'title/片名/15 qp/QP/10/n delta_pct/直接变化/16/% '+b+'status/状态/15')
view('逐QP均值','两片在每个 QP 的等权均值','直接变化为实际单点码率变化。Y/U/V 和加权列为单点替换曲线的平均变化。','qp_mean',c+r+'qp/QP/10/n delta_pct/直接变化/16/% '+b)
view('资源','模型有效存储及输入访问','tag_map、pixels、motion 为标签、参考亮度及运动依赖。history 和 edge 分别为跨语法历史及两条接触边上的频域统计。','models',m+v+'sps/SPS/13 precision/精度/10/n units/表或树/11/n fields/SF字段/12/n SF_weights_B/SF表权值B/17/n SF_model_B/SF完整B/15/n fixed_B/总模型B/16/n tag_map/标签/10/n pixels/亮度/10/n motion/运动/10/n history/历史/10/n edge/邻边/10/n')
view('计算','只统计 SplitFlag 评分','按全部常规位摊销的值只包含 SF 查表或树。树的读取数为最终叶值数，判断计所有访问的内部节点。未计入字段提取与最终映射。','resources',c+m+v+'sf/SF次数/14/n all_reg/常规位/16/n sf_share_pct/SF占比/15/t checks_per_sf/平均条件/18/n reads_per_sf/平均读/13/n peak_checks/最大判断/14/n checks_per_reg/每常规位条件/18/n reads_per_reg/每常规位读/17/n history_updates/历史更新/15/n edge_events/邻边事件/15/n')
view('查表字段','完全相同的字段阈值可复用判断','F、H、A 各列列出冻结表实际选用的字段编号。此处的去重只描述逻辑，不扣减计时。','sf_distinct',m+'model/模型/25 checks/条件数/13/n distinct/不同条件/14/n redundant/重复/12/n F_columns/F字段/45 H_columns/H字段/45 A_columns/A字段/45')
view('分头费用','四类划分位的局部区间费用','正节省量表示局部区间费用减少。不能直接替代实际码率。','stages',c+m+'target/决策/15 regular/次数/13/n active/激活/13/n changed/概率变更/14/n reference_cost/原费用/19/n cost/新费用/19/n saving/节省bit/19/n delta_pct/局部变化/16/% checks/判断/17/n score_reads/得分读/18/n')
view('纹理覆盖','按 V 可用性分区','temporal 表示全输入原轨迹可获取 V，local 表示该处不可得。按同一历史切分各版本。','zones',c+m+v+'part/区域/15 bins/次数/14/n coverage_pct/区域占比/16/t ref/原费用/19/n saved/节省bit/19/n saved_per_bin/每位节省/18/n local_pct/局部变化/16/%')
view('开发筛选','BVI-DVC 开发样本的加权平均预测节省','各位宽为离散概率映射的估计损失变化，正数为节省，单位 bit 每 SF。高容量版为早停时连续概率预测口径。','selection','train_background/背景/13 extra/新增/12 fit/拟合/14/n dev/开发/14/n rounds/轮次/11/n keys/阈值池/12/n best_gain/高容量/20/n Q8/八位/20/n Q4fix/同地址/20/n Q4/等预算/20/n Q4w/同权重/20/n')
view('样本','拟合与验证边界','fit 和 dev 合为 train，同片名不跨组。test 使用两片旧短窗。frames 含重复时间位置，total 为全部 N1，kept 为保留的 SF。','data',c+'role/用途/13 contents/片源/12/n streams/点数/12/n frames/累计帧/14/n total/全部N1/16/n split/全部SF/16/n kept/保留SF/16/n ref_available/可用V/15/n history/有历史/15/n residual/有邻边/15/n')
view('配对时间','对照双方只取共同轮次','左侧为全轮次。共同轮次列只保留双方都有的 2 或 4 轮，先取各点中位再合计。较快点和较快轮仅统计分子小于分母的次数。','paired_cpu',c+m+'ref/参考号/11 '+v+'reference/参考/23 all_rounds/全部轮次/16/t matched/共同轮数/14/n ratio/共同轮次/16/t low/最快轮/16/t high/最慢轮/16/t faster_rounds/较快轮/11/n faster_points/较快点/11/n best/最快点/16/t worst/最慢点/16/t')
save()
assert len(set(x[0]for x in sheets))==len(sheets)
with ZipFile(F)as f:
 assert f.testzip()is None
 for i,cnt in enumerate(counts,1):
  assert f.read(f'xl/worksheets/sheet{i}.xml').count(b'<row r=')==cnt+3
print('checked',sum(counts),'records')
