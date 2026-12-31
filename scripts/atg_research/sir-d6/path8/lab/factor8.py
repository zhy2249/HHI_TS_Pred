from eight import *
import numpy as np,itertools
D=21;P=D*(D-1)//2;T=50
pairs=list(itertools.combinations(range(D),2))
def matrix():
 q=np.fromfile(work8/'pairs8.raw',np.float64).reshape(2,T,P,4,2).sum(0)
 g=q[...,0];H=q[...,1]
 L=np.fromfile(work8/'screen8.raw',np.float64).reshape(2,T,D,64,2).sum(0)
 b=np.fromfile(work8/'bits8.raw',np.uint8).reshape(T,D)
 assert np.max(abs(H.sum(-1)-L[:,0,:,1].sum(-1)[:,None]))<1e-6
 mask=(np.arange(64)>>b[...,None])%2
 prior=(L[...,1]*mask).sum(-1)/np.maximum(1e-8,L[...,1].sum(-1))
 inv=np.array([1.,-1.,-1.,1.])/np.maximum(H,1e-20)
 inv[H.min(-1)<=0]=0
 R=inv/np.maximum(abs(inv).max(-1,keepdims=True),1e-12)
 Z=g/np.maximum(1.e-12,H)
 U=(g*R).sum(-1);I=(H*R**2).sum(-1)
 cross=U/np.maximum(1e-12,I)
 purity=(g*R).sum(-1)**2/np.maximum(1.e-12,2*I)
 M=(H*R)
 for s,t in ((0,1),(0,2),(1,3),(2,3)):assert abs(M[...,s]+M[...,t]).max()<1.e-7
 additive=Z-cross[...,None]*R
 assert abs((additive*np.array([1.,-1.,-1.,1.])).sum(-1)[H.min(-1)>0]).max()<1e-6
 out=np.concatenate((prior,R.reshape(T,-1)),axis=1)
 with (work8/'project8.dat').open('wb')as f:out.astype(np.float32).tofile(f);f.flush();os.fsync(f.fileno())
 save8('supports',[dict(t=t,pairs=P,**{'cells'+str(k):int((((H[t]>0).sum(-1))==k).sum())for k in range(5)},eligible=int((H[t].min(-1)>=48).sum()),largest_pure_bits=np.max(purity[t])/np.log(2))for t in range(T)])
 print('max residual',abs((M[...,0]+M[...,2])).max(), 'active',int((H.min(-1)>0).sum()), 'supported',int((H.min(-1)>=48).sum()))
 return q,H,b,prior,R
if __name__=='__main__':matrix()

def select():
 q,H,b,prior,R=matrix()
 v=np.fromfile(work8/'lag8.raw',np.dtype([('u','f8'),('total','f8'),('curv','f8'),('mag','f8'),('n','i4'),('padding','i4')])).reshape(77,T,D+P)
 # Ranking within each task by paired evidence on different positions of the same original substream.
 w=v['u'].sum(0)
 I=(H*R**2).sum(-1);G=(q[...,0]*R).sum(-1)
 ok=H.min(-1)>48
 candidates=[('binary',w[:,:D]),('cycle',np.where(ok,w[:,D:],-1.e20)),('static',np.where(ok,G*G/(I+48),-1.e20))]
 ranks=[];wire=np.zeros((T,3,4,16),np.float32)
 for m,(key,z)in enumerate(candidates):
  for t in range(T):
   order=list(np.argsort(-z[t]));chosen=[]
   select_features=set()
   for j in order:
    if z[t,j]<=0:continue
    if m and len(set(pairs[j])&select_features)>=2:continue
    if m:select_features.update(pairs[j])
    chosen.append(j)
    if len(chosen)==4:break
   for k,j in enumerate(chosen):
    if m:
     l,r=pairs[j];h=H[t,j];g=q[t,j,:,0];ss=R[t,j];total=h.sum()
     truth=g/h
     unit=I[t,j];proj=G[t,j]/unit
     shrink=min(h)/(min(h)+12.)
     pure=ss*proj*shrink
     add=shrink*truth-pure
    else:
     l=r=int(j);h=np.ones(4)
     ss=np.array([-prior[t,j],0.,0.,1-prior[t,j]])
     pure=np.zeros(4);add=np.zeros(4)
    rec=wire[t,m,k];rec[:4]=(l,r,b[t,l],b[t,r]);rec[4:8]=ss;rec[8:12]=pure;rec[12:]=add
    ranks.append(dict(t=t,kind=key,k=k,first=l,second=r,mask=int(b[t,l]),mask2=int(b[t,r]),rank=float(z[t,j]),minh=float(h.min())if m else 0,energy=float(G[t,j]**2/(I[t,j]+48)/2/np.log(2)) if m else 0))
 with (work8/'s8.bin').open('wb')as f:wire.tofile(f);f.flush();os.fsync(f.fileno())
 save8('pair_ranks',ranks)
 print('selected',[(k,len(a))for k,a in by(ranks,lambda u:u['kind']).items()])
 for a in ranks:
  if a['k']==0 and a['t']in [0,10,49]:print(a['kind'],a['t'],a['first'],a['second'],round(a['rank'],3),round(a['energy'],3))
if __name__=='__main__':select()
