from events import *
def savejson(f,v):
 write(f,json.dumps(v,sort_keys=True,separators=(',',':'))+'\n')
def routeid(X,cols):
 if not cols:return np.zeros(len(X),np.int32)
 return (X[:,cols]@(1<<np.arange(len(cols),dtype='i4'))).astype(np.int32)
def byleaf(key):
 if len(key):
  order=key.argsort(kind='stable')
  for arr in np.split(order,np.flatnonzero(np.diff(key[order]))+1):yield int(key[arr[0]]),arr
def findgate(X,T,W,depth=4,mode='slope'):
 # one global gate question at each depth, moments in double precision
 path=[];labs=[np.zeros(len(X),dtype='i4')]
 for l in range(depth):
  value=np.zeros(X.shape[1]);eff=np.zeros_like(value)
  for k,i in byleaf(labs[-1]):
   if len(i)<55:continue
   A=X[i].astype(float);w=W[i];mass=w.sum()
   if mass<=0:continue
   mean=A.T@w/mass;A-=mean;d=T[i]-(T[i]@w)/mass
   h=mass*mean*(1-mean);v=A.T@(w*d)
   if mode=='mean':
    value+=v*v/(h+mass*.004+1);continue
   # Current full linear fit, estimate residual cross slopes in a diagonal metric
   G=(A.T*w)@A
   beta=np.linalg.solve(G+np.eye(len(h))*(.001*mass+2),v)
   res=d-A@beta
   E=(A.T*(w*res))@A
   d0=h+.007*mass+2
   val=np.sum((E**2)/d0[:,None],axis=0)*mass/d0
   value+=val
  value[path]=-np.inf;b=int(np.argmax(value))
  if value[b]<1e-8:break
  path.append(b);labs.append(labs[-1]+np.left_shift(X[:,b].astype('i4'),l))
 return path
def moments(X,t,w):
 m=w.sum()
 a=X.astype(float);q=w@a/m;b=w@t/m
 a-=q;y=t-b
 G=(a.T*w)@a;S=a.T@(w*y)
 return m,q,b,G,S,np.dot(w*y,y)
def orth(G,s,k):
 h=G.copy();z=s.copy();which=[]
 for i in range(k):
  norm=h.diagonal().copy();peak=z*z/(norm+1e-9);peak[which]=-1
  j=int(peak.argmax())
  if peak[j]<1e-7:break
  which.append(j)
  u=h[:,j].copy();u/=np.sqrt(norm[j]);z-=u*(z[j]/np.sqrt(norm[j]))
  h-=u[:,None]*u[None,:]
 return which
def direct(mm,lists,k,bits):
 m,q,b,G,s,energy=mm
 if k==0 or not lists:return int(np.rint(b)),[],[],0
 pos=np.array(lists[:k]);h=G[np.ix_(pos,pos)]+np.eye(len(pos))*(.00028*m+.65)
 z=s[pos];coef=np.linalg.solve(h,z)
 if bits==0:bb=np.rint(coef).clip(-127,127).astype(int);shift=0
 else:
  cap=(1<<bits)-1;scales=2**np.arange(7)
  values=np.clip(np.rint(coef[None,:]/scales[:,None]),-cap,cap)*scales[:,None]
  for _ in range(2):
   for i in range(len(pos)):
    pred=values[:,i]+(z[i]-values@h[i])/h[i,i]
    values[:,i]=np.clip(np.rint(pred/scales),-cap,cap)*scales
  loss=(values*(values@h-2*z)).sum(1)
  shift=int(loss.argmin());bb=values[shift].astype(int)
 intercept=round(b-q[pos]@bb)
 return intercept,pos[bb!=0].tolist(),(bb[bb!=0]>>shift).tolist(),shift
def rowfit(mom,k,bb):
 m,_,_,H,z,_=mom;columns=orth(H+np.eye(len(H))*(m*.00028+.65),z,k)
 return direct(mom,columns,k,bb)
def rend(r,cols):
 b,mask,coef,lev=r
 return [int(b),[cols[k] for k in mask],[int(q) for q in coef],int(lev)]
def score_rows(X,cols,m):
 gate,rows=m
 re={v:i for i,v in enumerate(cols)}
 ids=routeid(X,[re[v]for v in gate])
 out=np.zeros(len(X),np.int32)
 for label,i in byleaf(ids):
  b,idx,coef,shift=rows[label];out[i]=b
  if idx:out[i]+=(X[np.ix_(i,[re[j]for j in idx])]@np.array(coef,dtype='i4'))<<shift
 return out
