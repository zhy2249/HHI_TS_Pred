from twentyone import *
import math
from statistics import median
new=['Sum21','Split21','Thin21','Share21']
def exposure(write=True):
 out=[];tasks=[];cases=[];counts=[]
 for tag,k,row,hashkey in [('check','i','bvi_bits','rowhash'),('ctc','cid','ctc','order')]:
  samples={(u[k],u['label']):u for u in tab21(row)}
  for i,z in by(tab21('exposure_'+tag),lambda v:v['i']).items():
   a={u['label']:u for u in z};origin=samples[i,'Current'];den=int(origin['bits'])
   assert set(a)=={'Wave18',*new}and len(a)==5
   base=dict(sample=tag,i=i,cfg=origin['cfg'],seq=origin['seq'],qp=origin['qp'])
   for n,h in [('Sum21','Wave18'),('Split21','Wave18'),('Thin21','Wave18'),('Share21','Wave18'),('Split21','Sum21'),('Share21','Thin21'),('Share21','Split21'),('Thin21','Sum21')]:
    v,w=a[n],a[h];u,ref=samples[i,n],samples[i,h]
    for mt,r in [(v,u),(w,ref)]:
     assert mt['digest']==r[hashkey]and mt['n']==r['events']
     assert abs(float(mt['cost'])-float(r['nominal']))<.0001
     assert mt['paths']==mt['write']==a['Wave18']['paths']and mt['active']==a['Wave18']['active']
    diff=lambda v,r,name:(float(r[name])-float(v[name]))*100./den
    t=lambda name:diff(v,w,name)
    c=lambda name:diff(u,ref,name)
    values={'t'+str(j):t('t'+str(j))for j in range(49)}
    assert abs(sum(values.values())-t('cost'))<1.e-7
    tasks.append(dict(**base,label=n,ref=h,**values))
    out.append(dict(**base,label=n,ref=h,nominal=t('cost'),first=t('first'),rest=t('cost')-t('first'),ep=t('ep'),reg=t('cost')-t('ep'),payload=c('payload'),file=c('bits'),bits=int(ref['bits'])-int(u['bits'])))
   g=lambda n:int(samples[i,n]['bits'])
   one=100*(g('Sum21')-g('Split21'))/den
   two=100*(g('Thin21')-g('Share21'))/den
   diff=two-one
   l=100*math.log((g('Share21')/g('Thin21'))/(g('Split21')/g('Sum21')))
   cases.append(dict(**base,full=one,reduced=two,interaction=diff,logratio=l))
   v=a['Split21']
   counts.append(dict(**base,n=v['n'],active=v['active'],paths=v['paths'],detail=v['detail'],unique=v['unique'],**{n:a[n]['changed']for n in new}))
 X={'phase_points':out,'interaction_points':cases,'exposure':counts}
 flds=['nominal','first','rest','ep','reg','payload','file']
 summary=report(out,flds,['sample','label','ref'])
 for r in summary:
  z=[u for u in out if all(u[t]==r[t]for t in ('cfg','sample','label','ref'))]
  r.update(win=sum(v['bits']>0 for v in z),tie=sum(v['bits']==0 for v in z),worst=min(v['file']for v in z),best=max(v['file']for v in z))
 X.update(phase=summary,phase_clips=report(out,flds,['sample','label','ref','seq']),phase_qp=report(out,flds,['sample','label','ref','qp']),interaction=report(cases,['full','reduced','interaction','logratio'],['sample']),roles=report(tasks,list(values),['sample','label','ref']))
 emit(X,write)
 return X
def emit(X,write):
 for k,l in X.items():
  if write:save21(k,l)
  else:assert tab21(k)==[{a:str(v)for a,v in r.items()}for r in l],k
