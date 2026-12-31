from twentythree import *
import numpy as np
import math
D=96;K=384;C=47
U0=355./2**24;UG=355./2**22
def readm(part):
 a=np.fromfile(work23/(part+'.gram'),'<f8').reshape(C,-1)
 assert a.shape==(47,47425)
 report=tab23('mom_'+part);assert len(report)==(25 if part=='select'else 77)
 chk={v['i']:v['digest']for v in tab22('axes_'+part)if v['use']=='3'}
 assert all(chk[r['i']]==r['digest']for r in report)
 assert a[:,-1].sum()==sum(int(r['active'])for r in report)
 v=a[:,:D];raw=a[:,D:2*D];s=2*D+D*D
 H=a[:,2*D:s].reshape(C,D,D);H+=np.tril(H,-1).transpose(0,2,1).copy()
 P=a[:,s:s+3*K].reshape(C,3,K)
 L=a[:,s+3*K:-1].reshape(C,K,D)
 b=100/math.log(2)/sum(int(co[r['i']]['bits'])for r in report)
 return dict(grad=v,teach=raw,H=H,mass=P[:,0,:],bias=P[:,1,:],teacher=P[:,2,:],A=L,n=a[:,-1],scale=b)
def value(m,w,d):
 b=m['grad']-(m['A'].transpose(0,2,1)@d)
 u=np.einsum('ti,ti->',w,b-.5*(m['H']@w[:,:,None])[:,:,0])
 v=(m['bias']-.5*m['mass']*d).sum(0)@d
 return float(m['scale']*(u+v))
def subproblem(H,v,ii):
 a=H[np.ix_(ii,ii)];b=v[ii];n=len(ii);c=ii>=32
 on=np.ones(n,bool);y=np.zeros(n)
 for u in range(30):
  y[:]=0;y[on]=np.linalg.solve(a[np.ix_(on,on)],b[on])
  bad=c & (y<-1.e-13)
  if bad.any():
   on[bad]=False;continue
  rise=(~on)&((b-a@y)>1.e-8)
  if not rise.any():break
  j=np.argmax(np.where(rise,(b-a@y)/np.sqrt(a.diagonal()),-np.inf));on[j]=True
 else:raise AssertionError('active set')
 y[c]=np.maximum(y[c],0)
 return b@y,y
def plan(m,axes,alias,fixed=True,mix=.85):
 v=mix*m['grad']+(1-mix)*m['teach'];b=mix*m['bias']+(1-mix)*m['teacher']
 H=m['H'].copy();B=m['mass'].sum(0)+250.;A=m['A']
 diag=np.diagonal(H,axis1=1,axis2=2)
 L=np.r_[np.repeat(190.,32),np.repeat(15.,32),np.repeat(140.,32)]
 H[:,np.arange(D),np.arange(D)]+=L+.004*diag
 d=np.zeros(K);w=np.zeros((47,D));masks=[]
 start=dict(core=0,hist=65535,tail=65280,lean=0,free=0,gated=0,learn8=0,hybrid=0)
 bank=np.fromfile(work18/'Gate18.bin','u1').astype(int).reshape(47,35)
 for n in range(47):
  def solve(mask):
   r=8 if axes in ('lean','learn8')else 16
   i=(np.arange(r)+16*((mask>>np.arange(r))&1))
   return np.r_[i if fixed else [],i+32,i+64].astype(int)
  best=-1;k0=start[axes]
  for mask in ([int(bank[n,0]+256*bank[n,1]),0]if axes=='free'else [k0]):
   gain,_=subproblem(H[n],v[n],solve(mask))
   for r in range(2):
    for j in range(16):
     if not (axes=='free'or axes=='gated'and j>=8 or axes=='learn8'and j<8 or axes=='hybrid'and j>=1):continue
     cand=mask^(1<<j)
     score,_=subproblem(H[n],v[n],solve(cand))
     if score>gain+1.e-6:gain=score;mask=cand
   if gain>best:best=gain;k0=mask
  masks.append(k0)
  ii=solve(k0)
  _,a=subproblem(H[n],v[n],ii)
  w[n,ii]=a
 if alias:
  for epoch in range(6):
   d=(b.sum(0)-np.einsum('tki,ti->k',A,w))/B
   for n,mask in enumerate(masks):
    ii=solve(mask)
    _,a=subproblem(H[n],v[n]-A[n].T@d,ii);w[n,ii]=a
 return np.array(masks),w,d
def init():
 a,b=readm('train'),readm('select');print('raw eigenvalues',[np.min(np.linalg.eigvalsh(r['H'])) for r in (a,b)])
 ints=[];masks=[];info=[];weights=[]
 for key in ('lean','learn8','core','tail','hist','gated','free','hybrid'):
  for bias,fixed in [(0,1),(1,1)]+([(0,0)]if key in ('lean','core','free')else []):
   ms,w,d=plan(a,key,bias,fixed)
   idx=len(info)
   ix=np.arange(16)+16*((ms[:,None]>>np.arange(16))&1)
   theta=w[np.arange(C)[:,None,None],ix[:,None,:]+np.array([0,32,64])[None,:,None]]
   weights.append(np.r_[theta.reshape(-1),d]);masks.append(ms)
   info.append(dict(id=idx,plan=key,bias=bias,fixed=fixed,train=value(a,w,d),select=value(b,w,d),lo=w[:,:32].min(),hi=w[:,:32].max(),maxgain=w[:,32:].max(),fraction=float((w[:,32:]>0).sum()/47)))
   for i,m in enumerate(ms):ints.append(dict(id=idx,k=i,mask=int(m),terms=int((w[i,32:]>0).sum()),events=int(a['n'][i])))
   print(idx,key,bias,fixed,round(info[-1]['train'],6),round(info[-1]['select'],6),flush=True)
 save23('start',info);save23('directions',ints)
 for name,x in [('start.f32',np.array(weights,'<f4')),('masks.u16',np.array(masks,'<u2'))]:
  with (work23/name).open('wb')as f:f.write(x.tobytes());f.flush();os.fsync(f.fileno())
if __name__=='__main__':init()
