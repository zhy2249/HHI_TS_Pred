from dataset import *
import sys
def mat(i):
 if i>=6:
  t,a=old(i)
  p,W,H,L,Q,I,sbt,T,nt,scale,shift,nz=t.T
  j,n,s,y,d,e,sg=a.T
  w=(W*H/1024)/(.57*2.**((Q+.25)/3));h=np.ldexp(scale.astype(float),-shift)
  o=np.repeat(np.arange(len(nz)),nz);m=(n+1)//2
  assert np.array_equal(center(n,h[o]),y)
  ep=~np.unpackbits(np.load(data/f's{i}.npz')['pred'])[:len(o)].astype(bool)
 else:
  x,q,L,w,h,p,I,T,N=inp(i);u,end,idx=coords(L);a=np.flatnonzero(q);o=u[a];j=idx[a];m=abs(q[a]);sg=np.sign(q[a])
  a1=np.r_[0,np.cumsum((abs(q)%2)*(idx%2==0))];b1=np.r_[0,np.cumsum((abs(q)%2)*(idx%2==1))]
  a2=(a1[end[o]+1]-a1[a+1])%2;b2=(b1[end[o]+1]-b1[a+1])%2
  s=np.where(j%2==0,b2+2*a2,a2+2*b2);n=2*m-s%2;y=center(n,h[o])
  d=x[a]*sg-y;e=d.copy()
  metas=np.load(data/f'size{i}.npz')['meta'].astype(int);W=np.zeros(len(L),int);H=W.copy();W[metas[:,0]]=metas[:,2];H[metas[:,0]]=metas[:,3]
  assert np.all(W*H==N)
  ep=np.zeros(len(o),bool)
 nz=np.bincount(o);starts=np.r_[0,np.cumsum(nz)[:-1]];first=(j==L[o])
 assert np.all(nz>=1)
 return locals()
def sum0(u,x):return np.bincount(u,x)
def group(b):
 o=b['o'];K=b['nz'];n=b['n'];p=b['p'];Q=b['I'];z=b['L'];w=b['W'];h=b['H']
 return dict(all=K>0,inter=Q==0,intra=Q!=0,first=p==0,later=p!=0,K1=K==1,K2=(K>=2)&(K<5),K5=(K>=5)&(K<16),K16=(K>=16)&(K<32),K32=K>=32)
def directions(b):
 j,n,s,m,sg,first=[b[x] for x in ['j','n','s','m','sg','first']]
 return dict(level=np.minimum(4,n),unit=(m==1),all=n>0,head=first,dc=(j==0),ac=(j!=0),fine=(n==1),coarse=(n==2),odd=1-2*(j%2),phase=1-2*(s%2),raw=sg,low=j<4,large=m>=2,tangent=first.astype(float)-1/b['nz'][b['o']])
def project(i):
 b=mat(i);a=[];o=b['o'];w=b['w'];d=b['d'];e=b['e'];h=b['h']
 for name,m in directions(b).items():
  m=m.astype(float)
  m2=sum0(o,m*m);v=sum0(o,d*m);q=sum0(o,e*m)
  ok=m2>1e-8;z=np.sqrt(w/np.maximum(1e-8,m2))*v;y=np.sqrt(w/np.maximum(1e-8,m2))*q
  for tag,sel in group(b).items():
   picked=sel&ok
   if not picked.any():continue
   t=z[picked];back=y[picked]
   # exact minimum risk two-center split of projected errors under common price
   n0=len(t);idx=np.argsort(t);x=t[idx];axis=np.arange(1,n0)
   base=t.mean()**2
   s=np.cumsum(x);L=s[:-1]/axis;R=(s[-1]-s[:-1])/(n0-axis)
   score=(axis*L*L+(n0-axis)*R*R)/n0
   loc=score.argmax() if len(score)else 0;dual=score[loc] if len(score)else base
   a.append(dict(i=i,name=name,part=tag,n=n0,mse=np.mean(t**2),mean=np.mean(t),postMean=np.mean(back),complement=dual-base,netPair=pct(i,n0*(dual-1)),netDiff=pct(i,n0*(dual-base-1)),fixed=pct(i,n0*base),clair=pct(i,t@t),mirror=pct(i,n0*(np.mean(abs(t))**2-1)),later=pct(i,n0*(np.mean(np.sign(t)*back)*2*np.mean(abs(t))-np.mean(abs(t))**2-1))))
 return a
if __name__=='__main__':
 ii=list(range(4))+ids('learn') if 'all'not in sys.argv else list(range(32))
 with ProcessPoolExecutor(3)as ex:r=list(ex.map(project,ii))
 write('project',sum(r,[]))
 for who in [[0,1,2,3],ids('learn')]:
  for dim in ['all','K1','K2','K5','K16','K32']:
   q=[x for v in r for x in v if x['part']==dim and x['i']in who]
   amounts=[]
   for tag in sorted(set(x['name']for x in q)):
    z=[y for y in q if y['name']==tag]
    amounts.append((tag,np.mean([k['complement']for k in z]),sum(k['netPair']for k in z)/len(who),sum(k['netDiff']for k in z)/len(who)))
   print(len(who),dim,' '.join('%s %.3f %.3f %.3f'%t for t in sorted(amounts,key=lambda u:-u[1])[:4]))
