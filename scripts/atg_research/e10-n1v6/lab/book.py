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
c='cfg/配置/10 ';m='mode/编号/10 ';k='method/版本/17 ';s='seq/片名/21 qp/QP/10/n ';r='candidate/目标/19 reference/参考/19 ';b='bd_y_pct/Y/15/% bd_u_pct/U/15/% bd_v_pct/V/15/% bd_611_pct/加权/16/% '
ar=[]
for i in (31,35,38,27,23,34,37,19,11,115,119,123,127):
 ar.append([i,name(i),width(i),width(i)*64800/1024,*[effect(bd(a,i))for a in cfgs],*[effect(bd(a,i,31))for a in cfgs],*[clock(clk(a,i))for a in cfgs],*[clock(clk(a,i,'vs_v5'))for a in cfgs]])
new('关键方案','固定 56 张四位表 · 四种时域架构','31 对应 38P。标签位宽与权值位宽分开计。时间先按同点取 CPU 中位数，再将每配置 8 点合计相除。主窗仅 BQMall 和 Johnny。',['编号','组合','标签位','4K每图KiB','LB总收益','RA总收益','LB对31','RA对31','LB时间','RA时间','LB对38P时间','RA对38P时间'],ar,[11,18,11,17,16,16,16,16,16,16,18,18])
raw('单开与删项','独立教师与共用教师分别报告','independent 为教师与评分都限字段。common 只在评分器限字段。单开相对 Current，删除直接对 31，正值为性能损失。','branches',c+'source/分支/10 teacher/教师范围/19 solo/单开号/11 without/删除号/11 bd_single/单开收益/16/% bd_without/删后总收益/17/% drop/删除变化/16/% add_last/最后加入/16/% points_lost/删后变差点数/15/n vs_none/单开对校准/17/% single_time/单开时间/16/t without_time/删后时间/16/t drop_time/删后对31时间/19/t vs_common/对共用教师/17/%')
raw('四种时域架构','保持 S、F、H，切换 R 和 T','主窗 main，补充窗 hold。四个总数相对 Current，四个增量分别指定参考。交互为差分，单位百分点。','architecture',c+'scope/范围/11 width/标签位/12/n local/无时域/16/% map/仅结构/16/% texture/仅纹理运动/17/% both/两者同用/16/% R/加入结构/15/% T/加入纹理运动/18/% R_after_T/有T加R/16/% T_after_R/有R加T/16/% overlap_pp/交互pp/20/n omit_R/去R/15/% omit_T/去T/15/%')
for prefix,title in [('','主窗'),('hold_','补充')]:
 raw(title+'增量','逐种架构和位宽的直接对照',title+'各配置两片等权。对应分母单独积分。时间为实际目标与指定对照之比，补充窗没有计时。',prefix+'contrasts',c+'change/对照项/29 '+m+'ref/参照号/12 '+k+'reference/参照/16 '+b+'seq1/片一/22 bd1/片一BD/15/% seq2/片二/22 bd2/片二BD/15/% wins/节码点/12/n time_ratio/时间比/16/t')
