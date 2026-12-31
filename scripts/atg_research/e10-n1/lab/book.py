from details import *
code=(ab/'lab/book_ma.py').read_text().split('def fill(live)')[0].replace('from analysis_ma import *','').replace("root/'MA1-results.xlsx'","pub/'N1-R2.xlsx'").replace('H H I   /   MA1','HHI   /   N1-R2')
exec(compile(code,'xlsx','exec'),globals())
def num(x):return int(x)if x.isdigit()else float(x)
def rawsheet(n,topic,note,tableName,cols,lock=2):
 ar=[]
 for r in tab(tableName):
  ar.append([effect(r[k])if z=='%' else pct(r[k])if z=='p' else num(r[k])if z=='n'else r[k]for k,h,w,z in cols])
 sheet(n,topic,note,[o[1]for o in cols],ar,[o[2]for o in cols],lock,25)
def ccdef(s):
 return [(a[0],a[1],int(a[2]),a[3]if len(a)>3 else'') for a in [v.split('/')for v in s.split(' ')]]
comp='bd_y_pct/Y/14/% bd_u_pct/U/14/% bd_v_pct/V/14/% bd_611_pct/6∶1∶1/14/%'
sheet('独立与联合','划分预测的 31 种组合与公共对照','BVI-DVC 训练，两片等权。每行都对重训练 Current。BD-rate 负值节码。解码时间按各点四轮 CPU 中位数合计。固定 B 为单个模型，未含参考图、指令和采集。',['掩码','模型','说明','固定 B','LB BD','RA BD','LB 解码','RA 解码','LB 胜点/8','RA 胜点/8','采集依赖'],[[i,(s,5),label,b,effect(lb),effect(ra),pct(lt),pct(rt),l,r,deps(i)]for i,s,label,b,lb,ra,lt,rt,l,r in primary()],[10,14,24,13,15,15,15,15,13,13,28],2,27)
sheet('口径','配置与解释','主结果使用 N1-R2。R1 仅作历史训练对照。独立验证片名均有历史研究记录。',['字段','说明'],[
 ['输入','BQMall 和 Johnny，LB_HIGH 32 帧，RA_HIGH 33 帧。QP22/27/32/37，两片等权，分量按 6∶1∶1 加权。'],
 ['S 1','空间邻域几何。上方、左侧各至多四个取样位置。'],
 ['P 2','当前路径、父和祖先节点、首兄弟、尺寸、合法划分、通道及切片条件。'],
 ['R 4','主参考图编码块宽高标签。每 4×4 亮度区域一字节。'],
 ['V 8','主次参考纹理、运动信息和配准误差。无需 R 标签。'],
 ['J 16','只将 S、R、V 派生的一致性与交互指标交给模型。采集成本仍涉及这三类输入。'],
 ['B 32','上下文 ID 和原始概率行分桶。所有 31 个输入组合也都可以使用 B。0 代表 Current。'],
 ['收益','固定原始决策，完整整数码流计费。16 点均逐帧解码核验，另有裁剪复编码。未做正式全帧。'],
 ['条件增量','每种组合分别重新训练，最后加入比较完整模型与其余四项。序列间及 QP 间存在相关性。'],
 ['训练迁移','历史权值和 BVI 权值均从零单独拟合。R2 的拟合不含测试片名。R1 含 Johnny 的不同窗口。'],
 ['解码','时间为普通 Release 应用程序的进程 CPU 时间。macro0 为单独关闭宏的构建，fallback 为实验二进制读取 Current。']
 ],[24,109],1,40)
