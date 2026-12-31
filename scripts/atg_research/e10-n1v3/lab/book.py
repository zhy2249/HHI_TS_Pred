from cells import *
from query import clock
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
ks=[e(v,i)for v in variants for i in [1,2,4,8,16,3,7,9,11,12,15,31,32]]
ar=[]
for k in ks:
 i=int(bank[k]['mask'])
 ar.append([(k,5),int(bank[k]['mode']),*[effect(bd(c,k))for c in cfgs],*[pct(clock(c,k))for c in cfgs],*[int(bd(c,k,field='wins'))for c in cfgs],int(bank[k]['fixed_B']),*[effect(bd(c,k,'old_'+name(i)))for c in cfgs]])
new('导航','编码树划分的分支与结构取舍','负值节码。H 高容量，L 加性查表。每个配置两片等权。时间基准 100%。最后两列直接对上轮同名子集。',['方案','宏值','LB BD','RA BD','LB 解码','RA 解码','LB 胜点','RA 胜点','模型 B','对 前轮 LB','对 前轮 RA'],ar,[19,11,16,16,16,16,12,12,15,17,17])
gloss=[
 ('评价','LB 32 帧，RA 33 帧','BQMall 与 Johnny，QP 22、27、32、37。主比较是整数重放后原生解码。'),
 ('共同参考','重训练 Current','所有点都以总码量计算，包含实验标识，排除哈希 SEI。固定量化、模式与重建。'),
 ('分支 1','S 空间几何','左、上已完成邻块的尺寸、四点接触情况和相对面积。'),
 ('分支 2','P 划分路径','当前节点尺寸、深度、合法选项、父级和已知兄弟节点信息。'),
 ('分支 4','R 参考结构','在主参考的结构标签图中取 5 点；每 4×4 位置 1 字节。'.replace('；','，')),
 ('分支 8','V 参考纹理与运动','主参考亮度纹理、参考之间的差异和运动配准。'),
 ('分支 16','J 时空一致性','只将组合特征用于评分，仍需取得 S、R、V 的源数据。'),
 ('控制','B 公共条件','只读局部上下文和概率行。H 为 32，L 为 64。'),
 ('实现','JVET_BJUT_ATG_N1','H 用掩码相加，L 在非空组合上加 32。0 为 Current，63 为默认值。'),
 ('直接增量','负为改善','在 16 种背景分别加入指定分支，包含空集 Current。另列对 B 的条件收益。'),
 ('Shapley','单位为百分点','对 Current 的 BD 百分数做加权差分，五项份额之和为全开值。不能把增量相加。'),
 ('时间','核对轮次和最慢点','off 为宏 0，fallback 为实验程序回退，Slim63 与 Slim43 为独立查表版。小幅变化受抖动影响。'),
 ('旧版','复用已核验曲线','old_ 表示 N1-R2 同名组合，ER1 的 R2、R3 和 NT 有不同输入。旧版本未在本轮重测时间。'),
 ('边界','仅限研发短窗','三组消融的原始权值与新结果分列。BVI-DVC 独立拟合，评价片名有历史使用记录。')]
