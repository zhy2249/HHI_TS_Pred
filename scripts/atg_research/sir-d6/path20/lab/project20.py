from twenty import *
import numpy as np,math
D=56;T=37
def mats(part):
 files=tab20('stats_'+part);n=len(files)//74
 ids=[files[74*j]['i']for j in range(n)]
 assert set(ids)=={i for i,r in co.items()if r['part']==part}
 if part=='select':
  ref={v['i']:v for v in tab18('verified_select') if v['label']=='Wave18'}
  assert all(v['hash']==ref[v['i']]['digest']and abs(float(v['bits'])-float(ref[v['i']]['cost']))<1.e-7 for v in files if v['stream']=='0')
 M=np.memmap(work20/(part+'.mom'),mode='r',dtype='<f8').reshape(n,2,37,3250)
 assert M[:,:,31,0].min()>=0 and not np.any(M[:,:,31,-1])
 for i,row in enumerate(files):
  assert int(row['serial'])==i//74 and row['i']==ids[i//74]and int(row['task'])==i%37 and int(row['stream'])==(i//37)%2
  assert int(row['n'])==M[i//74,(i//37)%2,i%37,0]
 H=M[:,:,:,1:].reshape(n,2,37,57,57)
 assert np.max(abs(H[:,0,:,-1,-1]-H[:,1,:,-1,-1]))<1.e-8
 return ids,H,M[:,:,0,0]
def fit(M,features):
 x=np.eye(D)
 if features=='bias':B=x[:2]
 elif features=='shape':B=x[:8]
 elif features=='block':B=np.vstack([x[:2],x[40:]])
 elif features=='short':B=np.vstack([x[:2],x[24:40]])
 elif features=='current':B=np.vstack([x[:2],x[8:24]])
 elif features=='aggregate':B=np.vstack([x[:2],x[8:24]+x[24:40]])
 elif features=='both':B=np.vstack([x[:2],x[8:40]])
 elif features=='full':B=x
 else:raise ValueError(features)
 h=M[:,:D,:D]+np.tril(M[:,:D,:D],-1).transpose(0,2,1)
 z=M[:,-1,:D]
 H=B@h@B.T
 R=H+np.eye(len(B))*(64+.001*np.diagonal(H,axis1=1,axis2=2))[:,None,:]
 b=z@B.T
 w=np.linalg.solve(R,b[:,:,None])[:,:,0]
 out=w@B
 q=np.rint(64*out).astype('<i2')
 assert np.max(abs(out))<511
 return q,len(B)
def calc():
 i,H,_=mats('train');a=H.sum(axis=0)
 j,S,m=mats('select')
 fields=['bias','shape','block','short','current','aggregate','both','full']
 data=[];routes=[];arr=[]
 for code,idx in [('W',0),('R',1)]:
  for kind in fields:
   model,k=fit(a[idx],kind)
   clip=np.max(abs(model))
   tag=code+'_'+kind
   routes.append(dict(key=len(arr),mode=code,field=kind,tag=tag,columns=k,bytes=k*36*2,peak=int(clip)))
   arr.append(model)
   e=np.c_[model.astype(float)/64.,-np.ones(T)]
   for h,f in enumerate(j):
    for l,g in enumerate(['stock','blank']):
     A=S[h,l]
     loss=np.einsum('ij,ijk,ik->i',e,A+np.tril(A,-1).transpose(0,2,1),e)
     origin=A[:,-1,-1]
     id0=co[f];den=int(id0['bits'])
     unit=100*math.log(2)/8192/den
     assert loss.min()>-1.e-6
     data.append(dict(i=f,cfg=id0['cfg'],seq=id0['seq'],qp=id0['qp'],tag=tag,state=g,energy=origin.sum()*unit,unexplained=loss.sum()*unit,restored=(origin.sum()-loss.sum())*unit,**{'s'+str(t):unit*(origin[t]-loss[t])for t in range(T)}))
 with (work20/'projection.bin').open('wb')as f:f.write(np.array(arr).astype('<i2').tobytes());f.flush();os.fsync(f.fileno())
 z=report(data,['energy','unexplained','restored']+['s'+str(t)for t in range(T)],['tag','state'])
 for k in z:k['fraction']=100*k['restored']/k['energy']
 save20('plans',routes);save20('energy_points',data);save20('energy',z)
 for key,ls in by(z,lambda v:v['tag']).items():
  print(key,*[round(v['fraction'],2)for v in ls])
if __name__=='__main__':calc()
