from catalog import *
import cells as x
from cells import sheet,pct,effect,impact,qfloat
focus=['N5-R','N5-M','N5-S','N5-P','N4-R','N4-M','N4-S','N4-W4','R-45','M-45','S-45','P-45','N2-R','N2-S','N3-R','N3-S','N3-M','N6-R','N6-S','N6-P','R-5','S-5','S-only45_5','P-5','R-F','S-only45_F','S-F','P-F','R-MF','S-MF','P-MF']
def mm(y):
 return '—'if y==''else qfloat(y)
def tperc(a):
 return '—'if a==''else pct(a,6 if float(a)>100 else 12)
def make():
 catalog=get('catalog');ids=idx(catalog,'name');key0=[ids[t,]for t in focus]
 names={q['name']:q['number']for q in catalog}
 def basic(r):
  return [r['name'],int(r['id']),int(r['tables']),int(r['weight_B']),*[pct(r['main'+c])for c in cfgs],r['ref'],*[impact(r['main'+c+'_delta'])for c in cfgs],*[pct(r[c+'_cpu'])for c in cfgs],*[tperc(r[c+'_ref_cpu'])for c in cfgs],r['number']]
 hh=['模式','宏','总表数','权值 B','LB 单开或联合','RA 单开或联合','原表对照','LB 增量','RA 增量','LB 时间','RA 时间','LB 时间 / 原表','RA 时间 / 原表','登记号']
 widths=[20,9,12,12,18,18,17,15,15,15,15,18,18,20]
 sheet('先看这里','主窗总览    /    先看 N4 和 N5，再看整模回填','BQMall、Johnny 等权。负 BD-rate 表示节码。独立和联合对 Current，增量及末两列对同工程原表。时间以对应基线为 100%，空项未测或同自身。',hh,[basic(r)for r in key0],widths,2)
 sheet('短窗与扩展','同一权值跨内容比较','每项左列对 Current，右列对原表。LB7 为 4C＋3E，RAC 为 RA 的 4C。扩展口径包含部分主窗，不能再合并计票。',['模式','参照']+sum([[k,k+' 增量']for k in ['主 LB','主 RA','补 LB','补 RA','LB C','LB E','LB7','RA C4']],[]),[[r['name'],r['ref'],*[fn(r[k+b])for k in ['mainLB','mainRA','holdLB','holdRA','LBC','LBE','LB7','RAC']for fn,b in [(pct,''),(impact,'_delta')]]]for r in key0],[21,16]+[15]*16,2)
 a=[r for r in get('component')if r['window']=='main' and r['variant']in ('R','S','M','P','K')]
 sheet('子任务独立与末加','子实验    /    四级幅值、位置与其他任务','单开为仅启用本子项对 Current，末加为完整家族对关掉该子项。所有开关使用各自家族已经冻结的权值。', ['族','路线','子任务','配置','单开','编号','独立','对原单开','末加','去掉','合开','关掉本项','单开 LB 时间','单开 RA 时间'],[[r['f'],r['variant'],r['label'],r['cfg'],r['solo'],names[r['solo']],*[impact(r[k])for k in ['standalone','vs_old','last','drop']],r['joint'],r['off'],*[pct(ids[r['solo'],][c+'_cpu'])for c in cfgs]]for r in a],[7,9,19,9,20,15,14,15,14,14,16,18,17,17],3)
 a=[r for r in get('marginal')if r['window']in ('main','hold')]
 sheet('五族增量','独立、末加和回填   /   直接四点比较','五族末加为新五族对其余四族。单族回填仅替换原五族或原整模中的指定一项。', ['窗口','配置','路线','家族','版本','独立','对原单项','五族末加','从五族移除','回填原五族','回填原整模','移除后模式'],[[windows[r['window']],r['cfg'],r['scene'],r['f'],r['solo'],*[impact(r[k])for k in ['standalone','vs_old','last','drop','in_5','in_F']],r['off']]for r in a],[11,9,9,8,18,15,15,15,15,15,15,21],3)
 a=[r for r in get('comparisons')if r['trial']in ('S-45','M-45','S-only45_F','P-45','S-MF','P-MF','S-F','S-5','N4-S','N5-S','N4-S.12','N5-S.12','N5-S.123')]
 sheet('重点直接对照','指定参照曲线的 Y、U、V 和 6∶1∶1','每行以本行参照重算。胜点按实际码量严格降低计。', ['测试','参照','窗口','配置','片数','Y','U','V','6∶1∶1','胜点','同码量'],[[q['trial'],q['ref'],windows.get(q['range'],q['range']),q['cfg'],int(q['n']),*[pct(q[k])for k in ('bd_y_pct','bd_u_pct','bd_v_pct')],effect(q['bd_611_pct']),int(q['wins']),int(q['ties'])]for q in a],[21,22,11,10,10,15,15,15,16,10,11],2)
 q=get('shares')
 sheet('分摊诊断','固定权值下各子任务的边际贡献','正值为节省。去标识后用各 QP 点的对数码率计算所有加入顺序的平均边际贡献。用于归因，不作 BD-rate。',['族','方案','子任务','范围','配置','点数','贡献','比原表多省','正收益点','最小','最大'],[[r['f'],r['trial'],r['label'],windows.get(r['scope'],r['scope']),r['cfg'],int(r['n']),pct(r['benefit']),pct(r['improvement']),int(r['positive']),pct(r['least']),pct(r['highest'])]for r in q if r['variant'] in ('R','S','M','P')],[8,16,19,10,9,9,16,17,12,16,16],3)
 q=get('factor');kn={'locked':'固定原系数','one':'逐表轮流独占','abs':'去反向','sign':'去倍数','gate':'仅开关'}
 sheet('符号与倍率','固定地址和门控的机制核验','开发锁定后另作的 BVI 重拟合。locked 固定最终任务系数重训，其他方案均对 locked 直接比较。one 只保留轮流均分的私有表。正差值越大，去掉的机制越有用。',['原方案','约束','窗口','配置','Y','U','V','6∶1∶1 差值','胜点','同码量','试验编号'],[[r['base'],kn[r['kind']],windows[r['window']],r['cfg'],*[pct(r[k])for k in ('bd_y_pct','bd_u_pct','bd_v_pct')],effect(r['bd_611_pct']),int(r['wins']),int(r['ties']),r['trial']]for r in q if r['role']=='locked'],[15,19,11,10,15,15,15,18,10,10,35],2)
 q=get('banks')
 sheet('共享与存储','模型结构    /    物理表、任务系数和额外历史','读表上限按顺序列出单个任务最多启用表数，短路径仍可收缩。字节只含启用权值。', ['模型','编号','表数','短路径前缀','位宽','权值 B','跨项表','反向表','任务启用表数','附加历史','新地址数'],[[r['file'],int(r['bank']),*[int(r[k])for k in ('n','cap','bits','weight_B','shared','opposite')],r['active'],int(r['trace']),int(r['extra'])]for r in q],[32,9,9,16,10,12,11,11,19,13,12],1)
 q=get('activity')
 sheet('实际查表','整数重放的动态表访问','只计 N2～N6 的权值行访问次数。两个平均值分母分别为生效任务常规位和全部常规位，按原始事件数加权。',['版本','窗口','配置','表数','字节','常规位数','涉项位数','实际访问','每涉项位','每常规位','峰值'],[[r['name'],windows.get(r['scope'],r['scope']),r['cfg'],*[int(r[k])for k in ('tables','bytes','all_regular','relevant','loads')],mm(r['per_active']),mm(r['per_regular']),int(r['peak'])]for r in q if r['name']in focus or r['scope']=='main'],[24,10,10,10,11,16,16,17,14,14,10],2)
 tim=measured()+ (get('timing_opt')if(tables/'timing_opt.csv').exists()else[])
 sheet('同核计时','同批对照   /   实际 CPU 时间','每点多轮中位数，8 点求和后直接相除。old 标识旧程序，opt 为等价实现另批复测。轮间范围描述波动。', ['批次','模式','参照','配置','轮数','耗时比','本组秒','参照秒','最低轮','最高轮','更快点','最慢比','最慢点'],[[r['block'],r['trial'],r['ref'],r['cfg'],int(r['n']),tperc(r['pct']),mm(r['seconds']),mm(r['anchor']),pct(r['low']),pct(r['high']),int(r['faster']),pct(r['peak']),r['worst']]for r in tim],[12,22,21,9,10,15,12,12,15,15,11,15,41],3)
 sheet('模式索引','完全实验、子实验、联合、回填和去一','主窗数字可查询全部实际开关。模式号写入 TypeDef.h，别名在下一页查询。',hh+['类型','内容','所属完全实验','码流标识'],[basic(r)+[r['category'],r['scope'],r['family_id'],r['sps']]for r in catalog],widths+[14,39,19,14],2)
 sheet('别名','541 项逻辑入口对应 454 个实际开关','同一个模型结构和相同开关集合只用一个身份。重复名称不可重复计入收益。', ['逻辑名','实际名','模式号','登记号','SPS','类型'],[[r['alias'],r['actual'],int(r['mode']),r['number'],r['sps'],r['status']]for r in get('switch')],[26,26,13,24,14,14],2)
 q=[r for r in get('curves')if r['trial']in focus and r['ref']in ['Current',ids[r['trial'],]['ref']]]
 sheet('逐序列','四点曲线明细','同一片不同起点的结果分别记录。', ['测试','参照','窗口','配置','片名','Y','U','V','6∶1∶1','胜点','同点'],[[r['trial'],r['ref'],windows[r['window']],r['cfg'],r['seq'],*[pct(r[k])for k in ('bd_y_pct','bd_u_pct','bd_v_pct')],effect(r['bd_611_pct']),int(r['wins']),int(r['ties'])]for r in q],[18,16,10,10,24,15,15,15,16,10,10],2)
 q=[r for r in get('points')if r['name']in focus]
 sheet('逐点','重点模式逐点码率和同重建 PSNR','码量包含模式标识。PSNR 与重训练 Current 共用经核对的固定重建值。', ['模式','配置','窗口','片名','起点','帧数','QP','Current kbps','试验 kbps','变化','Current bit','试验 bit','标识 bit','Y dB','U dB','V dB'],[[r['name'],r['cfg'],windows[r['window']],r['seq'],*[int(r[k])for k in ('start','frames','qp')],mm(r['ref_rate']),mm(r['rate']),effect(100*(int(r['bits'])/int(r['ref_bits'])-1)),*[int(r[k])for k in ['ref_bits','bits','header']],*[mm(r[k])for k in 'yuv']]for r in q],[19,9,10,23,9,9,8,16,15,15,15,15,12,13,13,13],2)
 x.save()
if __name__=='__main__':make()
