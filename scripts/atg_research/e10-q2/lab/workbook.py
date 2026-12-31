from metrics import *
import cells as x
from cells import sheet,pct,impact
def make():
 x.sheets.clear()
 def add(n,title,info,headers,src,fields,lock=2):
  def one(q,j):
   c=j[0];s=q[j[1:]]if c in '*%!#~' else q[j]
   if not s:return '—'
   return impact(s) if c=='*'else pct(s)if c=='%'else int(s)if c=='#'else round(float(s),5)if c=='~'else s
  h=headers.split();f=fields.split()
  assert len(h)==len(f),(n,h,f)
  r=[[one(q,t)for t in f]for q in src]
  w=[max(13,min(49,max(len(str(row[j]))if isinstance(row[j],str)else 11 for row in r)+3),sum(2 if ord(k)>127 else 1 for k in name)+3)for j,name in enumerate(h)]
  sheet(n,title,info,h,r,w,lock,23)
 tops=set('RSKV')
 keys=get('key')
 boss=[q for q in keys if q['variant']in tops]
 overview='版本 对象 配置 宏 表数 权值(B) 主窗BD 对原版增量 扩展BD 扩展增量 时间/Current 时间/原版 每事件读表 峰值 主窗胜点 主窗点数'
 order='variant unit cfg #id #n #weight_B *main *main_delta *extended *extended_delta %cpu %vs_parent ~mean_loads #peak #main_wins #main_points'
 add('01 结论','四个版本的独立、联合与完整结果','R 原表，S 开发集选定，K 紧凑有符号，V 非负倍率。06、14 为单开，Pair 合开，F 回填 386。BD 均对 Current，增量对同范围 R。扩展为 LB 七片或 RA 四片 C。读表只计目标族。',
     overview,boss,order)
 add('02 增量','两种放入完整模型的次序','独立与独立增量分别对 Current 和 R 单族。后加为 Pair 对另一单族，末加为 F 对去掉本族的模型。先换对 386，后换对另一族已替换的版本。负值节省。',
    '版本 族 配置 样本 独立 独立增量 后加 末加 先换 后换',get('increment'),'variant target cfg scope *standalone *delta *after_other *last *alone_full *after_swap')
 add('03 联合','原两族、移除两族和原 386 三个参照','合开与完整 BD 对 Current。合开增量对原两族，整体增量对原 386，联合末加对 507。胜点计整数总比特严格下降。',
     '版本 配置 样本 合开BD 合开增量 联合末加 完整BD 整体增量 合开胜点 整体胜点 总点数',get('joint'),'variant cfg scope *pair_current *pair_delta *in_full *full_current *full_delta #wins_pair #wins_full #npoint')
 add('04 子任务','每族四个子任务的单开及移除','编号 06.1～4 与 14.1～4 在两族内分别计数。只关对应任务，保留该版本已有权值。单独运行须负担完整信令开销。',
    '版本 任务 配置 样本 单开身份 对Current 对原任务增量 末加 移除 移除后身份',get('parts'),'tag title cfg scope solo *standalone *vs_old *last *remove off')
 rows0=[r for r in get('direct')if r['trial'].startswith('Lock-')and r['ref'].split('-')[0]in ('Abs','Sign','Equal','Gate','Alone')and r['scope']in ('main','LB7','RAC')]
 add('05 同址对照','固定 S 的地址并重新估计权值','Lock 固定任务系数，Abs 去反号，Sign 去倍率，Gate 只保留任务开关，Equal 全同向，Alone 轮流分配私表。负值表示 Lock 更好。',
     '试验 对照 配置 样本 Y U V 611 胜点 平点',rows0,'trial ref cfg scope *bd_y_pct *bd_u_pct *bd_v_pct *bd_611_pct #wins #ties')
 add('06 同核计时','实际解码 CPU 时间','主试验 6 轮，补充试验 2 轮。每个点同一核交替，先取中位数再按配置合计。差值百分点用 Current 归一。Previous 为原 Q1 程序。',
    '试验 对照 配置 批次 轮次 时间比 差值百分点 逐轮低 逐轮高 留一低 留一高 更快点 最高比 最慢工作点',get('timing'),'name ref cfg block #rounds %pct ~change_pp %low %high %leave_low %leave_high #wins %peak worst')
 add('07 核心耗时','逐点耗时与波动定位','每行给出同点中位 CPU 秒数。重复轮次及完整运行顺序见结果包 cpu.csv 和 schedule.csv。',
   '试验 对照 配置 批次 工作点 核 试验秒 参考秒 Current秒 时间比 增量百分点',get('elapsed'),'name ref cfg block case #core ~test_s ~anchor_s ~current_s %pct ~change_pp')
 add('08 模型','物理表及共享方式','Q06 八位和 Q14 四位为默认位宽。每表 64 项。共享指供两个以上任务读取，反向为系数中同时出现正负，新址指本轮诱导。',
    '表组 语法族 方案 表数 短档 位宽 权值(B) 四任务读表上限 共享 反向 新址 历史',get('banks'),'#id task variant #n #cap #bits #weight_B active #shared #opposite #novel #trail')
 add('09 访问','由真实轨迹统计的逻辑访问','逐族按四个子任务分列，比较次数可按每表六个条件估算。逻辑查表与 CPU 时间分别记录。',
     '合开模式 任务 配置 样本 事件数 读表次数 平均 峰值 动用事件数 概率改变',get('cost_tasks'),'name label cfg scope #events #reads ~mean #peak #active #changes')
 add('10 开发集','BVI-DVC 选型记录','以下为 23 源拟合、6 源评估时每百万目标事件的名义码长变化，分配置比较原表。开发集不用于下方四点 BD。分数越小越好。',
     '名称 表数 短档 位宽 共享 反向 筛选LB 筛选RA 开发LB 开发RA 评分',get('dev_summary'),'name #n #cap #bits #shared #opposite ~fitLB ~fitRA ~valLB ~valRA ~score',1)
 add('11 备选','其他容量及约束对照','主窗 BQMall、Johnny。扩展列为 LB7 或 RAC，含与主窗重合的工作点。未计时的对照留空。详见报告对标签含义的说明。',overview,keys,order)
 add('12 开关','实验身份及对应关系','JVET_BJUT_NJ3_MODE 只修改一处。0 回退，508 默认。scope 为 0 仅目标族、1 完整、2 仅 Q。逻辑组合中相同的实现复用同一身份。',
     '逻辑名 真实身份 宏 SPS 类型 版本 范围 掩码',get('links'),'alias name #id sps role variant #scope #sub')
 names={q['name']for q in boss}
 def focus(q):
  return q['trial']in names and q['ref']in ('Current','R-'+q['trial'].split('-')[-1]) and q['ref']!=q['trial']
 add('13 逐片','每段四点直接比较','main 主窗，hold 补窗，extra 追加，later 扩展。曲线各用 4 点计算，全部实验的逐片对照见 curves.csv。',
    '试验 参照 配置 样本 序列 Y U V 611 胜点 平点',[q for q in get('curves')if focus(q)and q['scope']in('main','hold','extra','later')],'trial ref cfg scope seq *bd_y_pct *bd_u_pct *bd_v_pct *bd_611_pct #wins #ties')
 add('14 逐点','真实码量与同重建 PSNR','LB_HIGH 32 帧，RA_HIGH 33 帧。固定编码决策重放，含身份信令，排除核验 SEI。原 Current 与候选 PSNR 相同。',
    '身份 工作点 配置 序列 起点 帧数 QP 比特 参考比特 信令比特 kbps 参考kbps Y(dB) U(dB) V(dB)',[q for q in get('points')if q['name']in names|{'Current'}],'name case cfg seq #start #frames #qp #bits #ref_bits #header ~rate ~ref_rate ~y ~u ~v')
 add('15 单点敏感性','一次只替换一个 QP','其余三个点使用同一行参照。用于定位变化来源，不能相加。逐片完整数值见 qp.csv。','试验 参照 配置 样本 QP Y U V 611',[q for q in get('qp_mean')if focus(q)],'trial ref cfg scope #qp *bd_y_pct *bd_u_pct *bd_v_pct *bd_611_pct')
 add('16 排除主片','不含 BQMall 和 Johnny 的五片比较','LB 五片六段和 RA 五片五段，重复位置先在片内平均。上下限来自再逐片排除一次。胜片按整条曲线统计。', '试验 对照 配置 片数 段数 Y U V 611 胜片 留一低 留一高 最差片',get('outside'),'name ref cfg #seqs #windows *bd_y_pct *bd_u_pct *bd_v_pct *bd_611_pct #wins *low *high worst')
 x.save()
if __name__=='__main__':make()