new('定义','如何读这份工作簿','各工作表均支持筛选，百分数值可直接使用 Excel 公式。',['类别','含义','解释'],gloss,[19,31,89],1,34)
raw('独立与增量','每个分支的独立、条件和全组合贡献','最后加入为全开相对其余四项。改善数分母是 16。Shapley 原值是百分点。','effects','cfg/配置/9 method/方案/14 task/分支/24 independent/独立/14/% C/BQMall/14/% E/Johnny/14/% vs_common/对公共/14/% last/最后加入/14/% shapley_pp/分摊百分点/18/n positive/改善数/11/n negative/回退数/11/n median/增量中位/15/% best/最好/14/% worst/最差/14/%')
raw('全部组合','两模型各 31 种组合和 1 个公共条件对照','各候选均在各自分支条件下训练。比全开只适用于非空真子集。','display','cfg/配置/9 method/方案/18 mode/宏值/9/n weight/模型B/14/n bd_611_pct/加权/15/% bd_y_pct/Y/15/% bd_u_pct/U/15/% bd_v_pct/V/15/% BQMall/片C/15/% Johnny/片E/15/% wins/胜点/10/n ratio/时间比/15/p peak/最慢/15/p vs_prev/对前轮/15/% vs_B/对公共/15/% partial/对全开/15/% header_free/去标识/15/%')
spec='cfg/配置/9 variant/版本/9 add/增加/10 before/原有分支/15 model/候选/16 base/参考/16 increment/实际增量/16/% wins/胜点/10/n attribution_pp/加权差分pp/18/n'
raw('全部边际','320 项逐分支增量','对参考直接重新积分。时间变化由两组 CPU 合计计算，候选和参考的主测轮数可能不同。','increment_time' if live else'increments',spec+(' vs_prior/对参考时间/18/p cost_change_pp/时间差pp/17/n cpu_delta/CPU差秒/15/n'if live else''),3)
raw('两两组合','两个分支之间的互补和重叠','交互百分点校正了公共模型。负为互补，正为重叠，不能作为信息论测量。','pairs','cfg/配置/9 variant/版本/9 a/甲/8 b/乙/8 together/联合/16 bd/独立收益/17/% a_after_b/有乙加甲/17/% b_after_a/有甲加乙/17/% interaction_pp/交互百分点/21/n')
raw('分规模排名','不同分支数量下的样本内最佳组合','由相同测试片的观察值确定。不能据此宣称独立泛化。','best','cfg/配置/14 variant/版本/14 size/分支数/15/n mask/掩码/14/n method/组合/19 bd/对Current/18/%')
comp='bd_y_pct/Y/15/% bd_u_pct/U/15/% bd_v_pct/V/15/% bd_611_pct/加权/15/% '
a='cfg/配置/9 candidate/候选/19 reference/比较参考/19 kind/类型/19 '
raw('直接对照','不同版本与增减分支的直接积分','每一行以比较参考为基准，独立计算。去标识只去掉实验标记。','summary',a+comp+'BQMall/BQMall/16/% Johnny/Johnny/16/% wins/胜点/10/n worst/最差点/14/% header_free/去标识/15/%',3)
raw('逐片曲线','两片逐分量 BD-rate','每条曲线均为 4 个 QP，无补点。','curves',a+'title/片名/15 '+comp+'header_free/去标识/14/% wins/胜点/9/n',3)
raw('逐点码率','候选码率、参考码率和共同 PSNR','总码率为 kb/s，质量为 dB。标识开销已计入候选。','points','method/方案/19 cfg/配置/9 seq/片名/15 qp/QP/9/n start/起点/10/n frames/帧数/10/n bits/码量/13/n ref_bits/参考/13/n signal_bits/标识/10/n rate_kbps/码率/17/n anchor_kbps/原码率/17/n delta_pct/实际变化/15/% y/Y/16/n u/U/16/n v/V/16/n code/SPS/11',3)
raw('逐QP替换','四点曲线中的单点替换','实际变化只查该点。BD 列按只替换目标 QP 后的四点曲线计算。不可相加。','qp',a+'title/片名/14 qp/QP/8/n delta_pct/实际变化/16/% '+comp,3)
raw('分QP均值','两片等权单点替换','保留四个 QP 的分量结果。','qp_mean',a+'qp/QP/8/n delta_pct/实际变化/16/% '+comp,3)
raw('解码复杂度','解码 CPU 时间比较','候选与独立 Current 同点、同核交替。先求每点 CPU 秒数中位数，再求和取比。','timing','method/方案/19 cfg/配置/9 rounds/轮数/9/n ratio/对Current/15/p vs_off/对宏0/15/p vs_fallback/对回退/15/p low/轮最低/15/p high/轮最高/15/p BQMall/BQMall/14/p Johnny/Johnny/14/p Q22/22/14/p Q27/27/14/p Q32/32/14/p Q37/37/14/p worst/最慢点/33 peak/最慢时间比/16/p kib/峰值KiB/14/n')
raw('逐点计时','各片名与 QP 解码时间','各轮比使用同一轮参考。正式汇总使用跨轮中位数，因此未必落在轮间极差内。','clock_points','method/方案/18 cfg/配置/9 seq/片名/16 qp/QP/9/n core/核/9/n cpu/候选秒/15/n ref/参考秒/15/n ratio/时间比/16/p R1/轮1/15/p R2/轮2/15/p R3/轮3/15/p R4/轮4/15/p',3)
raw('计时敏感性','相邻参考点交叉核验','每次测试与紧邻的前后两次 Current 均值相比，再取点内中位数，按主参考秒数加权。主表不因该项改动。','nearby','method/方案/23 cfg/配置/13 main_pct/主表/19/p nearby_pct/临近对照/20/p difference_pp/差异百分点/20/n')
raw('计算资源','逻辑判断、评分读取和模型存储','H 为访问树叶，L 为查表。判断不含采集和最终概率映射。','resources','cfg/配置/9 method/方案/18 fixed_B/独立模型B/15/n fields/字段/10/n n/树或表数/12/n height/最长路径/14/n active/命中/15/n targets/本族/15/n total/常规位/15/n test_target/本族平均判断/18/n peak_checks/最多判断/15/n read_target/本族平均读取/18/n test_regular/常规平均判断/19/n read_regular/常规平均读取/19/n')
raw('子目标','划分、四叉、方向和二分三分','局部区间费用为比特，变化率相对同一阶段原路径。正的节省位数有利。','symbols','cfg/配置/9 method/方案/16 target/阶段/16 hits/总次数/15/n active/生效/15/n ref/原费用/18/n actual/新费用/18/n saved_bits/节省位数/19/n local_pct/局部变化/15/%')
raw('模型细节','子目标与资源','H 按高容量拟合，l 与 d 为两种地址采样。开发位数为按权重平均的每目标预测费用节省。','banks','method/方案/18 mode/宏值/9/n head/阶段/15 budget/构造/10 dev/开发位数/17/n units/树或表数/14/n nodes/节点/14/n depth/最深/10/n layout/字节/13/n features/字段数/15/n model/描述文件/19')
raw('查表筛选','查表地址选择的开发集比较','每个子目标保留一种查表实现。l、d 的采样量和树阈值候选数都不同。','candidates','method/方案/18 axis/阶段号/11/n selected/保留/10 l_n/小样本表数/15/n l_dev/小样本节码/16/n d_n/大样本表数/15/n d_dev/大样本节码/16/n')
raw('采集依赖','语法分支与物理采集成本','J 即使单开也要计算 S、R、V。标签存储以每幅图字节计，未计对齐和分配器。','depends','mask/掩码/9/n selected/选中/11 prerequisites/采集/12 spatial/空间/10/n path/路径/10/n grid/标签图/10/n motion/运动/10/n pixels/亮度/10/n joint/组合/10/n grid_BQMall/片C标签B/14/n grid_Johnny/片E标签B/15/n')
raw('覆盖率','各分支的实际可用比例','统计划分常规位的可用性，包含所有帧。all 为两个片名的事件合计。','coverage','cfg/配置/9 seq/序列/16 target/目标/17 branch/分支/11 hits/可用事件/17/n n/总事件/16/n percent/覆盖率/16/p')
raw('可用事件','分支至少一项可用时的整数区间代价','正的节省比特有利。份额与名义概率不替代 BD-rate。','cost_available','cfg/配置/9 method/模型/16 available/命中数/14/n coverage_pct/覆盖率/15/p cur_bits/原区间比特/19/n local_saved/命中节约/17/n bits_per_hit/每命中节约/19/n rate_delta_pct/局部变化/15/% other_saved/未命中节约/18/n all_saved/区间净节约/19/n')
raw('时域价值','按 V 可用性分解联合方案的区间节省','原行与候选都按各自整数区间计算。重新拟合可能同时影响无参考位置。','temporal_delta','cfg/配置/10 variant/架构/10 prior/原组合/15 after/新组合/15 enabled/有参考节约bit/21/n unavailable/无参考节约bit/21/n total/区间净节约bit/21/n')
raw('条件来源','各子目标模型内的分支使用','H 是树内判断节点数，L 是评分表地址位数。重复判断会计入总次数。','used','method/模型/16 head/子目标/15 conditions/条件/14/n distinct/不同条件/16/n B/公共/10/n S/空间/10/n P/路径/10/n R/结构/10/n V/纹理运动/15/n J/一致性/12/n')
raw('数据划分','训练和评价样本分工','all 是最终训练集，不包括 test。fit 与 dev 不共享训练片名，旧抽样为 N1-R2。','data','role/角色/14 cfg/配置/10 contents/片名/10/n streams/码流/10/n frames/帧/13/n population/覆盖/16/n old/旧抽样/16/n retained/样本/16/n max_KiB/采集峰值KiB/20/n')
raw('原生验证','裁剪复编码与逐字节核验','RaceHorsesC 128×128，QP37，RA 额外从第二个 CRA 进入。小样本 CPU 秒数不作编码复杂度结论。','native','mode/宏/9/n cfg/配置/10 frames/帧数/10/n qp/QP/9/n status/核验/25 cpu/编码CPU秒/17/n kib/峰值KiB/14/n stream/码流摘要/70 recon/重建摘要/70')
raw('程序规模','不同构建的程序体积','text 包含只读数据和代码。研究程序包含 64 个候选，独立版分别保留 SPV 或全开。','size','version/版本/21 role/程序/23 bytes/文件B/17/n text/text/17/n data/data/14/n bss/bss/14/n')
save()
with ZipFile(F)as z:
 assert z.testzip()==None
 for j,n in enumerate(counts,1):
  s=ET.fromstring(z.read(f'xl/worksheets/sheet{j}.xml'));assert len(s.find('{*}sheetData'))==n+3
  if j==1:
   for i,k in enumerate(ks,4):
    for h,t in enumerate([bd(c,k)for c in cfgs]+[clock(c,k)for c in cfgs],3):
     if t is not None:assert abs(float(s.find(f'.//{{*}}c[@r="{col(h)}{i}"]/{{*}}v').text)*100-t)<1e-7
print('verified',counts)
