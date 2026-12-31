from coupled import *
perms=np.array(list(it.permutations(range(4))),int)
lib3=ct.CDLL(str(root/'lab/alltables.so'));lib3.allTables.argtypes=[c,vp,vp];lib3.allTables.restype=None
def enumerate_best(P):
 P=F(P);assert P.ndim==3 and P.shape[1:]==(4,24)
 z=np.empty([24]*4)
 lib3.allTables(len(P),*addr(P,z));return z
def reach(z,b,K):
 v=z[:,:,0];k,t,s,h,fee,y,c=signals(z,b,'')
 on=(k>=K)&(fee>=2)&(v<big)
 constant=np.min(np.where(~on,v,big),1)
 # rows s, columns h, recovered two-bit answers y. Both t=2/4 or 3/5 validated.
 mat=np.zeros((len(z),4,4,4));ix,ij=np.nonzero(on)
 np.maximum.at(mat,(ix,s[ix,ij],h[ix,ij],y[ix,ij]),constant[ix]-v[ix,ij]+2.)
 return constant,mat
def collapse(mat):
 return np.maximum.reduce([mat[:,:,j,:][:,:,perms[:,j]] for j in range(4)])
def simpler(b):
 a=np.arange(4)
 return np.array([a^s if b else (a%2)*2+a//2 for s in a])
def address(T):return np.array([list(map(int,r))for r in T.split('/')])
def text_map(t):return '/'.join(''.join(map(str,k))for k in t)
def peak(p,r):return p[:,np.arange(4),r].max(1)
def fit(bundle):
 ii,b,op,K,name=bundle
 banks=[];tar=0;floor0=0;ideal=0;bx=0;fix=0;gain=0;bits=0
 sm=simpler(b)
 for i in ii:
  a,z,p=aligned(i,b)
  ref=z[:,:,0].min(1);u=trim(z,p,b,op)
  base,M=reach(u,b,K)
  w=pct(i,1.)/len(ii)
  t=collapse(M)
  idx=np.any(t>0,(1,2))
  floor0+=w*(ref-base).sum()
  ideal+=w*(ref-base+t.max((1,2))).sum()
  bx+=w*(ref-base+peak(t,[(perms==line).all(1).argmax()for line in sm])).sum()
  banks.append(t[idx]*w)
 p=np.concatenate(banks);z=enumerate_best(p)
 pick0=np.unravel_index(z.argmax(),z.shape)
 select=perms[list(pick0)];best=z.max()+floor0
 assert np.isclose(best,floor0+peak(p,pick0).sum(),rtol=1.e-8)
 shared=z[np.arange(24),np.arange(24),np.arange(24),np.arange(24)]+floor0
 const=np.array([z[q] for q in it.product([0],repeat=4)])
 return dict(split=name,b=b,geo=op,K=K,nactive=len(p),floor=floor0,simple=bx,common=shared.max(),best=best,free=ideal,table=text_map(select),shared=text_map(np.tile(perms[shared.argmax()],(4,1))),bottom=z.min()+floor0,mean=z.mean()+floor0)
def learn():
 jobs=[(ids('learn'),b,op,k,'learn')for b in [0,1]for op in ['old','rp','active']for k in ([7]if b==0 else[16])]
 with ProcessPoolExecutor(4)as ex:
  r=[]
  for t in ex.map(fit,jobs):
   r.append(t);print(t['b'],t['geo'],t['table'],np.round([t[k] for k in ['simple','common','best','free']],5),flush=True)
 write('placements',r)
if __name__=='__main__':learn()