raw('全部主窗','49 个模型的评价结果','S 空间结构与路径，F 邻残差频带，R 参考结构，T 纹理与运动，H 历史概率状态。I 前缀为独立教师。B 只校准上下文和原行。','display',c+m+k+'width/标签位/11/n '+b+'seq1/片一/18 bd1/片一BD/16/% seq2/片二/18 bd2/片二BD/16/% wins/节码点/11/n vs_full/对31/16/% vs_local/对19/16/% vs_T/对27/16/% vs_R/对23/16/% time/对Current时间/18/t vs_V5_time/对38P时间/18/t peak/最慢点/16/t')
raw('四片等权','主窗与补充窗合计','两种配置的片名集合不同。每个配置各四个窗口等权。末两列每次去掉一个片名，列出其余三片平均的最小值和最大值。','combined',c+r+'main/主窗/16/% hold/补充窗/16/% '+b+'wins/节码点/12/n low/留一低/15/% high/留一高/15/%')
raw('留一检查','片名敏感性','按窗口移除一条序列，仅对其余三片的 BD-rate 做算术平均，不重新训练。','omit',c+r+'removed/去掉的序列/23 bd_611_pct/其余三片平均/21/%')
raw('背景归因','16 个加入背景和 120 种顺序','先加为对校准 B，最后加为对删除版，分摊只分解以 Current 为分母的百分点变化。共用教师组。','effects',c+'source/分支/11 standalone/独立/16/% first/对校准/16/% last/最后加入/16/% drop/删除代价/16/% shapley_pp/分摊pp/18/n better/改善背景数/15/n median/中位变化/16/% best/最优/16/% worst/最差/16/%')
raw('全部加入路径','五项各在 16 种背景中加入','逐项增量来自指定参考曲线。各步的分摊贡献按背景大小和排列权重计算，单位百分点。','margins',c+'add/加入项/11 before/已有/15 '+m+'ref/参照编号/12 '+k+b+'wins/节码点/11/n share_pp/分摊pp/22/n time_ratio/相对参照时间/18/t')
raw('两项交互','各对分支在八种背景中的交互','交互为联合减两单项再加底座对 Current 的百分点差。正值表示收益重叠，受重新分配表容量影响。','pairs',c+'pair/组合/12 background/已有/14 start/底座/15/% a/第一项/15/% b/第二项/15/% both/联合/15/% first_after_second/已有第二项后加一/20/% second_after_first/已有第一项后加二/20/% interaction_pp/交互pp/20/n')
raw('解码时间','逐版本解码时间和性能波动','独立 Current 与 38P 每点各 20 次，其他版本 2 或 4 轮。最慢点为目标相对独立 Current。','timing',c+m+k+'rounds/轮数/10/n cpu/CPU秒/17/n ref/参考秒/17/n ratio/对Current/17/t vs_v5/对38P/16/t vs_full/对31/16/t vs_off/对宏0/16/t low/轮间低/16/t high/轮间高/16/t peak/最慢点/16/t worst/最慢位置/33 v5_low/对38P轮低/17/t v5_high/对38P轮高/17/t faster_points/快于38P点/14/n faster_rounds/快于38P轮/14/n BQMall/BQMall/16/t Johnny/Johnny/16/t Q22/Q22/15/t Q27/Q27/15/t Q32/Q32/15/t Q37/Q37/15/t')
raw('批次校正','计时命令中断后的敏感性','主统计保留全部测量。另用相同输入、同一运行批次的参照中位数作归一，检查中断影响。','sensitivity',c+m+k+'ref/参照/17 mixed_rounds/跨批点轮/15/n total/全部测量/17/t by_batch/按批次校正/18/t delta_pp/变化pp/19/n')
raw('逐点解码','同核计时','每点先取非预热 CPU 中位数。R1 至 R4 是该轮对该轮 Current 的时间比。空白表示未安排该轮。','clock_points',c+m+k+s+'core/核/10/n cpu/候选秒/16/n ref/参考秒/16/n v5/38P秒/16/n ratio/对Current/17/t vs_v5/对38P/16/t '+' '.join(f'R{i}/R{i}/14/t'for i in range(1,5)))
raw('配对时间','仅保留双方共有的计时轮次','全部轮次与两边相同轮数分别合计，用作交叉核验。','paired',c+k+'reference/参考/18 rounds/共同轮/11/n full/全部轮/16/t ratio/共同轮次/16/t low/最快轮/16/t high/最慢轮/16/t wins/较快轮/12/n faster/较快点/12/n')
raw('相邻校正','重复插入两个基线交叉核对','先除以夹住该次运行的两次参照均值，按点取中位数，再按基准时间加权。','nearby',c+k+'reference/参考/16 ratio/主统计/16/t nearby/相邻/16/t delta_pp/差值pp/22/n')
raw('模型与资源','实际模型布局','所有方案固定 56 张表。模型含 388 B 的映射。代码中的条件与图标签另计。','models',m+k+'teacher/教师/16 label_bits/标签位/11/n grid/参考图/11 texture/纹理/11 motion/运动/11 history/历史/11 edges/邻边/11 weight_B/权值B/13/n model_B/合计B/13/n state_B/路径B/12/n fields/字段/10/n distinct/判断种类/13/n sps/标识/14 published/源码包/12/n')
raw('图存储','行对齐存储验证','payload 为每幅图有效字节，capacity 为新分配向量容量。map_object 为对象头。无图编译直接移除对象。','maps','width/图宽/12/n height/图高/12/n bits/位宽/12/n grid_width/格宽/12/n grid_height/格高/12/n payload/载荷B/18/n capacity/容量B/18/n map_object/对象B/14/n verified/核验次数/16/n')
raw('程序大小','实际解码 ELF 统计','text 含部分只读数据，不与常数表相加。capture_text 是专用参考图捕获函数大小，未编译时为 0。','binaries',m+k+'bytes/文件B/17/n text/text/16/n data/data/12/n bss/bss/16/n scorer_text/评分函数B/15/n weights/权值B/14/n odds/映射B/12/n capture_text/写图函数B/16/n sha/SHA256/74')
raw('分头条件','实际采用的判断次数与字段数','0 为是否划分，1 为其余三项共用。B 是公共输入，其他五项逐列记录。','banks',m+k+'bank/组/11/n units/查表数/11/n fields/字段/12/n distinct/不同判断/14/n bias/总偏移/12/n '+' '.join(v+'/'+v+'/10/n'for v in 'BSFRTH'))
raw('计算量','显式划分位评分与摊销','每常规位的运算只包含 N1 模型评分。正的 bit 表示估计区间费用下降。','work',c+m+'version/模型/17 regular/常规位/16/n split/划分位/16/n sf/SF次数/16/n share/划分占比/16/t reads/每划分位读/21/n comparisons/每划分位判断/21/n per_reg_read/每常规位读/21/n per_reg_compare/每常规位判断/21/n save/区间节省bit/21/n')
raw('分语法费用','四类决定的局部区间损失','从实际区间宽度计算，不含终止与封装。不可作为整流 BD 结果。','stages',c+m+'version/模型/17 axis/语法/14 bins/数量/16/n changed/改行次数/16/n tests/判断/19/n reads/读表/18/n saving/比原版省bit/22/n vs_V5/比38P省bit/22/n')
raw('BVI训练','区分初拟、开发与最终重估','各片源不跨分区。训练总量包括相同时间位置的多配置、多 QP 复用。','data',c+'role/分组/13 source/片源/12/n streams/点数/13/n frames/累计帧/14/n events/全部划分位/18/n sf/保留SF/17/n other/保留其他/17/n kept/合计/17/n')
raw('教师','受限教师的独立字段和迭代数','只允许本分支条件和当前概率。gain 为开发集标称节省 bit 每事件。','teacher',m+'version/模型/17 bank/组/10/n fields/可用字段/14/n steps/轮数/12/n keys/阈值数/13/n gain/开发估计/21/n fit/拟合数/15/n dev/开发数/15/n peak/进程峰值KiB/17/n')
for g,z in [('主窗',''),('补充','hold_'),('复核','extra_')]:
 if not (tables/(z+'points.csv')).is_file():continue
 note={'主窗':'BQMall、Johnny。','补充':'LB C/E，RA C/D，两个配置均与主窗分开。','复核':'复用补充窗并添加 11、115、119、123、127。参考点不重复计数。'}[g]
 raw(g+'码量',g+'逐点实测与参考',note+' 原始总比特去哈希，保留模型标识。PSNR 取自重建相同的 Current。',z+'points',c+m+k+s+'start/起点/11/n frames/帧数/11/n bits/目标bit/17/n ref_bits/参考bit/17/n signal_bits/模型信令/12/n delta_pct/码率变化/16/% rate_kbps/kbps/18/n anchor_kbps/参考kbps/18/n y/Y/16/n u/U/16/n v/V/16/n')
 raw(g+'分量',g+'逐片分量及加权结果',note+' 各片各自用四点积分。',z+'curves',c+r+'title/片名/22 '+b+'wins/节码点/12/n measured_points/实测/12/n imputed_points/补点/12/n status/状态/15')
 raw(g+'逐QP',g+'逐点替换敏感度',note+' 直接变化为单点码率差。分量与加权部分只替换所选 QP，其他三点不变。',z+'qp',c+r+'title/片名/22 qp/QP/10/n delta_pct/直接变化/15/% '+b+'status/状态/14')
raw('直接对照','所有主窗候选与可比参考','含每个候选对 Current 和任意两个不同配置的直接积分结果。','summary',c+r+b+'header_free/去标识/15/% bd1/BQMall/15/% bd2/Johnny/15/% wins/节码点/11/n worst/最差点/15/%')
save()
assert len(set(x[0]for x in sheets))==len(sheets)
with ZipFile(F)as f:
 assert f.testzip()is None
 for i,cnt in enumerate(counts,1):
  assert f.read(f'xl/worksheets/sheet{i}.xml').count(b'<row r=')==cnt+3
print('checked',sum(counts),'records')
