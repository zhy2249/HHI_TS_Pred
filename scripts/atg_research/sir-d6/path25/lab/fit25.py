from twentyfive import *
import numpy as np,math
N=2080;C=2048;K=32;B=8
def stats(part):
 h=np.zeros((8,N,N));i,j=np.triu_indices(N)
 for k in range(8):
  v=np.fromfile(work25/f'{part}{k}.upper','<f8')
  h[k,i,j]=v;h[k,j,i]=v
 a=np.fromfile(work25/(part+'.rhs'),'<f8').reshape(8,3*N+4)
 data=a[:,:-4].reshape(8,3,N)
 c=a[:,-4:]
 r=tab25('sample_cov_'+part); ref={v['i']:v for v in tab25('sample_'+part)}
 assert len(r)==len(ref) and all(q['digest']==ref[q['i']]['digest']for q in r)
 assert sum(int(q['drawn'])for q in r)==c[:,-1].sum()
 den=100*float(r[0]['stride'])/math.log(2)/sum(int(co[v['i']]['bits'])for v in r)
 assert np.max(abs(h[:,C,C]-c[:,2]))<.05
 return h,data[:,0],data[:,1],c,den
def metric(t,a):
 h,target,g,c,den=t
 lin=(np.sum(g*a,1)-c[:,1])*den
 dist=(.5*np.einsum('ij,ij->i',a,(h@a[:,:,None])[:,:,0])-np.sum(target*a,1)+.5*c[:,0])*den
 return lin,dist,lin-dist
def select(train,dev,axes,allowed,maxcount,eta=.10,ridge=1.,ext='none',report0=False):
 h,target,g,c,den=train
 reg=np.full(N,ridge)
 reg[C:]=np.array([1.,3.,10.,4.,4.,12.,10.,10.,3.,10.,6.,10.,8.,10.,16.,16.]+[20.]*16)*ridge
 R=h.copy()
 R[:,np.arange(N),np.arange(N)]+=reg[None,:]+.00075*R.diagonal(axis1=1,axis2=2)
 B=target+eta*g
 avail=sorted(set(allowed)-{0});use=[];order=[]
 info=[];weights=[]
 for step in range(maxcount+1):
  if step==0:i=np.array(axes)+C
  else:i=np.arange(K)+K*use[-1]
  block=R[:,i[:,None],i]
  chol=np.linalg.cholesky(block)
  basis=(np.linalg.inv(chol)@R[:,i,:])
  rhs=np.linalg.solve(chol,B[:,i,None])
  stepgain=.5*den*(rhs**2).sum()
  B-= (basis.transpose(0,2,1)@rhs)[:,:,0]
  R-=basis.transpose(0,2,1)@basis
  order+=list(i)
  if step in [0,1,2,4,6,8,10,12,16,20,24,32]:
   idx=np.array(order);Q=h[:,idx[:,None],idx].copy()
   ix=np.arange(len(idx))
   Q[:,ix,ix]+=reg[None,idx]+.00075*Q.diagonal(axis1=1,axis2=2)
   a=np.zeros_like(g)
   a[:,idx]=np.linalg.solve(Q,(target+eta*g)[:,idx,None])[:,:,0]
   mt=metric(train,a);mv=metric(dev,a)
   cost=float(sum(mv[2]));fit=float(sum(mt[2]))
   v=dict(plan=ext,n=step,eta=eta,ridge=ridge,fit=fit,dev=cost,dist=sum(mv[1]),lin=sum(mv[0]),sig=mv[2][0],first=mv[2][1],high=sum(mv[2][2:]),step=stepgain,axes=' '.join(map(str,axes)),choice=' '.join(map(str,use)))
   info.append(v);weights.append(a)
   if report0:print(ext,step,*[round(float(v[t]),5)for t in ['fit','dev','sig','first','high']],use[-1:],flush=True)
  if step==maxcount:break
  H=R[:,:C,:C].reshape(8,64,K,64,K);D=H[:,avail,:,avail,:].transpose(1,0,2,3)
  b=B[:,:C].reshape(8,64,K)[:,avail,:]
  z=np.linalg.solve(D,b[:,:,:,None])[:,:,:,0]
  j=np.argmax((z*b).sum((0,2)))
  use.append(avail.pop(j))
 return info,weights
plans={'bare':([0,1,2,7],list(range(1,61))+[62,63]),'prior':([0,1,2,3,4,5,6,7],list(range(1,64))),'state':([0,1,2,3,4,5,6,7]+list(range(16,32)),list(range(1,64))),'basic':([0,1,2,3,4],list(range(1,61))+[62,63])}
def run(tag,limit,eta,ridge):
 t=stats('train');v=stats('select')
 info,w=select(t,v,*plans[tag],limit,eta=eta,ridge=ridge,ext=tag,report0=True)
 key=tag+'_'+str(round(100*eta))+'_'+str(round(10*ridge))
 save25('select_'+key,info)
 with (work25/(key+'.coeff')).open('wb')as f:f.write(np.array(w,'<f4').tobytes());f.flush();os.fsync(f.fileno())
if __name__=='__main__':run(sys.argv[1],int(sys.argv[2]),float(sys.argv[3]),float(sys.argv[4]))
