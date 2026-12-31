from thirtyfive import *
import numpy as np
def costs(r):
 q=list(map(int,[r[f'k{j}']for j in range(8)]))
 a=int(r['regular']);n=sum(q);p=int(r['paths']);t=sum(q[1:]);h=q[0]+q[1];k=q[2]
 v=lambda z:z/a
 pct=lambda z:v(z)*100
 assert p==q[0]+int(r['inferred']) and t>=k
 assert n-p==t-int(r['inferred'])and n>=p and n>=t
 out=[]
 for tag in ('Radius34','Pool35','End35','Line35'):
  ref=tag=='Radius34';reuse=tag in ('End35','Line35');line=tag=='Line35'
  look=8*(q[1] if reuse else t)
  feeds=n*4 if ref else 3*p+(h+2*k if line else n+(p if tag=='End35'else 0))
  used=n if ref else h
  out.append(dict(part=r['part'],i=r['i'],cfg=r['cfg'],seq=r['seq'],qp=r['qp'],label=tag,coefficient=pct(n),path=pct(p),front=pct(h),second=pct(k),later=pct(t-q[1]),gtReads=v(look),gtTests=v(47*(q[1]if reuse else t)),vectors=v(feeds),allReads=v(look+feeds),savedReads=v(8*t+4*n-look-feeds),savedChecks=v(47*(t-q[1]))if reuse else 0.,predictions=pct(h if line else n),stateUpdates=pct(p if reuse else n),transitionComputes=pct(h+k if line else p if reuse else n),calibrations=pct(used),projectionCalls=pct(k if line else 0),lineUpdates=pct(t-q[1]-k if line else 0),maxRate=int(r['maxRun'])))
 return out
def source35():
 from ctc30 import points,origin
 allrows=[]
 for i,r in co.items():
  if r['part']!='select':continue
  allrows.append((r['part'],i,r,d5/'bvi'/i.zfill(3)/'sample.rich',work/'bvi'/i.zfill(3)/'fields.bin'))
 for r in points:allrows.append(('ctc',r['cid'],r,d5/'work'/(r['case']+'.rich'),origin(r)/'fields.bin'))
 out=[]
 for part,i,r,f,t0 in allrows:
  n=int(r['regular'])+int(r['ep'])
  a=np.memmap(f,mode='r',dtype='u1',shape=(n,42))
  b=np.memmap(t0,mode='r',dtype='u1',shape=(n,24))
  select=np.flatnonzero((a[:,9]==31)|((a[:,9]>=13)&(a[:,9]<=16)))
  v=b[select,16];y=a[select,8];assert v.min()==0 and v.max()<=7
  new=np.r_[True,(v[:-1]==7)|(y[:-1]==0)]
  assert np.all(v[new]<=1) and np.all(v[1:][~new[1:]]==v[:-1][~new[1:]]+1)
  assert np.all((v==0)==(a[select,9]==31))
  assert np.all((new&(v==1))==((b[select,17]>0)&(v==1)))
  assert np.all(np.diff(select)[~new[1:]]==1)
  h=np.bincount(v,minlength=8)
  lengths=np.diff(np.r_[np.flatnonzero(new),len(new)])
  out.append(dict(part=part,i=i,cfg=r['cfg'],seq=r['seq'],qp=r['qp'],regular=r['regular'],paths=len(lengths),inferred=int(np.sum(new&(v==1))),maxRun=int(lengths.max()),**{f'k{j}':int(jj)for j,jj in enumerate(h)}))
  del a,b
 return out
def stats(collect=False,save=False):
 if collect:save35('path_counts',source35())
 raw=tab35('path_counts');assert len(raw)==69
 off=tab35('assay_select')
 for v in raw:
  if v['part']=='select':
   x=next(w for w in off if w['i']==v['i']and w['id']=='0')
   assert x['paths']==v['paths']and x['implied']==v['inferred']
 rows=sum([costs(r)for r in raw],[]);roll=[]
 for (part,label,cfg),v in by(rows,lambda z:(z['part'],z['label'],z['cfg'])).items():
  groups=by(v,lambda r:r['seq'])
  stats={t:mean(mean(z[t]for z in vals)for vals in groups.values())for t in list(v[0])[6:-1]}
  roll.append(dict(part=part,label=label,cfg=cfg,points=len(v),clips=len(groups),**stats,peak=max(r['maxRate']for r in v)))
 if save:save35('operations',roll)
 assert tab35('operations')==[{k:str(v)for k,v in r.items()}for r in roll]
if __name__=='__main__':stats(True,True)
