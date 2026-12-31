from dataset import *
modes=np.array([0,8,10,11,12,13,14])
class Bank:
 def __init__(self,i,pool='all',raw=False):
  g=np.load(data/f'orbit{i}.npz');M=g['meta'].T
  k={'all':M[:,0]>0,'ori':M[:,14]==-1,'ends':M[:,14]<=0}[pool]
  self.M=M[k];self.i=i
  tu,W,H,Q,I,S,l,K,U,V,T,ib,nst,dc,src,branch,obs=self.M.T
  self.start=np.flatnonzero(np.r_[True,np.diff(tu)>0]);self.own=tu-1
  self.n=len(self.start);assert self.n==int(tu.max())
  D=(g['raw'if raw else 'dist'].T[k])/g['lam'][k,None];R=g['rate'].T[k]/32768.
  self.D=D;self.R=R
  self.J=D+R;self.orig=self.J[self.start,0];self.b=self.min(self.J[:,0])
  self.inc=self.b[self.own,None]-self.J
  self.lo=g['lo'].T[k];self.hi=g['hi'].T[k]
  self.l=l;self.S=S;self.U=U;self.V=V;self.T=T;self.K=K;self.I=I;self.size=W*H
  self.Q=Q;self.nz=np.abs(dc)
  self.src=src
  self.F=0 # use raw gains unless explicitly charged for identification
  assert np.all((U-V)%2==0) and np.all(((S&1)^(S>>1))==(U&1))
  # Number of odd levels modulo four, the implicit order of an odd branch.
  self.tags=dict(zero=S*0,S=S,parity=U%2,nz=K%4,occ=K%2,extra=(U-K)%4,pair=V%4,carry=(V//2)%2,mass=U%4,tail=((U-V)//2)%2,mix=S^(V//2%2*2))
 def min(self,x):return np.minimum.reduceat(x,self.start,axis=0)
 def mx(self,x):return np.maximum.reduceat(x,self.start,axis=0)
 def pc(self,v):return pct(self.i,np.sum(v))
 def get(self,z,a,b):
  ix=np.arange(len(z));cost=self.J[ix,z]
  choice=self.min(cost)
  j=self.start.size
  r=np.minimum.reduceat(np.where(cost==choice[self.own],ix,len(ix)),self.start)
  assert len(r)==j and np.all(self.J[r,z[r]]==choice)
  return self.pc(self.b-choice)
 def free(self,tag):
  h=self.tags[tag];n=int(h.max()+1)
  p=np.full((self.n,n,7),-1e20);np.maximum.at(p,(self.own,h),self.inc)
  return p
 def view(self,z):
  # same virtual state and test statistics for all contenders
  n=self.n;ix=np.arange(len(z));cost=self.J[ix,z]
  C=self.min(cost);r=np.minimum.reduceat(np.where(cost==C[self.own],ix,len(z)),self.start)
  b=self.min(self.J[:,0]);q=np.minimum.reduceat(np.where(self.J[:,0]==b[self.own],ix,len(ix)),self.start)
  assert np.all(self.J[r,z[r]]==C)
  gain=b-C
  return dict(gain=self.pc(gain),reference=self.pc(self.orig-b),D=self.pc(self.D[q,0]-self.D[r,z[r]]),R=self.pc(self.R[q,0]-self.R[r,z[r]]),fixed=self.pc(self.b-self.J[q,z[q]]),rechoose=self.pc(self.J[q,z[q]]-C),active=np.mean(z[r]!=0),changes=np.mean(q!=r),newmode=np.mean(z[q]!=z[r]),best0=self.pc(gain[z[r]==0]),changedClass=self.pc(gain[z[r]!=z[q]]),good=self.pc(np.maximum(gain,0)),bad=self.pc(np.minimum(gain,0)),lower=self.pc(self.lo[r,z[r]]-self.hi[q,0]),upper=self.pc(self.hi[r,z[r]]-self.lo[q,0]))
def envelope(b):
 # Only for shared readouts of <=4 values. Exact all functions into a seven-entry codebook.
 out1=[];allA=[]
 for tag in b.tags:
  p=b.free(tag);n=p.shape[1];F=np.max(b.inc,axis=1)
  z=np.array(list(it.product(range(7),repeat=n)))
  res=[];good=np.max(p,axis=2);low=np.min(p,axis=2);always=np.max(low,axis=1)
  # rows with only one live tag treated via addition; more than one measured jointly
  active=good>always[:,None]+1e-12
  nz=active.sum(1);sx=always.sum()
  v=np.where(active[:,:,None],np.maximum(0,p-always[:,None,None]),0)
  dense=v[nz>=2];sing=v[nz<2].sum(0)
  for k in range(0,len(z),40):
   u=z[k:k+40];a=sx+sing[np.arange(n),u].sum(1)
   if len(dense):
    best=np.zeros((len(dense),len(u)))
    for j in range(n):np.maximum(best,dense[:,j,u[:,j]],out=best)
    a+=best.sum(0)
   res.extend(a)
  vals=pct(b.i,np.array(res))
  win=z[vals.argmax()];val=b.get(win[b.tags[tag]],0,0);assert abs(val-vals.max())<1e-7
  out1.append(dict(i=b.i,tag=tag,width=n,pattern='-'.join(map(str,modes[win])),upper=val,interact=int(np.sum(nz>=2)),pixels=b.n,free=b.pc(b.mx(F)),constant=float(pct(b.i,b.mx(b.inc).sum(0)).max())))
  allA.append(vals)
 return out1,allA
if __name__=='__main__':
 from sys import argv
 r=[];Q=[]
 for i in range(4):
  b=Bank(i);a,T=envelope(b);r+=a;Q.append(T)
  print(i,b.n,b.pc(b.mx(b.inc).max(1)),pct(i,b.mx(b.inc).sum(0)).round(4),[(q['tag'],round(q['upper'],4))for q in a if q['tag']in ['S','pair','mix']])
 z=[]
 for k,tag in enumerate(b.tags):
  A=np.stack([t[k] for t in Q]);best=A.mean(0).argmax()
  x={'tag':tag,'common':A[:,best].mean(),'perpoint':A.max(1).mean(),'bytitle':np.mean([A[:2,A[2:].mean(0).argmax()].mean(),A[2:,A[:2].mean(0).argmax()].mean()]),'possible':A.shape[1]}
  print(tag,np.round(list(x.values())[1:4],6));z.append(x)
 write('maps',r);write('mapping',z)