def design(n,groups,typ='slope',mix=0.,modelspec=None,cap=176000):
 if modelspec is None:
  modelspec={0:[(0,0),(16,3),(96,0)],2:[(0,0),(12,3),(24,4),(96,0)],3:[(12,3),(20,3)],4:[(0,0),(8,2),(12,3),(20,3),(28,4),(112,0)],5:[(12,3),(20,3),(112,0)]}
 names={f'{n}{d}v{k}b{b}':{}for d,pairs in modelspec.items() for k,b in pairs};info=[];test=[]
 pathdir=work/'drafts';pathdir.mkdir(exist_ok=True)
 for g in groups:
  data=Events(g,'fit',cap);goal=data.soft(mix)
  dev=Events(g,'dev',95000,41053)
  for mid,t0,mask in roster(g):
   loc=np.flatnonzero(data.mode==mid);cols=inputs(g,mask);X=data.select(mid,cols,loc)
   Xv=dev.select(mid,cols);choice=dev.mode==mid
   wt=data.curve[loc];T=goal[loc];H=dev.curve[choice]
   rnd=np.random.default_rng(45781+g*120+mid)
   field=np.sort(rnd.choice(len(loc),min(len(loc),46000),replace=False))
   path=findgate(X[field],T[field],wt[field],max(modelspec),typ)
   info.append(dict(prefix=n,group=g,mode=mid,task=t0,mask=mask,n=len(loc),pool=len(cols),gates=' '.join(str(cols[k])for k in path),meaning=' | '.join(simple(g,cols[k])for k in path)))
   for d,choices in modelspec.items():
    gate=path[:d];id0=routeid(X,gate);mid0=f'{g}_{mid}'
    for k,b in choices:names[f'{n}{d}v{k}b{b}'][mid0]=[[cols[i]for i in gate], [[int(np.rint(T@wt/wt.sum())),[],[],0] for _ in range(1<<len(gate))]]
    for label,idx0 in byleaf(id0):
     mom=moments(X[idx0],T[idx0],wt[idx0]);mass,q,int0,G,s,_=mom
     pathx=orth(G+np.eye(len(G))*(.00028*mass+.65),s,max(k for k,b in choices))
     for k,b in choices:
      names[f'{n}{d}v{k}b{b}'][mid0][1][label]=rend(direct(mom,pathx,k,b),cols)
    for k,b in choices:
     tag=f'{n}{d}v{k}b{b}';d0=score_rows(Xv,cols,names[tag][mid0])
     cls=dev.cfg[choice];wv=dev.w[choice];yv=dev.y[choice];tv=dev.d[choice]
     new=loss(prob(dev.raw[choice],d0),yv);base=dev.b[choice];old=dev.ref[choice]
     for c in [0,1]:
      u0=cls==c;w=wv[u0]
      if not len(w):continue
      test.append(dict(model=tag,group=g,mode=mid,cfg=c,pop=sum(w),old=w@(base-old)[u0],saved=w@(base-new)[u0],org=H[u0]@(tv[u0].astype(float)**2),err=H[u0]@((tv[u0]-d0[u0]).astype(float)**2)))
  print(n,g,'done',flush=True)
 for name,item in names.items():savejson(pathdir/(name+'.json'),item)
 save(f'gates_{n}',info);save(f'pilot_{n}',test)
def report_pilot(n):
 print('training/development',n)
 for name,x in by(get('pilot_'+n),lambda x:x['model']).items():
  arr=[]
  for sl in [[7,6,19],[3,4,5]]:
   sub=[v for v in x if int(v['group'])in sl]
   arr.extend([round(100*sum(float(r['saved']) for r in sub if r['cfg']==c)/sum(float(r['old'])for r in sub if r['cfg']==c),1)for c in ['0','1']])
   arr.append(round(100*(1-sum(float(r['err'])for r in sub)/sum(float(r['org'])for r in sub)),1))
  print(name,*arr)
if __name__=='__main__':
 if sys.argv[1]=='S':design('S',core)
 if sys.argv[1]=='M':design('M',core,'mean',modelspec={2:[(0,0),(12,3),(96,0)],4:[(0,0),(12,3),(20,3),(112,0)]})
 report_pilot(sys.argv[1])

