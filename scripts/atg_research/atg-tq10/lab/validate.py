from exits import *
from choose import apply
PICKS={'X1':'full_G','X2':'full_strict','X3':'inner_J','Xfree':'full_F','Xbroad':'broad_J'}
def calc(h,p,plan,**opts):
 n=len(h);v=exits(h,p,P0[:0],**opts)[:,0];y=v.copy();zc=v.copy()
 default=v.copy()
 a=np.zeros((n,3),'i4');switch=np.zeros(n,'i4')
 for gr,t,j,k,q in plan['rows']:
  mask=index(h,plan['grid'])==gr
  a[mask]=[j,k,q];switch[mask]=t
  z=exits(h[mask],p[mask],np.array([[j,k,q]],'i4'),**opts)[:,1,:]
  y[mask,t]=z[:,t];zc[mask]=z;default[mask,t]=1.e60
 return v,y,zc,default,switch,a
def evalmain(i):
 h,p,o=sheet(i);r=points()[i-6];sc=100/int(r['whole_bits'])
 score=lambda x:x.sum()*sc
 ix=np.arange(len(h));plans={t['name']:t for t in js(out/'exits.json')}
 eff=[];sens=[];gates=[];fixed=[]
 for nm,ref in PICKS.items():
  plan=plans[ref];v,y,zz,off,s,rot=calc(h,p,plan)
  a=v.min(1);new=y.min(1);diff=a-new;raw=zz.min(1)
  f=v[ix,s];k=y[ix,s];backup=off.min(1);fired=k<backup;used=f<backup
  margin=f-backup
  assert np.allclose(diff,np.maximum(0,backup-k)-np.maximum(0,backup-f))
  eps=lambda w:1-np.clip(w-a,0.,1.)
  room=eps(k)-eps(f);F=room*(~used)
  fee=24 if r['cfg']=='LB'else 48
  first=h[:,7]==0
  intr=h[:,4]>0
  after=np.where(used,k,backup)
  fixedprice=np.minimum(a,raw+1);flag=a-np.minimum(a,raw)-1
  eff.append(dict(i=i,method=nm,blocks=len(h),bits=r['whole_bits'],delta=diff.sum(),gain=score(diff),reserve=score(diff)-fee*sc,plus=score(diff.clip(0)),loss=score(diff.clip(max=0)),first=score(diff[first]),later=score(diff[~first]),intra=score(diff[intr]),inter=score(diff[~intr]),always=score(a-raw),free=score(a-np.minimum(a,raw)),bitBoth=score(flag),onlyChanged=score(a-fixedprice),oldClass=score(a-after),reselect=score(after-new),wins=int(sum(diff>1e-7)),loses=int(sum(diff< -1e-7)),exposures=int(fired.sum()),oldCount=int(used.sum()),newAccess=score(F),totalAccess=score(room),both0=int(sum(np.maximum(f,backup)-a<=1)),both1=int(sum(np.maximum(k,backup)-a<=1)),swapIn=int(sum(fired&~used)),swapOut=int(sum(~fired&used)),swing=score(np.maximum(0,1-abs(backup-k))-np.maximum(0,1-abs(backup-f)))*.5))
  if nm not in ['X2','X1','X3']:continue
  for cap in [0,.125,.25,.5,1.,2.,4.,8.,1.e80]:
   ii=margin<=cap;v0=a-np.where(ii,new,backup)
   gates.append(dict(i=i,method=nm,cap=cap,trigger=ii.sum(),total=len(v0),prop=ii.mean(),repeat=int(np.minimum(h[ii,2]+1,rot[ii,1]+1).sum()),columns=int(np.minimum(h[:,2]+1,16).sum()),allcols=int((h[:,2]+1).sum()),gain=score(v0),miss=score(diff-v0)))
  for key,opts in [('occ',{}),('post',dict(field=1)),('source',dict(field=2)),('mixed',dict(field=3)),('flat',dict(kind=1)),('smooth',dict(kind=2)),('low',dict(rho=.75)),('high',dict(rho=1.25))]:
   b,d,_,rest,j,_=calc(h,p,plan,**opts)
   m0=b.min(1);ma=d.min(1);v1=d[ix,j];vp=rest.min(1)
   sens.append(dict(i=i,method=nm,fee=key,gain=score(m0-ma),plus=score((m0-ma).clip(0)),loss=score((m0-ma).clip(max=0)),active=int((v1<vp).sum()),**{'charge'+str(x):score(m0-np.minimum(v1+x,vp))for x in [.01,.025,.05,.1,.25]}))
 for plan in js(out/'proposals.json'):
  q=apply(h,p,o,plan);z=exits(h,q,P0[:0])[:,0];b=exits(h,p,P0[:0])[:,0]
  a=b.min(1);g=a-z.min(1);num=plan['name']
  old=sweep(h,p,o,P0[:0])[:,0];arm=sweep(h,q,o,P0[:0])[:,0]
  assert np.allclose(a,old[:,0])and np.allclose(z.min(1),arm[:,0])
  fixed.append(dict(i=i,scheme=num,gain=score(g),access=score((old[:,1]-a).clip(0,1)-(arm[:,1]-a).clip(0,1)),relative=score((old[:,1]-a).clip(0,1)-(arm[:,1]-arm[:,0]).clip(0,1)),both0=int(sum(old[:,1]-a<=1)),both1=int(sum(arm[:,1]-a<=1))))
 return eff,sens,gates,fixed
groups={'fit':ids('learn'),'select':ids('select'),'LBheld':ids('eval')[:-1],'RAheld':ids('eval')[-1:],'LB21':[int(r['i'])for r in points() if r['cfg']=='LB'],'RA5':[int(r['i'])for r in points() if r['cfg']=='RA']}
def summary(r):
 outa=[]
 for k,ii in groups.items():
  for m in PICKS:
   x=[a for a in r if a['i']in ii and a['method']==m]
   total=lambda field:sum(float(row[field])for row in x)
   outa.append(dict(scope=k,method=m,points=len(ii),tu=int(total('blocks')),**{field:total(field)/len(ii)for field in ['gain','reserve','first','later','intra','inter','plus','loss','always','free','bitBoth','onlyChanged','oldClass','reselect','newAccess','totalAccess','swing']},pooled=100*total('delta')/total('bits'),**{field:int(total(field))for field in ['both0','both1','exposures','oldCount','wins','loses','swapIn','swapOut']}))
 save('summary',outa)
 for a in outa:
  if a['method']=='X2'or a['scope']=='LBheld':
   print(a['scope'],a['method'],np.round([a[q]for q in ['gain','reserve','plus','loss','free','oldClass','reselect','newAccess','swing']],6))
if __name__=='__main__':
 with ProcessPoolExecutor(5)as e:q=list(e.map(evalmain,range(6,32)))
 for k,r in zip(['points','stress','gate','matched'],zip(*q)):save(k,sum(r,[]))
 summary(sum([t[0]for t in q],[]))