def costs(write=True):
 X={};s=[];source={u['label']:u for u in tab18('memory')}
 cards={q['name']:q for q in tab21('cards')}
 s0={a['label']:a for a in tab18('catalog')};build=[]
 for k,z in by(tab21('ctc'),lambda v:v['label']).items():
  assert len(z)==44 and all(q['decoder']==z[0]['decoder'] and q['checked']==q['frames']for q in z)
  catalog=s0[k]if k not in new else None
  build.append(dict(label=k,identity=z[0]['identity'],reader=z[0]['decoder'],plan=sha(pub21/'frozen.json'),points=len(z),frames=sum(int(q['checked'])for q in z),status='fixed path, native'if k in new else'historical verified',weights=cards[k]['control']if k in new else catalog['model'],conditions=cards[k]['syntax']if k in new else''))
 X['catalog']=build
 for k in ('567','Sum512','Pair17','Wave18',*new):
  b=source[k].copy()if k not in new else source['Wave18'].copy()
  b.update(signs=0)
  if k in new:
   r=cards[k];objs={q['object']for q in tab21('exposure_ctc')if q['label']==k}
   assert len(objs)==1
   b.update(label=k,fixed=int(r['fixed']),base=int(r['base']),weights=(work21/r['mark']).stat().st_size+1645+108,object_extra=int(next(iter(objs))),signs=45 if r['form']=='2'else 0)
  assert int(b['fixed'])==sum(int(b[f])for f in ('base','weights','cal','border','selector','signs'))
  s.append(b)
 X['memory']=s
 count={k['label']:int(k['fixed'])for k in s}
 curves={(q['scope'],q['label']):-float(q['bd_611_pct'])for q in tab21('bd_summary')if q['ref']=='Current'}
 tm={(q['cfg'],q['label']):float(q['timepct'])for q in tab21('time_summary')}
 er=[]
 for cfg,scope in [('LB','LB7'),('RA','RAC')]:
  t0=tm[cfg,'567']-100;g0=curves[scope,'567']
  for k in ('567','Wave18',*new):
   g=curves[scope,k];t=tm[cfg,k]
   er.append(dict(cfg=cfg,label=k,bd=-g,bytes=count[k],time=t,unit_time=100*g*t0/(g0*(t-100)),unit_rom=100*g*count['567']/(g0*count[k]),goal_time=100+g*t0/g0,goal_rom=g*count['567']/g0))
 X['value567']=er
 stable=[]
 for (c,m,b),v in by([r for r in tab21('bd')if r['label']in new],lambda q:(q['cfg'],q['label'],q['ref'])).items():
  a=[float(r['bd_611_pct'])for r in v]
  loo=[mean(a[:i]+a[i+1:])for i in range(len(a))]
  stable.append(dict(cfg=c,label=m,ref=b,clips=len(a),avg=mean(a),lo=min(loo),hi=max(loo),wins=sum(t<0 for t in a)))
 X['stability']=stable
 waves=[]
 for cid,v in by(tab21('times'),lambda t:t['cid']).items():
  for m in new:
   a,b=[[float(r['cpu'])for r in v if r['label']==k and r['cycle']!='0']for k in [m,'Wave18']]
   assert len(a)==len(b)==7
   loo=[100*median(a[:i]+a[i+1:])/median(b[:i]+b[i+1:])for i in range(len(a))]
   waves.append(dict(cid=cid,seq=v[0]['seq'],cfg=v[0]['cfg'],qp=v[0]['qp'],label=m,pct=100*median(a)/median(b),faster=sum(q<t for q,t in zip(a,b)),lo=min(loo),hi=max(loo)))
 X['sensitivity']=waves
 emit(X,write)
 return X
def sections():
 rows=[]
 for k,v in [('Wave18',work18/'Read18Wave18'),('Line21',work21/'ReadLine21')]+[(k,work21/('Read21'+k))for k in new]:
  a=subprocess.check_output(['size','-A',v],text=True)
  amount=lambda p:sum(int(x.split()[1])for x in a.splitlines()if x.startswith(p))
  rows.append(dict(label=k,size=v.stat().st_size,code=amount('.text'),rodata=amount('.rodata'),sha=sha(v)))
 save21('sections',rows)
if __name__=='__main__':exposure();costs();sections()