rawsheet('分支价值','分支在 16 种背景下的额外价值','背景可为空。单开对 Current，最后加入对其余四项。均值节码表示两个片名的平均结果好于相应参考，两片同向表示两个片名均节码。','range',ccdef('cfg/配置/9 branch/分支/10 solo/单开/15/% last_in/最后加入/15/% median/中位/15/% best/最佳/14/% best_base/最佳背景/16 worst/最差/14/% worst_base/最差背景/16 better/均值节码/13/n both_better/两片同向/13/n'))
rawsheet('加入背景','全部 160 种加入情况','每次加入一个分支。在各自重训的组合之间直接算 BD-rate，负值有利。','marginal',ccdef('cfg/配置/9 branch/新增/9 before/参考/14 after/候选/14 '+comp+' BQMall/BQMall/15/% Johnny/Johnny/15/% wins/胜点/9/n'))
rawsheet('训练规模','训练样本规模','位置按片名和帧号去重。累计帧包含不同 QP 的重复画面，最后四列为训练点数。','training',ccdef('cohort/版本/10 cfg/配置/10 titles/片名/10/n cases/编码点/11/n frames/累计帧/12/n unique_positions/独立位置/14/n events/划分事件/16/n sampled/拟合样本/15/n qp22/22/8/n qp27/27/8/n qp32/32/8/n qp37/37/8/n'))
rawsheet('训练来源比较','相同评价窗口上的两套训练来源','R2 与 R1 分别对 Current。后四列是两版直接比较。换训练集同时改变了分布和采样密度。','transfer',ccdef('cfg/配置/9 mask/掩码/9/n name/模型/14 bvi/R2/14/% old/R1/14/% bvi_vs_old/R2对R1/15/% BQMall/BQMall/15/% Johnny/Johnny/15/% wins/胜点/10/n'))
rawsheet('解码时间','各配置同核交替计时','各点先取 CPU 中位数，同一范围的总秒数相除。按 QP 分列的是对应两片合计耗时比。最慢为最大单点时间比。','clock_summary',ccdef('cfg/配置/9 method/模型/15 ratio/对Current/16/p vs_fallback/对回退/16/p vs_off/对宏0/16/p min_round/轮最低/14/p max_round/轮最高/14/p C/BQMall/15/p E/Johnny/15/p Q22/22/14/p Q27/27/14/p Q32/32/14/p Q37/37/14/p worst/最慢点/34 worst_pct/最慢比/14/p kib/峰值KiB/15/n'))
rawsheet('逐点时间','时间中位数与轮次波动','同一输入固定物理核，单轮时间比取该轮三次 Current 的中位数作分母。','clock_points',ccdef('cfg/配置/9 name/模型/15 seq/序列/16 qp/QP/9/n core/核/8/n cpu/CPU秒/16/n ref_cpu/参考秒/16/n ratio/时间比/15/p R1/轮1/15/p R2/轮2/15/p R3/轮3/15/p R4/轮4/15/p kib/峰值KiB/14/n'))
rawsheet('资源与运算','当前模型的存储与执行量','权值节点和索引单列。判断与叶读取仅涉及分类器，无采样、特征提取及概率映射。分母为所有划分常规 bin 或所有常规 bin。','resources',ccdef('cfg/配置/9 method/模型/12 logical_B/固定B/12/n node_B/节点B/13/n branches/树数/11/n nodes/节点数/13/n shape_map/标签图/12 texture_motion/像素运动/13 applied_pct/覆盖率/15/p tests_per_N1/判断每划分bin/21/n tests_per_any/判断每常规bin/21/n max_tests/最多判断/12/n leaves_per_N1/读叶每划分bin/21/n leaves_per_any/读叶每常规bin/21/n'))
rawsheet('四类决策','四类区间局部费用','正节省表示局部算术代价降低，不能直接加到 BD-rate 中。','symbols',ccdef('cfg/配置/9 method/模型/13 target/标志/18 events/出现次数/14/n applied/应用/13/n changed/变更/13/n base_bits/原局部bit/20/n model_bits/新局部bit/20/n saved_bits/节省bit/18/n local_reduction_pct/局部节省比例/18/p checks/平均判断/18/n'))
lead='cfg/配置/9 kind/对照类型/23 candidate/候选/15 reference/参考/15 '
rawsheet('全部对照','全部配对结果','bvi 后接 R2 掩码，prior 后接 R1 掩码。0 为 Current。G1、G2、G3 的 A1 为已有三组只开划分。','summary',ccdef(lead+comp+' header_free/去标识/15/% BQMall/BQMall/15/% Johnny/Johnny/15/% wins/胜点/10/n worst/最差单点/15/%'))
rawsheet('逐片四点','逐序列分量结果','四个共同 QP，固定重建。','curves',ccdef(lead+'title/序列/17 '+comp+' wins/胜点/10/n'))
rawsheet('逐点码率','主版本逐点真实整数码量','码率 kb/s，PSNR dB。含实验身份，排除校验 SEI。','bvi_points',ccdef('cfg/配置/9 method/模型/12 seq/片名/16 qp/QP/8/n bits/码量bit/14/n ref_bits/参考bit/14/n signal_bits/标识bit/12/n rate_kbps/码率/19/n anchor_kbps/参考码率/19/n delta_pct/实际ΔR/15/% y/Y/18/n u/U/18/n v/V/18/n'))
rawsheet('QP替换','逐点替换诊断','实际变化对应一个 QP 的单点码率。BD 列仅替换对应 QP 的整点，其余三点取相应参考，四项不可相加。','qp',ccdef(lead+'title/片名/16 qp/QP/9/n delta_pct/实际ΔR/15/% '+comp))
rawsheet('训练样本','BVI-DVC 已验证训练输入','仅训练，未将训练片名作为编码收益证据。R2 所用的 137 个码流均验证原始输入和回执。','bvi_sources',ccdef('title/内容来源/44 cfg/配置/10 qp/QP/9/n frames/帧数/10/n width/宽/11/n height/高/11/n case/标识/61'))
save()
with ZipFile(F)as z:
 assert not z.testzip()
 for j,n in enumerate([32,11,10,160,6,64,70,560,64,256,318,636,528,2544,137],1):
  t=ET.fromstring(z.read(f'xl/worksheets/sheet{j}.xml'));assert len(t.find('{*}sheetData'))==n+3
  if j==1:
   for i,a in enumerate(primary(),4):
    for k in range(5,9):
     assert abs(float(t.find(f'.//{{*}}c[@r="{col(k)}{i}"]/{{*}}v').text)*100-a[k-1])<1e-9
print('Workbook QA passed')
