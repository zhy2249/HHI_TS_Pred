from eight import *
from compress8 import methods,encode
def judge(write=True):
 old={r['label']:r for r in tab7('catalog')};recs=[]
 def persist(k,v):
  if write:save8(k,v)
  else:assert tab8(k)==[{i:str(x)for i,x in u.items()}for u in v],k
 for label,v in by(tab8('ctc'),lambda r:r['label']).items():
  assert len(v)==44 and len({q['decoder']for q in v})==1
  recs.append(dict(experiment='SIR-D6-08-R1',label=label,identity=v[0]['identity'],host=old['Edge4'if label in methods else label]['model'],edge=old['Edge4'if label in methods else label]['extension'],selector=sha(work8/(label+'.dat')) if label in methods else '',reader=v[0]['decoder'],points=len(v),frames=sum(int(q['checked'])for q in v),anchor='Current',kind='frozen replay + native decode'if label in methods else 'prior verified records',scope='LB7 32f / RA C 33f',qp='22 27 32 37',scheme=sha(pub8/'frozen.json')))
 persist('catalog',recs)
 meta={r['label']:r for r in tab7('memory7')};money=[];sizes=[]
 for label in ['567','Fold16','Edge4','Proj1','Proj4']:
  record=meta.get(label,meta['Edge4'])
  selector=98;state=256;obj=int(record['object']);size=0;base=22235
  if label in methods:
   a=methods[label];params,state=encode(a[0]);selector=len(params);assert params==(work8/(label+'.dat')).read_bytes()and state==a[1]
   v=[u for u in tab8('match_check')if u['label']==label]
   obj=int(v[0]['object']);size=int(v[0]['filter'])
  fixed=base+int(record['net'])-98+selector
  if label=='567':fixed=base;selector=state=0
  sizes.append(dict(label=label,base=base,weights=0 if label=='567'else int(record['fixed']),cal=0 if label=='567'else int(record['cal']),border=0 if label=='567'else int(record['added']),selector=selector,fixed=fixed,counters=state,other_history=0 if label=='567'else int(record['history'])-256+int(record['drift'])+int(record['entry']),upper=0 if label=='567'else int(record['front']),object_extra=0 if label=='567'else obj,selector_obj=size))
 persist('memory',sizes)
 cost={r['label']:r['fixed']for r in sizes}
 curves={(r['label'],r['scope']):-float(r['bd_611_pct'])for r in tab8('bd_summary')if r['ref']=='Current'}
 tm={(q['label'],q['cfg']):float(q['timepct'])-100 for q in tab8('time_summary')}
 for s,c in [('LB7','LB'),('RAC','RA')]:
  for k in ['567','Edge4','Proj1','Proj4']:
   a=curves[k,s];b=curves['567',s];d=tm[k,c];e=tm['567',c]
   money.append(dict(cfg=c,label=k,rate=-a,near=3-a,time=100+d,over=d,model=cost[k],value_time=100*a*e/(b*d),value_fixed=100*a*cost['567']/(b*cost[k]),budget_time=100+e*a/b,budget_bytes=cost['567']*a/b,limit3_time=100+3*e/b,limit3_bytes=cost['567']*3/b))
 persist('value567',money)
 q=[]
 for label in methods:
  for c in ('LB','RA'):
   for ref in ('Current','567','Edge4','A4'):
    a=[float(r['bd_611_pct'])for r in tab8('bd')if r['label']==label and r['ref']==ref and r['cfg']==c]
    loo=[mean(a[:j]+a[j+1:])for j in range(len(a))]
    q.append(dict(label=label,cfg=c,ref=ref,n=len(a),avg=mean(a),lo=min(loo),hi=max(loo),win=sum(t<0 for t in a)))
 persist('stability',q)
 for v in money:print(v['cfg'],v['label'],*[round(v[k],4)for k in ['rate','time','value_time','value_fixed','limit3_time','limit3_bytes']])
def intervention(write=True):
 a=tab8('ablation');assert len(a)==420
 b={(q['i'],q['label']):q for q in tab8('bvi_bits')}
 vals=[]
 for (i,label),z in by(a,lambda r:(r['i'],r['label'])).items():
  m=co[i];assert m['part']=='check'and len(z)==6
  d={int(r['mode']):r for r in z}
  assert d[0]['digest']==b[i,label]['rowhash']and abs(float(d[0]['cost'])-float(b[i,label]['nominal']))<.0001
  cost=lambda j:float(d[j]['cost'])
  f=lambda j,k:100*(cost(j)-cost(k))/int(m['bits'])
  vals.append(dict(i=i,label=label,cfg=m['cfg'],seq=m['seq'],qp=m['qp'],single=f(3,2),cycle=f(3,1),both=f(3,0),interaction=f(3,0)-f(3,2)-f(3,1),addcycle=f(2,0),over_cell=f(4,0),over_haar=f(5,0)))
 report0=report(vals,['single','cycle','both','interaction','addcycle','over_cell','over_haar'],['label'])
 for q in report0:
  x=[v for v in vals if q['label']==v['label']and q['cfg']==v['cfg']]
  q.update(wins_cell=sum(r['over_cell']>0 for r in x),wins_haar=sum(r['over_haar']>0 for r in x))
  print(q['label'],q['cfg'],*[round(q[k],6)for k in ['single','cycle','both','interaction','over_cell','over_haar','wins_cell','wins_haar']])
 for t,d in [('ablate_points',vals),('ablate_summary',report0)]:
  if write:save8(t,d)
  else:assert tab8(t)==[{k:str(v)for k,v in q.items()}for q in d]
if __name__=='__main__':judge();intervention()
