from dev import *
def main():
 spec={t['name']:t for stage in ['dev','second']for t in get(stage+'_training')}
 val={q['label']:q for key in ('pilot','second')for q in get(key+'_dev') if q['label']in spec}
 # Minimise balanced distortion under a single count and an optional no-history constraint.
 pool=[];best={}
 for a,s in val.items():
  if s['group']!='0' or a in ('devU6','vSU6'):continue
  for b,m in val.items():
   if m['group']!='1' or spec[b]['policy']!='2':continue
   n=int(s['n'])+int(m['n'])
   if n>56:continue
   hastrail=int(any(ntrail[u[0]]for l in (a,b)for u in unitlist(l)))
   lb=float(s['valLB'])+float(m['valLB']);ra=float(s['valRA'])+float(m['valRA'])
   loss=.35*(lb+ra)+.30*max(lb,ra)
   v=dict(s=a,m=b,ns=s['n'],nm=m['n'],n=n,trail=hastrail,LB=lb,RA=ra,loss=loss)
   pool.append(v)
   if n==56:
    for key in [('full',s['n'])]+([('fast',s['n'])]if not hastrail else[]):
     if key not in best or loss<best[key]['loss']:best[key]=v
 write(tables/'budgets.csv',sorted(pool,key=lambda q:q['loss']))
 a=[dict(pool=k[0],**v) for k,v in best.items()]
 write(tables/'frontier.csv',sorted(a,key=lambda q:(q['pool'],q['loss'])))
 out=[];series=[];mapping={}
 def add(k,description,s0,m0):
  a=[]
  for nm in (s0,m0):
   if nm not in spec:a.append(nm);continue
   if nm not in mapping:
    h=spec[nm];label=('S'if h['bank']=='0'else'K')+str(len(out)+1).zfill(2);mapping[nm]=label
    out.append((label,int(h['bank']),1,1,int(h['n']),int(h['policy']),h['pool'],int(h['smooth']),h['seed']))
   a.append(mapping[nm])
  series.append(dict(name=k,what=description,first=a[0],last=a[1],srcS=s0,srcM=m0))
 for ns in [26,28,30,32,34,36]:
  q=best['fast',str(ns)]
  add('M'+str(ns),'多任务，共享有符号系数',q['s'],q['m'])
 j=min(best.values(),key=lambda q:q['loss']);print('best',j,flush=True)
 h=min((r for r in pool if r['trail'] and r['n']==56),key=lambda q:q['loss'])
 add('Hist','允许 W1 额外历史',h['s'],h['m'])
 first=best['fast','30']['s']
 add('Equal','固定同址同向共享',first,'devHard26')
 add('Private','固定同址分给三个任务',first,'devPriv26')
 add('Mask','固定同址只开关',first,'devG26')
 add('Signed','固定同址有符号共享',first,'devM26')
 add('Solo','独立分配，地址重选',first,'vInd26')
 add('Pooled','同向共享，地址重选',first,'vEq26')
 add('C0','原 C 地址，共享重训','devC30','devC26')
 add('C1','原 C 地址，有符号共享','devC30','devCM26')
 add('C2','仅重训原 C 的后三项','R0','devCM26')
 add('Rear','仅后部联合训练','R0','devM26')
 add('PrM','保留 U6，仅改后三项','Pr0','devM26')
 add('Focus','仅重训首项',first,'R1')
 add('RefU','按 U6 字典重训','devU6','devM26')
 add('Wide','低正则化对照','vS30a','vM26a')
 add('Tight','高正则化对照','vS30b','vM26b')
 add('Fast','第二套无额外历史字典','vS30','vM26')
 # All metric selection and budget allocations precede any display of NJ2 evaluation results.
 write(tables/'design.csv',series);put(meta/'sources.json',mapping)
 put(meta/'lock.json',dict(rule='0.35(LB+RA)+0.30 max(LB,RA); physical count <=56',design=sha(tables/'design.csv'),frontier=sha(tables/'frontier.csv'),sources=sha(meta/'sources.json'),stage='before final weight refit and integer tests'))
 trainplans(out,'final')
 go('last',[(x[0],x[1])for x in out])
if __name__=='__main__':main()
