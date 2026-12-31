from base import *
from freeze import one,two as prior_two
from extend import extra
from peer import extra as peers
two=prior_two+extra+peers
common={0,1,2,3,4,5,6,9,10,13,14}
regions=['块划分','合并模式','跳过模式','末非零位置','系数幅值','分量残差与联合色度','预测与运动','变换量化与滤波控制','残差及系数编码']
cases0=get('cases')
ct=ctcs()
av=idx(get('availability'),'case')
def pools(r,branch):
 if branch=='full':
  if r['window']in ('main','extra'):return [r['window'],'both']
  return []
 return [r['window'],'grid',*r['pools'].split()]
def summary(rows):
 def f0(key):return mean(float(q[key])for q in rows)
 x=f0('parent');y=f0('saving');z=f0('old_active')
 m=dict(points=len(rows),base508=f0('base508'),parent=x,saving=y,change=y-x,retained=100*y/x,old_active=z,new_active=f0('new_active'),ret_active=100*f0('new_active')/z,better=sum(q['change']>1e-9 for q in rows),worst=min(q['change']for q in rows),best=max(q['change']for q in rows),kl=f0('kl'),identical=f0('identical'))
 return m
def assess():
 books=get('valid0')+get('valid2')+get('valid8')+get('valid9')
 proto=idx(get('d1'),'case')
 orig=idx(get('baseline'),'case','group')
 details=idx(books,'method','case_id','group')
 stats=[];units=[];points=[];perseq=[];perqp=[]
 assert len(details)==len(one+two)*(64*len(common)+36*8)
 naux=0
 for plan in one+two:
  ncfg=co.defaultdict(list);div=co.defaultdict(list);task=co.defaultdict(list)
  for num,r in enumerate(cases0):
   case=r['case'];cfg=r['cfg'];den=int(r['ref_bits'])
   tag=proto[case,];full=av[case,]['full']=='1'
   for scope in (['full','common']if full else['common']):
    values=co.defaultdict(list)
    prior=delta=active=hits=kl=same=0
    for gi,ni in enumerate(families):
     bo=orig[case,str(gi)];s=float(bo['base'])-float(bo['bits']);prior+=s
     move=0
     if gi!=12 and(scope=='full'or gi in common):
      y=details[plan,str(num),str(gi)]
      assert int(y['n'])==int(bo['n'])==int(bo['loaded']) and abs(float(y['old'])-float(bo['bits']))<1e-6 and abs(float(y['base'])-float(bo['base']))<1e-6
      move=float(y['old'])-float(y['new'])
      hits+=int(y['n']);same+=float(y['exact']);kl+=float(y['kl']);active+=s;delta+=move
      if plan=='tI_F8':assert int(y['n'])==float(y['exact'])and abs(move)<1e-8
     values[ni].append((100*s/den,100*move/den))
    assert abs(100*prior/den-float(tag['baseline567']))<1e-7 and den==int(tag['current_bits'])
    p0=dict(method=plan,scope=scope,case=case,cfg=cfg,window=r['window'],seq=r['seq'],qp=int(r['qp']),ref_bits=den,base508=float(tag['baseline508']),parent=100*prior/den,saving=100*(prior+delta)/den,change=100*delta/den,old_active=100*active/den,new_active=100*(active+delta)/den,active_bins=hits,kl=100*kl/den,identical=100*same/hits)
    p0['retained']=100*p0['saving']/p0['parent']
    points.append(p0)
    for part in pools(r,scope):
     ncfg[scope,part,cfg].append(p0)
     if part in ['main','extra','both','LB7','RAC']:div[scope,part,cfg,p0['qp']].append(p0)
     if scope=='full':
      for nm,meas in values.items():
       task[part,cfg,nm].append([sum(z)for z in zip(*meas)])
  for (scope,part,c),xs in ncfg.items():
   arr=by(xs,lambda r:(r['seq'],r['window']))
   for key,v in arr.items():
    assert sorted(q['qp']for q in v)==[22,27,32,37]
    if part in ['main','extra','hold','later']:perseq.append(dict(method=plan,scope=scope,window=part,cfg=c,seq=key[0],**summary(v)))
   stats.append(dict(method=plan,scope=scope,sample=part,cfg=c,**summary(xs)))
  for (scope,part,c,qp),xs in sorted(div.items()):perqp.append(dict(method=plan,scope=scope,sample=part,cfg=c,qp=qp,**summary(xs)))
  for (part,cfg,nm),v in sorted(task.items()):
   base,ch=map(mean,zip(*v));units.append(dict(method=plan,sample=part,cfg=cfg,id=nm,task=regions[int(nm[1:])-1],points=len(v),parent=base,saving=base+ch,change=ch,retained=100*(base+ch)/base if base>0 else''))
 save('efficiency',stats);save('perseq',perseq);save('perqp',perqp);save('estimates',points);save('tasks',units)
 for k in one+two:
  a=[next(r for r in stats if (r['method'],r['sample'],r['cfg'],r['scope'])==(k,l,c,b))for b,l,c in [('full','main','LB'),('full','main','RA'),('full','extra','LB'),('full','extra','RA'),('common','LB7','LB'),('common','RAC','RA')]]
  print(k,*(round(r['retained']if r['scope']=='full'else r['ret_active'],2)for r in a))
if __name__=='__main__':assess()
