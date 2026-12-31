from twentyfive import *
import math,numpy as np
def load(part):
 rows=tab25('stem_'+part);ref={r['i']:r for r in tab25('sample_'+part)}
 assert all(ref[v['i']]['digest']==v['digest']and co[v['i']]['part']==part for v in rows)
 a=np.fromfile(work25/(part+'.stem'),'<f8').reshape(6,-1)
 assert a.shape==(6,3+6+384+4096)
 h=a[:,393:].reshape(6,64,64);c=a[:,9:393].reshape(6,6,64)
 assert sum(int(v['suffix'])for v in rows)==a[:,0].sum()
 return h,c,a[:,:9],100/math.log(2)/sum(int(co[v['i']]['bits'])for v in rows)
def objective(d,M):
 h,c,a,den=d
 e=np.sum(M*c[:,1],1)-a[:,4]
 f=np.einsum('ij,ijk,ik->i',M,h,M)-2*np.sum(M*c[:,0],1)+a[:,3]
 return (e-.5*f)*den
def solve(d,ids,alpha=.15,beta=0,prior=20,ridge=.0008):
 h,c,a,den=d;w=np.zeros((6,64))
 ids=np.array(ids);r=h[:,ids[:,None],ids]
 ix=np.arange(len(ids));r[:,ix,ix]+=prior+ridge*r.diagonal(axis1=1,axis2=2)
 z=np.linalg.solve(r,(c[:,0]+alpha*c[:,1]+beta*(c[:,2]-c[:,0]))[:,ids,None])[:,:,0]
 w[:,ids]=z
 return w
def rfit(d,head,events,k,alpha=.15):
 h,c,a,den=d;v=c[:,0]+alpha*c[:,1]
 H=h.copy()
 for i in range(6):H[i]+=np.diag(20+.0008*h[i].diagonal())
 S=np.array(head);E=np.array(events)
 side=H[:,E[:,None],E]
 C=np.linalg.solve(side,H[:,E[:,None],S]);B=np.linalg.solve(side,v[:,E,None])[:,:,0]
 sparse=H[:,S[:,None],S]-H[:,S[:,None],E]@C
 b=v[:,S]-(H[:,S[:,None],E]@B[:,:,None])[:,:,0]
 U=np.linalg.cholesky(sparse.sum(0))
 W=np.linalg.solve(sparse,b[:,:,None])[:,:,0]
 _,_,f=np.linalg.svd((W@U)*np.sqrt(a[:,1,None]),full_matrices=False)
 def coeff(x):return np.linalg.solve(x@sparse@x.T,(b@x.T)[:,:,None])[:,:,0]
 x=f[:k]@np.linalg.inv(U)
 for _ in range(10):
  u=coeff(x);dim=len(S)*k
  L=np.einsum('mi,mj,mab->iajb',u,u,sparse).reshape(dim,dim)
  x=np.linalg.qr(np.linalg.solve(L,(u.T@b).ravel()).reshape(k,-1).T)[0].T
 u=coeff(x);y=u@x
 w=np.zeros((6,64));w[:,S]=y;w[:,E]=B-(C@y[:,:,None])[:,:,0]
 return w,x,u
def plans():
 return dict(entry=list(range(16)),light=[0,1,2,3,4,5,6,7,8,9,10,11,12,14],simple=[0,2,3,5,6,10,11,12],old=list(range(16))+list(range(32,56)),wide=list(range(56)),recent=list(range(32)),lat=[0,1,2,3,5,6,8,10,11,12,14]+list(range(32,48)))
def analyze(save=True):
 t=load('train');v=load('select');rows=[];weights=[]
 for name,hs in plans().items():
  for use,e in [('curve',[56,57]),('log',[56]),('free',list(range(56,64)))]:
   for k in ([1,2,3,6]if use=='curve'else[6]):
    w=solve(t,hs+e)if k==6 else rfit(t,hs,e,k)[0]
    y=objective(v,w);z=objective(t,w)
    rows.append(dict(id=len(rows),head=name,query=use,rank=k,n=len(hs),train=z.sum(),dev=y.sum(),**{'t'+str(j+2):a for j,a in enumerate(y)}))
    weights.append(w)
    if save and use=='curve':print(name,k,round(sum(z),5),round(sum(y),5),round(y[0],5))
 if save:save25('projection',rows)
 return rows,weights
if __name__=='__main__':analyze()
