from escort24 import *
def select(t,cols,value,count):
 a,b=t[:2];z=basis('sum')
 mat=np.zeros((D+7,D+7));rhs=np.zeros(D+7)
 for j in range(1,8):
  p=np.eye(D+7,D);p[D+j-1,0]=1
  mat+=p@a[j]@p.T;rhs+=p@(b[j]-a[j]@z*value)
 h=mat+np.diag(80+.001*mat.diagonal())
 use=[*range(D,D+7)]
 steps=[]
 def loss(ids):return rhs[ids]@np.linalg.solve(h[np.ix_(ids,ids)],rhs[ids])
 for k in range(count):
  c=[u for u in cols if u not in use]
  L=np.linalg.solve(h[np.ix_(use,use)],h[np.ix_(use,c)])
  gain=((rhs[c]-L.T@rhs[use])**2)/(h.diagonal()[c]-np.sum(L*h[np.ix_(use,c)],axis=0))
  use.append(c[np.argmax(gain)])
  if k+1 in (8,12,16,24,32):
   for step in range(2):
    for i in range(7,k+1+7):
     prev=use.pop(i)
     avail=[u for u in cols if u not in use]
     L=np.linalg.solve(h[np.ix_(use,use)],h[np.ix_(use,avail)])
     gain=((rhs[avail]-L.T@rhs[use])**2)/(h.diagonal()[avail]-np.sum(L*h[np.ix_(use,avail)],axis=0))
     use.insert(i,avail[np.argmax(gain)])
   assert len(set(use))==len(use)
   steps.append(sorted(use[7:]))
 return steps
def plans(t,v):
 all=list(range(16,128));drop={79,83,87,88,122,123,127}
 simple=[i for i in range(64,128)if i not in drop]
 noexp=[i for i in simple if i not in [66,74,75,120,121,124,125,126]]
 specs=[('all',all),('bare',simple),('fix',noexp),('cheap',sets['cheap'])]
 for name,cols in [('all',all),('bare',simple),('fix',noexp)]:
  ids=select(t,cols,1/16,32)
  specs.extend([(name+str(len(s)),s)for s in ids])
 return specs
def deploy(save=True):
 t=load24('train');v=load24('select');fields=plans(t,v)
 a=[];w=[]
 for n,c in fields:
  for rate in [1/16,1/32,None]:
   q,x=fit(t,c,value=rate)
   par=np.zeros(136);par[c]=x[:-8];par[128:]=x[-8:];w.append(par)
   a.append(dict(id=len(a),layout=n,n=len(c),theta=x[-1],fit=sum(metric(t,q)),estimate=sum(metric(v,q)),fields=' '.join(str(j)for j in c)))
  if save:print(n,len(c),round(a[-3]['estimate'],5),round(a[-1]['theta'],5),round(a[-1]['estimate'],5))
 if save:
  save24('supply',a)
  with (work24/'prior.float').open('wb')as f:f.write(np.asarray(w,'<f4').tobytes());f.flush();os.fsync(f.fileno())
 return a,w
if __name__=='__main__':deploy()
