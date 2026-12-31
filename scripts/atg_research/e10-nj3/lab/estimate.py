from dev import *
def evaluate(g,stage):
 data=get(stage+str(g))
 plan=meta/f'eval{stage}{g}.list';detail=root/'work'/f'cost{stage}{g}.csv'
 put(plan,''.join(t['name']+'\n'for t in data))
 run([root/'bin/estimate',g,root/'raw',meta/f'bvi{g}.list',plan,detail],root,'measure_'+stage+str(g),6)
 x=rows(detail);base=idx([q for q in x if q['variant']in ('Base','Ref')],'case','part','variant')
 sums=cc.Counter()
 for r in x:
  if r['variant']=='Base':sums[r['case']]+=int(r['n'])
 v=[];w=[]
 for t in data:
  f,cap,bits,rows0=model(t['name']);a0=[sum(1 for r in rows0 if r[j+1])for j in range(ntag[g])]
  z=dict(name=t['name'],f=f,variant=t['variant'],n=t['n'],cap=cap,bits=bits,weight_B=int(t['n'])*bits*8,active=' '.join(map(str,a0)),shared=sum(sum(k!=0 for k in r[1:5])>1 for r in rows0),opposite=sum(min(r[1:5])<0 for r in rows0),trail=int(any(inv[g][r[0]]['trail']for r in rows0)),extra=sum(inv[g][r[0]]['gate']=='E'for r in rows0))
  for phase,tag in [('0','fit'),('1','val')]:
   for cfg in cfgs:
    rates=[r for r in x if r['cfg']==cfg and r['dev']==phase and r['variant']==t['name']]
    weight=lambda r:max(.40,min(2.5,math.sqrt(120000./sums[r['case']])))
    den=sum(weight(r)*int(r['n'])for r in rates)
    orig=lambda r,ref:float(base[r['case'],r['part'],ref]['bits'])
    delta=lambda rs,ref:sum(weight(r)*(float(r['bits'])-orig(r,ref))for r in rs)*1e6/den
    z[tag+cfg]=delta(rates,'Ref');z[tag+cfg+'_raw']=delta(rates,'Base')
    z[tag+cfg+'_reads']=sum(int(r['reads'])*int(r['n'])/int(r['kept'])for r in rates)/sum(int(r['n'])for r in rates)
    for j in range(ntag[g]):
     subset=[r for r in rates if int(r['part'])==j]
     w.append(dict(name=t['name'],f=g,part=j,phase=tag,cfg=cfg,delta=delta(subset,'Ref'),vs_raw=delta(subset,'Base')))
  z['score']=.35*(z['valLB']+z['valRA'])+.3*max(z['valLB'],z['valRA'])
  v.append(z)
 write(tables/f'{stage}{g}_summary.csv',v);write(tables/f'{stage}{g}_tasks.csv',w)
 for z in sorted(v,key=lambda q:q['score']):log(g,z['variant'],z['active'],z['trail'],*[round(z[h])for h in ('fitLB','fitRA','valLB','valRA','score')])
def dev():
 for g in priority:
  f=tables/f'dev{g}.csv'
  while not f.exists():
   if 'Traceback'in (root/'log/dev').read_text():raise RuntimeError('earlier error')
   time.sleep(2)
  for t in get('dev'+str(g)):
   if t['variant']=='Private' and t['policy']!='-1':
    # The first disjoint job accidentally invoked the all-ones preset. Retain it for audit,
    # and train the true exclusive-support control before evaluation.
    h=root/'work/initial';h.mkdir(exist_ok=True)
    for s in ('','.json'):
     p0=models/(t['name']+s);p0.rename(h/p0.name)
    q=runset(g,'dev',6);write(f,q)
  evaluate(g,'dev')
 write(tables/'dev_training.csv',sum([get('dev'+str(g))for g in priority],[]))
for_main=__name__=='__main__'
if for_main:dev()
