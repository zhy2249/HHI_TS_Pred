from actor27 import *
from trial27 import output
def controls(W,base,U,labels,k):
 # Minimize a separable conditional surrogate for each palette when setting the scalar codebook
 H=W.diagonal(axis1=1,axis2=2)[:,:16]
 score=np.einsum('slk,sk->sl',W[:,:16],base-U)
 target=(U[:,:16]+score/H).ravel();weights=H.ravel()
 n=labels.max()+1;z=labels.ravel();a=np.arange(-7,8);cost=weights[:,None]*(a[None,:]-target[:,None])**2
 grouped=np.zeros((n,15));np.add.at(grouped,z,cost)
 ids=grouped.argmin(1)
 book=np.zeros((n,k),int)
 book[:,0]=ids
 cur=cost[np.arange(len(z)),ids[z]]
 for j in range(1,k):
  gain=np.maximum(0,cur[:,None]-cost)
  G=np.zeros((n,15));np.add.at(G,z,gain)
  book[:,j]=G.argmax(1)
  cur=np.minimum(cur,cost[np.arange(len(z)),book[z,j]])
 for _ in range(6):
  pick=np.take_along_axis(cost,book[z],axis=-1).argmin(1)
  D=np.zeros((n*k,15));np.add.at(D,k*z+pick,cost)
  D=D.reshape(n,k,15)
  book=np.where((D.max(2)>0),D.argmin(2),book)
 return book-7
def readfit(W,oldV,raw,banks,l,q,extra,share,iterations=5):
 v=raw.copy()
 p=2**extra
 origin=to_matrix(expand(oldV))
 label=16*l[:,None]+q if share==4 else np.repeat(l[:,None],16,axis=1)
 rows=np.arange(384);labels=label.ravel()
 def update(v):
  a=to_matrix(expand(v))
  cand=controls(W,origin,a,label,p)
  field=cand[label];code=np.zeros_like(label)
  for it in range(4):
   for j in (range(16)if it%2==0 else range(15,-1,-1)):
    cost=(W[:,j,:]*(a-origin)).sum(-1)
    d=field[:,j]-a[:,j,None]
    loss=(2*cost[:,None]+W[:,j,j,None]*d)*d
    code[:,j]=loss.argmin(1);a[:,j]=field[rows,j,code[:,j]]
  x=v.copy();x[:,:,0]=a[:,:16]
  return x,cand,code
 best=np.full(384,np.inf);bestX=raw.copy()
 bestL=np.zeros((len(banks)*(16 if share else 1),p),int)
 bestQ=np.zeros_like(label)
 for k in range(iterations):
  v,L,Q=update(v)
  loss=total(W,delta(v,oldV))
  before=np.bincount(l,weights=best,minlength=len(banks))
  after=np.bincount(l,weights=loss,minlength=len(banks))
  use=after<before;keep=use[l]
  best[keep]=loss[keep];bestX[keep]=v[keep];bestQ[keep]=Q[keep]
  use=np.repeat(use,16)if share else use
  bestL[use]=L[use]
 assert np.all(bestL[label,bestQ]==bestX[:,:,0])
 return bestX,bestL,bestQ
def train27(save=True):
 tr=read('train')[0];dev=read('select')[0]/25
 orig=old()[1]
 H=tr.copy();D=tr.diagonal(axis1=1,axis2=2)
 H+=np.eye(80)[None,:,:]*(.004*D[:,None,:]+.0007*D.mean(0)[None,None,:]+1.e-20)
 seed=np.load(work27/'joint.npz')
 controls=[];recipes=[];seq=[];dump={}
 def record(name,K,obj,cost,bits,share):
  e=delta(obj,orig)
  recipes.append(dict(model=len(seq),method=name,K=K,bytes=int(cost),desc=f'{bits}+{share}'))
  controls.append(dict(**recipes[-1],fit=total(tr,e).sum(),proxy=total(dev,e).sum()))
  seq.append(obj)
 record('original',16,orig,10112,4,0)
 for i in (3,4,5,6):
  bank,l,q,v=[seed[f'{i}_{j}'].astype(int)for j in range(4)]
  K=len(bank);write=3072+384*(K-1).bit_length()//8+64*K
  for bits,share in [(2,0),(3,0),(1,4),(2,4),(3,4)]:
   obj,L,ix=readfit(H,orig,v,bank,l,q,bits,share)
   info=write+bits*768+L.size//2
   key=str(len(seq));dump[key+'_read']=L.astype('i1');dump[key+'_choice']=ix.astype('u1')
   record('conditioned'if share else 'separate',K,obj,info,bits,share)
   if save:print(*recipes[-1].values(),round(controls[-1]['proxy'],5),flush=True)
 if save:
  with (work27/'refine.npz').open('wb')as f:
   np.savez(f,**dump);f.flush();os.fsync(f.fileno())
  output('refine',recipes,seq);save27('refinement',controls)
 return recipes,seq
if __name__=='__main__':train27()
