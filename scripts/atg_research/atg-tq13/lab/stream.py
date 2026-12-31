from dataset import *
def arrays(i):
 t,A=old(i);j,n,s,y,d,e,sg=A.T
 fr,W,H,L,Q,I,sbt,mt,nt,S,r,K=t.T
 u=np.repeat(np.arange(len(K)),K)
 h=np.ldexp(S.astype(float),-r)
 w=(W*H/1024)/(.57*2.**((Q+.25)/3))*100/bits(i)
 m=(n+1)//2;start=np.cumsum(K)-K;end=start+K-1
 pos=np.arange(len(u));first=pos==start[u];last=pos==end[u]
 gap=np.where(first,-1,np.roll(j,1)-j-1);prev=np.where(first,-1,np.roll(n,1));nxt=np.where(last,-1,np.roll(n,-1))
 lowgap=np.where(last,-1,j-np.roll(j,-1)-1)
 def acc(a):
  z=np.r_[0,np.cumsum(a)];return z[pos]-z[start[u]]
 # verify the DQ state and nominal reconstruction
 a=acc((j%2==0)*(m%2))%2;b=acc((j%2==1)*(m%2))%2
 assert np.array_equal(s,np.where(j%2,a+2*b,b+2*a)) and np.array_equal(y,center(n,h[u]))
 # States defined by a zero/nonzero update on each scan position
 curr=np.maximum.accumulate(np.where((m>=2)|first|(gap!=0),pos,0))
 ph=np.maximum.accumulate(np.where((m>=2)|first,pos,0))
 lag=np.maximum.accumulate(np.where((m>=2)|first|(gap!=0),pos,0))
 alarm=(~first)&(gap==0)&(m[np.maximum(0,np.roll(curr,1))]>=2)
 odd=acc(m%2);carry=acc(m//2)%2
 R={'std':np.zeros_like(j),'T':carry,'C':(odd//2)%2,'A':acc(m)//2%2,'K':acc(m>0)%2,'B':s//2,
    'act':alarm.astype(int),'pop':(gap==0).astype(int),'large':((gap==0)&(prev>=3)).astype(int),
    'near':((gap>=0)&(gap<3)).astype(int),'lastBig':(prev>=3).astype(int),
    'seen':((acc(m>=2)>0)).astype(int),'run':((gap==0)&(prev>=2)).astype(int),
    'prev3':np.where(gap==0,np.minimum(3,prev),0),'gap3':np.minimum(3,np.maximum(0,gap)),
    'future':((lowgap==0)&(nxt>=3)).astype(int),
    'sym':(gap==0).astype(int)+2*(lowgap==0).astype(int),
    'tri':np.where(gap==0,np.minimum(3,prev),0)+4*np.where(lowgap==0,np.minimum(3,nxt),0),
    'suffix':np.where(last,0,np.minimum(nxt,3)),
    'density':np.minimum(3,4*K[u]//(L[u]+1)),'excess':np.minimum(3,(np.add.reduceat(m,start)[u]-K[u])*2//K[u])}
 return t,A,u,first,R,h,w
def rows(i,keep=False):
 t,A,u,first,R,h,w=arrays(i)
 j,n,s,y,d,e,sg=A.T
 fr,W,H,L,Q,I,sbt,mt,nt,S,r,K=t.T
 tests={}
 for scope in [0,1,2]:
  k=np.minimum(7,n-1)
  if scope==1:k=k+8*(first.astype(int)+2*I[u])
  if scope==2:k=k+8*(np.searchsorted([0,3,15],j)+4*first+8*I[u])
  for m,z in R.items():
   k0=k*16+z
   size=2048
   samples=np.stack([np.bincount(k0,x,minlength=size)for x in [w[u]*h[u]**2,w[u]*h[u]*d,w[u]*h[u]*e]])
   tests[m,scope]=samples
 np.savez(cache/f'cells{i}.npz',**{a+str(b):v for (a,b),v in tests.items()})
 return tests if keep else list(tests)
def coeff(a,floor=0):
 w,b,c=a
 return np.where(b*c>0,np.sign(b)*np.minimum(abs(b),abs(c))/np.maximum(1e-14,w+floor),0.)
def stat(a,t):
 w,b,c=a;return np.array([(2*b*t-w*t*t).sum(),(2*c*t-w*t*t).sum()])
def summary(keys,ii):
 q=[]
 def get(ii):
  return np.mean([np.stack(list(np.load(cache/f'cells{i}.npz').values()))for i in ii],0)
 x=get(ids('learn'));y=get(ids('select'))
 for (k,w),a,b in zip(keys,x,y):
  t=coeff(a)
  g=stat(a,t);v=stat(b,t)
  q.append(dict(tag=k,scope=w,cells=int((a[0]>0).sum()),fit=g[0],post=g[1],lower=(a[0]*t**2).sum(),sel=v[0],out=v[1]))
 write('scout',q)
 for r in sorted([z for z in q if z['scope']==1],key=lambda x:-x['sel']):
  print(r['tag'],np.round([r[k]for k in ['fit','post','lower','sel','out']],5))
if __name__=='__main__':
 ii=ids('learn','select')
 with ProcessPoolExecutor(3)as ex:cols=list(ex.map(rows,ii))
 summary(cols[0],ii)
