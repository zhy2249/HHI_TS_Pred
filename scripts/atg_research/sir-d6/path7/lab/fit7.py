from seven import *
import numpy as np
sources=['parent','sibling','prev','left','above','ref1','ref2','subtree','geometry']
models=['presence','truth','surprise','all','share1','share4','innovation']
def fit():
 G=49;D=G*3
 x=np.fromfile(w7/'gram7.raw',np.float64).reshape(len(sources),G,D+1,D)
 records=[]
 a=[]
 for k,r in enumerate(sources):
  g=x[k,:,D,:];v=x[k,:,:D]
  H=v+v.transpose(0,2,1);H[:,np.arange(D),np.arange(D)]*=.5
  assert np.isfinite(H).all() and (np.diagonal(H,axis1=1,axis2=2)>=0).all()
  # Positive penalty is the same for all ordered path summaries.
  B=H+np.eye(D)[None,:,:]*48
  layer=[]
  for m in range(len(models)):
   if m in (4,5):
    rank=1 if m==4 else 4
    # Shared subspace built from the pooled curvature; refit each row there.
    L=np.linalg.cholesky(B.mean(0))
    scale=np.sqrt(np.maximum(1,np.trace(B,axis1=1,axis2=2)))
    P=np.linalg.solve(L,g.T).T/scale[:,None]
    _,s,vt=np.linalg.svd(P,full_matrices=False)
    A=np.linalg.solve(L.T,vt[:rank].T)
    w=np.linalg.solve((A.T@B)@A,(g@A)[...,None])[:,:,0]@A.T
   else:
    which=([0],[0,1],[0,2],[0,1,2],None,None,[2])[m]
    iv=np.concatenate([np.arange(j*G,j*G+G)for j in which])
    w=np.zeros_like(g)
    w[:,iv]=np.linalg.solve(B[:,iv][:,:,iv],g[:,iv,None])[:,:,0]
   est=(g*w).sum(-1)-.5*(w[:,:,None]*H*w[:,None,:]).sum((1,2))
   assert np.isfinite(w).all()
   layer.append(w)
   records.append(dict(source=r,model=models[m],est_bits=est.sum()/np.log(2),nonzero=(abs(w)>1e-7).sum(),max_coeff=np.abs(w).max()))
  a.append(layer)
 save7('fit7',records)
 f=w7/'coef7.raw'
 with f.open('wb')as h:np.array(a,np.float64).tofile(h);h.flush();os.fsync(h.fileno())
 print('map',sha(f))
def collect():
 arr=[]
 for z in tab7('eval7'):
  v=co[z['i']];assert v['part']=='select'
  m=models[int(z['mode'])];s=sources[int(z['src'])]
  assert int(z['events'])<=int(v['regular'])+int(v['ep'])
  arr.append(dict(i=z['i'],model=m,source=s,cfg=v['cfg'],seq=v['seq'],qp=v['qp'],gain=100*float(z['saved'])/int(v['bits']),cover=100*int(z['events'])/(int(v['regular'])+int(v['ep'])),flips=100*int(z['changed'])/(int(v['regular'])+int(v['ep'])),ideal=100*float(z['ideal'])/int(v['bits']),path=100*float(z['base'])/int(v['bits'])))
 save7('points7',arr)
 q=report(arr,['gain','cover','flips','ideal','path'],['source','model'])
 for r in q:
  g=[v for v in arr if all(v[k]==r[k]for k in ['model','source','cfg'])]
  r.update(win=sum(z['gain']>0 for z in g),low=min(v['gain']for v in g),high=max(v['gain']for v in g))
 save7('roll7',q)
 x={(v['source'],v['model'],v['cfg']):v for v in q}
 for s in sources:
  for c in ('LB','RA'):
   print(s,c,round(x[s,'all',c]['cover'],2),*[round(x[s,k,c]['gain'],5)for k in models])
if __name__=='__main__':fit() if len(sys.argv)==1 else collect()
