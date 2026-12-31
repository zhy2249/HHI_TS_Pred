from linear24 import *
def geometry(m,common,private,decay=.001,prior=80.,start=1):
 h,g,base,c,n,d=m;A=[];V=[];omitted=[];offset=[]
 for j in range(start,8):
  r=h[j].copy()
  r+=np.diag(decay*r.diagonal()+prior)
  s=np.array(private,int);t=np.array(common,int)
  U=r[np.ix_(s,s)];B=r[np.ix_(s,t)];H=r[np.ix_(t,t)]
  x=np.linalg.solve(U,B);y=np.linalg.solve(U,g[j,s])
  A.append(H-B.T@x);V.append(g[j,t]-B.T@y)
  omitted.append(x);offset.append(y)
 return np.array(A),np.array(V),np.array(omitted),np.array(offset)
def profiles(t,common,private,k,decay=.001,prior=80.,start=1,steps=12):
 a,v,m,b=geometry(t,common,private,decay,prior,start);d=len(common);n=len(a)
 weight=np.sum(a,axis=0)
 C=np.linalg.cholesky(weight)
 raw=np.linalg.solve(a,v[:,:,None])[:,:,0]
 confidence=np.sqrt(np.trace(a,axis1=1,axis2=2))
 U,s,V=np.linalg.svd((raw@C)*confidence[:,None],full_matrices=False)
 x=V[:k]@np.linalg.inv(C)
 if k:
  for it in range(steps):
   H=x@a@x.T
   r=np.linalg.solve(H,(v@x.T)[:,:,None])[:,:,0]
   B=np.einsum('ti,tj,tab->iajb',r,r,a).reshape(k*d,k*d)
   z=np.linalg.solve(B,(r.T@v).ravel()).reshape(k,d)
   x=np.linalg.qr(z.T)[0].T
  u=np.linalg.solve(x@a@x.T,(v@x.T)[:,:,None])[:,:,0]
  cov=u@x
 else:cov=np.zeros_like(v);u=np.zeros((n,0))
 eff=np.zeros((8,D))
 eff[start:,common]=cov
 eff[start:,private]=b-(m@cov[:,:,None])[:,:,0]
 return eff,x,u
sets={
 'full':list(range(16,128)),
 'signal':list(range(64,128)),
 'cheap':[64,66,69,70,71,72,73,76,77,78,80,81,82,84,85,86,89,90,91,96,99,106,112,113],
 'thin':[64,66,69,70,76,80,81,84,85,86,90,112],
 'direct':[64,66,69,70,76,80,81,84,85,86,90,112,113,96,99,109],
 'recent':[64,66,69,70,76,80,81,90],
 'hidden':list(range(16,32)),
 'geometry':list(range(16,32))+[64,66,69,70,71,76,80,81,84,85,86,90,112,113]
}
axes={'default':[0,2,3,4,8],'min':[0,2,3,8],'est':[0,2,3,4,8,5,10],'fast':[0,1,3,4,8],'all':list(range(16)),'edge':[0,1,2,3,4,5,8,10,12]}
def sweep(save=True):
 t=load24('train');v=load24('select')
 info=[];weights=[]
 for name,common in sets.items():
  for base in (['default','edge','min','fast','est','all']if name in ('direct','thin','full','geometry')else ['default']):
   for k in range(4 if name in ('full','direct')else 3):
    w,x,y=profiles(t,common,axes[base],k)
    a=metric(t,w);b=metric(v,w)
    info.append(dict(id=len(info),source=name,control=base,rank=k,n=len(common),t=sum(a),v=sum(b),low=sum(b[:3]),high=sum(b[3:]),**{'stage'+str(j):b[j]for j in range(1,8)}));weights.append((w,x,y))
 for name in sets:
  g=[q for q in info if q['source']==name and q['control']=='default']
  best=max([q for q in info if q['source']==name],key=lambda r:r['v'])
  print(name,*[round(u['v'],5)for u in g],best['control'],round(best['v'],5))
 if save:save24('rank',info)
 return info,weights
if __name__=='__main__':sweep()
