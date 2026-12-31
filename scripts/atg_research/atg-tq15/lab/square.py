from direction import *
def batch(i,allnz=False):
 t,ac=old(i);p,W,H,L,Q,I,sbt,T,ns,sc,r,nz=t.T
 ep=~np.unpackbits(np.load(data/f's{i}.npz')['pred'])[:len(ac)].astype(bool)
 use=np.ones(len(t),bool) if allnz else (sbt==0)&(T==0)&(ns==0)
 key=W*1024+H
 locs=np.where(use)[0]
 order=list(dict.fromkeys(key[locs]));oid=np.concatenate([locs[key[locs]==k]for k in order])
 rank=np.full(len(t),-1,int);rank[oid]=np.arange(len(oid))
 pos=np.repeat(rank,nz);valid=pos>=0;j,n,s,y,d,e,sg=ac[valid].T;pos=pos[valid]
 P,W,H,L,Q,I,sbt,T,ns,sc,r,nz=t[oid].T
 end=np.cumsum(L+1)-1;c=np.arange(end[-1]+1)
 u=np.repeat(np.arange(len(oid)),L+1);idx=c-(end-L)[u]
 off=end[pos]-L[pos]+j
 o=np.zeros(len(u),'i4');o[off]=(n+1)//2*sg
 val=np.zeros(len(u),'i4');val[off]=sg*y
 degree=np.zeros(len(u),'i4');degree[off]=n
 free=np.zeros(len(u),bool);free[off]=ep[valid]
 g=np.ldexp(sc.astype(float),-r);w=(W*H/1024)/(.57*2.**((Q+.25)/3))*100/bits(i)
 if not allnz:
  X,O,l,weight,*_=inp(i)
  assert np.array_equal(o,O)and np.array_equal(l,L) and np.allclose(weight*100/bits(i),w)
  a=np.load(data/f'errors{i}.npz')['v'].astype(float)
  raw=X-val;err=a[:,0];post=a[:,1]
 else:
  err=np.zeros(len(u));err[off]=sg*d
  post=np.zeros(len(u));post[off]=sg*e
  raw=err.copy()
 return dict(i=i,h=H,wid=W,nz=nz,g=g[u],w=w[u],j=idx,u=u,end=end,L=L,p=P,I=I,T=T,n=degree,y=val,o=o,ep=free,err=err,raw=raw,post=post,allnz=allnz)
def field(b,span=4,clip=1,rawonly=0):
 j=b['j'];y=b['o'];ep=b['ep'];ori=np.sign(y)
 C=ori*np.minimum(b['n'],clip)
 if rawonly:C=C*ep
 if span in (2,4,5,6):
  xy=stencil(4,4)[0];idx=xy[:,0]+4*xy[:,1]
  inv=np.argsort(idx)
  T=b['u'];g0=(b['L']//16+1);off=(np.cumsum(g0)-g0)[T]+j//16
  a=np.zeros((int(g0.sum()),16),'i4');a[off,idx[j%16]]=C
  a=a.reshape(-1,4,4)
  if span==2:r=a[:,[1,0,3,2],:]*a[:,:,[1,0,3,2]]*a[:,[1,0,3,2],:][:,:,[1,0,3,2]]
  else:
   aa=a@a.transpose(0,2,1)
   if span==4:
    r=aa@a-((a*a).sum(1,keepdims=True)+(a*a).sum(2,keepdims=True)-a*a)*a
   else:
    r=np.zeros_like(a)
    for x in (1,2,3):
     for m in (1,2,3):
      if span==5 and (x!=1 or m!=1):continue
      if span==6 and (x!=2 or m!=2):continue
      B=np.arange(4)^x;D=np.arange(4)^m
      r+=a[:,B,:]*a[:,:,D]*a[:,B,:][:,:,D]
  return r.reshape(-1,16)[off,idx[j%16]]
 res=np.zeros(len(j),int)
 for W,H in np.unique(np.array([b['wid'],b['h']]).T,axis=0):
  ids0=np.where((b['wid']==W)&(b['h']==H))[0]
  xy=stencil(int(W),int(H))[0];idx=xy[:,0]+W*xy[:,1]
  loc=np.flatnonzero((b['wid'][b['u']]==W)&(b['h'][b['u']]==H));p=b['u'][loc]-ids0.min()
  a=np.zeros((len(ids0),W*H),'f8')
  a[p,idx[j[loc]]]=C[loc]
  if span==8 and W>=8 and H>=8:
   a=a.reshape(-1,H//8,8,W//8,8).transpose(0,1,3,2,4).reshape(-1,8,8)
  else:a=a.reshape(-1,H,W)
  t=(a@a.transpose(0,2,1))@a-((a*a).sum(1,keepdims=True)+(a*a).sum(2,keepdims=True)-a*a)*a
  if span==8 and W>=8 and H>=8:t=t.reshape(-1,H//8,W//8,8,8).transpose(0,1,3,2,4)
  res[loc]=t.reshape(-1,W*H)[p,idx[j[loc]]]
 return res
def one(i):
 b=batch(i);r=[];m=b['n'];w=b['w'];g=b['g']
 for seg in (2,4,6,8,32):
  for clip in (1,3):
   for only in (0,1):
    p=field(b,seg,clip,only)
    for label,point in [('all',m>=0),('zero',m==0),('one',m<=2),('active',m>0)]:
     q=point&(p!=0);f=w[q];k=g[q]
     for name,y in [('raw',p[q].astype(float)),('sign',np.sign(p[q]))]:
      W=f@((k*y)**2);E=np.array([f@(b[t][q]*y*k)for t in ['raw','err','post']])
      gamma=E[1]/max(W,1e-15)
      r.append(dict(i=i,span=seg,clip=clip,only=only,tag=label,form=name,n=q.sum(),active=pct(i,q.sum()),M=W,X=E[0],D=E[1],F=E[2],alpha=gamma,g=E[1]*gamma,post=2*E[2]*gamma-W*gamma*gamma))
 return r
if __name__=='__main__':
 ii=ids('learn')
 with ProcessPoolExecutor(3)as ex:r=list(ex.map(one,ii))
 write('square',sum(r,[]));z=[]
 for t in zip(*r):
  a=t[0];m=lambda k:np.mean([s[k]for s in t]);alpha=m('D')/max(1e-12,m('M'))
  z.append((m('D')*alpha,a['span'],a['clip'],a['only'],a['tag'],a['form'],alpha,2*m('F')*alpha-m('D')*alpha))
 for only in [0,1]:
  for a in sorted([u for u in z if u[3]==only],reverse=True)[:9]:print(a[1:6],np.round([a[0],a[6],a[7]],6))
