from compare import *
# The two end potentials determine a complete basis. The constant mode is free for (0,0).
def path(n,a,b):
 R=np.diff(np.eye(n),axis=0);L=R.T@R;L[0,0]+=a;L[-1,-1]+=b
 eig,T=np.linalg.eigh(L)
 T=T.T*np.where(T[0][:,None]<0,-1,1)
 assert np.all(eig[1:]>eig[:-1])
 return T
def learn():
 # conditional innovation energy of the residual given a block whose larger energy is on one side
 acc=np.zeros((2,4,4))
 for i in ids('learn'):
  for a,X,r,q,z,e,f,p in chunks(i):
   for X1 in [X.astype('f8'),X.transpose(0,2,1).astype('f8')]:
    n,m,l=X1.shape;freq=np.linspace(1,-1,l)
    norm=(X1**2).mean((1,2));left=(X1**2).sum((1,2));tilt=(X1**2).sum(1)@freq
    g=np.stack([np.diff(X1,axis=2).var((1,2))+np.diff(X1,axis=2).mean((1,2))**2,(X1[:,:,0]**2).mean(1),(X1[:,:,-1]**2).mean(1),np.ones(n)],1)
    flip=tilt<0;g[flip,1:3]=g[flip,1:3][:,::-1]
    wt=(a[:,7]>=5)*pct(i,1)/(lam(a)+norm)
    for b in (0,1):
     take=a[:,5]==b;acc[b,l.bit_length()-3]+=(wt[take,None]*g[take]).sum(0)
 out0=[]
 for b,l in it.product(range(2),range(4)):
  v=acc[b,l];d,x,y,c=v
  if c:out0.append(dict(b=b,n=4<<l,innovation=d/c,left=x/c,right=y/c,a=d/x,beta=d/y))
 write('graph',out0)
def bankset():
 gs=read(out/'graph.csv');j=[{}for _ in range(4)]
 for v in gs:
  if int(v['b']):continue
  n=int(v['n']);a=float(v['a']);b=float(v['beta'])
  for t,(x,y) in enumerate([(a,b),(0,1),(0,2),(.25,1.)]):
   j[t][n]=np.stack([path(n,x,y),path(n,y,x)])
 return j
def fitall(k):
 d=database(ids('learn'),0,sample=2);B=bankset()[k];log=[]
 for j in range(4):
  put(f'graph{k}_{j}',B);obs,earn,t=allocate(d,B,0,0)
  log.append(dict(preset=k,step=j,devsample=earn))
  if j<3:B=update(B,obs,0)
 return log
if __name__=='__main__':
 learn()
 with ProcessPoolExecutor(4)as ex:r=sum(ex.map(fitall,range(4)),[])
 write('graph_train',r);print(r[-1])
