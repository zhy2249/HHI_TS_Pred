from report import *
import cells as x
from cells import sheet,impact,pct
def tm(q):return pct(q,6 if q!=''and float(q)>103 else 13)
def val(q):return round(float(q),4)if q!=''else '—'
def txt(n):return byname[real(n)]['id']
def make():
 dd,tt,key,access,res=data()
 def rate(a,b,w,c):return dd[real(a),real(b),w,c]['bd_611_pct']
 def sec(n,c):return tt.get((real(n),'Current',c),{}).get('ratio','')
 def qrow(g):
  q=qlabel(g);a=[key[q,c]for c in cfgs]
  return [q,tags[g],txt(q),txt('Full-'+q),int(a[0]['tables']),int(a[0]['weight_B']),*[impact(t[h])for h in ['solo','last_Full']for t in a],*[tm(t['time_pct'])for t in a],*[val(t['last_pp'])for t in a]]
 sheet('01 分族总览','11 个语法族的收益和成本','BQMall、Johnny 主窗等权。单开对 Current，末加对 386 去掉本族。负 BD-rate 节码。单开时间以 Current 为 100%，末加时间为 Current 的百分点。Q12 无附加预测，按恒等路径列值。',['族','内容','单开宏','去一宏','表数','权值 B','LB 单开','RA 单开','LB 末加','RA 末加','LB 时间','RA 时间','LB 末加 pp','RA 末加 pp'],[qrow(g) for g in F],[9,27,10,10,8,11]+[14]*8,2)
 ctx=['Full','N','Q','Empty','N+SetA','N+SetB','N+SetC','N+SetD','Full-Q18','Full-Q17','SetA','SetB','SetC','SetD']
 v=[]
 for n in ctx:
  z=byname[n];b='N'if z['base']else'Empty'
  v.append([n,z['id'],z['n'],z['weight_B'],*[pct(rate(n,'Current','main',c))for c in cfgs],b,*[pct(rate(n,b,'main',c))if n!=b else '—' for c in cfgs],*[impact(rate(n,'Full','main',c))if (n,'Full','main',c)in dd and n!='Full'else '—'for c in cfgs],*[tm(sec(n,c))for c in cfgs],*[val(res[n,c]['per_regular'])for c in cfgs]])
 sheet('02 组合收益','完整、六项、Q 与四种组合','N 指 386 的 N1～N6。Empty 只保留公共路径与实验标识。对 386 正值为放弃的收益。每常规位仅计模型权值读取。',['模式','宏','表数','权值 B','LB 对 Current','RA 对 Current','增量参照','LB 增量','RA 增量','LB 对 386','RA 对 386','LB 时间','RA 时间','LB 读表','RA 读表'],v,[19,9,10,12,17,17,14]+[14]*8,1)
 v=[]
 for g in F:
  n=qlabel(g)
  for c in cfgs:
   r=key[n,c]
   v.append([n,c,*[impact(r[k])for k in ['solo','same_header','add_N','last_Q','last_Full','remove']],int(r['wins']),int(r['ties']),pct(r['nominal_saved'])])
 sheet('03 归因','相同权值，不同参照','名义节省为概率费用，正值表示节省。其他收益列为实际短窗整数重放，负值表示节省。胜点和同码量均以末加为准。',['族','配置','单开','同标识','在 N 之后加','在 Q 中末加','在 386 中末加','从 386 移除','胜点 /8','平点 /8','名义节省'],v,[11,10]+[16]*6+[12,12,15],2)
 v=[]
 for g in F:
  n=qlabel(g)
  for c in cfgs:
   r=key[n,c];v.append([n,c,int(r['events']),int(r['active']),pct(r['freq']),int(r['reads']),val(r['mean']),int(r['peak']),val(r['per_bin']),pct(r['load_share']),int(access[str(g),c]['changed'])])
 sheet('04 访存','每个语法族的实际访问','出现次数含 Q12。调用频率为查表预测调用次数占全部常规 bin 的比例。单次平均按本族实际调用计算。份额按 Q 的全部权值读取计算。',['族','配置','出现次数','调用次数','调用频率','总读表','平均每次','峰值','平均每常规位','Q 访问份额','概率行改变'],v,[10,10,15,15,15,15,14,10,18,16,16],2)
 v=[]
 for q in get('decomp'):
  if q['scope'] not in ('LB7','LBC','LBE','RAC','main','hold','extra','later'):continue
  v.append([q['name'],q['syntax'],q['scope'],q['cfg'],*[impact(q[n])for n in ('solo','same_header','add_N','last_Q','last_Full','remove')],*[int(q[n])for n in ('wins','ties','points')]])
 sheet('05 扩展','按窗口和片源检查稳定性','LB7 和 RAC 分别取七片、四片 C 各一个位置，复用部分历史窗口。LBC、LBE 是 LB7 内两类。扩展口径不能重复加权。',['族','名称','范围','配置','单开','同标识','N 后加','Q 内末加','整模末加','移除','胜点','平点','总点'],v,[10,26,13,10]+[15]*6+[9]*3,2)
 v=[[r['trial'],r['ref'],r['cfg'],tm(r['ratio']),*[val(r[k])for k in ('delta_pp','round_low','round_high','jack_low','jack_high')],int(r['slower']),r['worst'],tm(r['peak'])]for r in get('timing')]
 sheet('06 解码时间','同核四轮交替','用时比按测试与参照直接相除。pp 为两者时间之差除以 Current 后乘 100。轮间和删一点为波动诊断，非置信区间。',['试验','参照','配置','用时比','差值 pp','最低轮 pp','最高轮 pp','删一点低 pp','删一点高 pp','慢点 /8','最坏工作点','最坏比'],v,[18,18,10,15]+[15]*5+[11,42,15],2)
 v=[[a['trial'],a['ref'],a['cfg'],a['case'],int(a['core']),*[round(float(a[k]),6)for k in ('seconds','anchor_s','current_s')],tm(a['ratio']),val(a['delta_pp'])]for a in get('elapsed')]
 sheet('07 逐点计时','各 QP 和片源的时间','每点主程序四轮，Current、Full、Empty 各轮重复两次。Current 为重训练版本，Previous 是原 NJ3 程序，Internal 是本版读 Current 流。',['试验','参照','配置','用例','核','测试秒','参照秒','Current 秒','时间比','差值 pp'],v,[17,18,10,41,8,13,13,14,15,12],2)
 v=[[q['name'],int(q['id']),q['sps'],q['role'],int(q['base']),q['q']or'—',int(q['nQ']),int(q['n']),int(q['weight_B'])] for q in get('modes')]
 sheet('08 开关','独立工程 TypeDef.h 开关','JVET_BJUT_NJ3_MODE 默认 386。Q12 单开为 0，Full-Q12 为 386，Q-Q12 为 456，N+Q12 为 457。主工程旧模式保持兼容。',['名称','宏值','SPS','类型','含 N','附加 Q 族','Q 表数','总表数','权值 B'],v,[21,9,13,12,8,59,10,11,12],2)
 for table,note in [('direct','09 分量'),('curves','10 逐片四点')]:
  use=[z for z in get(table) if z['trial']!=z['ref']and (table=='direct'or z['scope'] in ('main','hold','extra','later'))]
  v=[[q['trial'],q['ref'],q['scope'],q['cfg'],q.get('seq',q.get('count')),*[pct(q[k])for k in led.BD],int(q['wins']),int(q['ties'])]for q in use]
  sheet(note,'Y、U、V 与 6∶1∶1','每行由四个 QP 的两条曲线直接计算。曲线固定重建，负值节省。',['试验','参照','窗口','配置','片名或片数','Y','U','V','6∶1∶1','胜点','平点'],v,[17,17,12,10,21]+[15]*4+[9,9],2)
 Z=get('qp_mean')
 cells={}
 for q in Z:
  if q['trial']==q['ref']:continue
  key0=q['trial'],q['ref'],q['scope'],q['cfg']
  cells.setdefault(key0,{})[q['qp']]=q['bd_611_pct']
 v=[[*k,*[impact(q[str(t)])for t in (22,27,32,37)]]for k,q in cells.items()]
 sheet('11 QP 敏感性','单点替换诊断','该列仅替换对应 QP，其余点使用本行参照。每列均为四点重算的加权 BD-rate，不能相加。',['试验','参照','窗口','配置','QP22','QP27','QP32','QP37'],v,[18,18,13,10,16,16,16,16],2)
 v=[[q['name'],int(q['id']),q['cfg'],q['window'],q['seq'],int(q['start']),int(q['frames']),int(q['qp']),int(q['ref_bits']),int(q['bits']),int(q['header']),val(q['ref_rate']),val(q['rate']),*[val(q[k])for k in 'yuv']]for q in get('points')]
 sheet('12 逐点码量','Current 和整数重放结果','ref 为同点 Current。固定重建，PSNR 共用。所有速率单位 kbps，图像质量单位 dB。',['试验','宏','配置','窗口','片名','起点','帧数','QP','ref bit','测试 bit','信令 bit','ref kbps','测试 kbps','Y','U','V'],v,[17,8,9,10,22,9,9,8,14,14,11,15,15,13,13,13],2)
 v=[[z['cfg'],int(z['f']),z['ctx'],int(z['events']),pct(z['nominal'])]for z in get('detail')]
 sheet('13 族内线索','上下文统计    /    后续拆分依据','只分摊名义码长，正值节码。单位为各工作点相对 Current 总码量的百分比。未对单个上下文另做独立试验。',['配置','族号','上下文集合','事件数','名义节省'],v,[11,12,41,17,18],2)
 x.save()
if __name__=='__main__':make()
