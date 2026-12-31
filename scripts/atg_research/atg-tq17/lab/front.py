from engine import *
# Fields per feasible (slot, address) or DCT default: J, local increment, final increment, old independent price delta, terminal delta,
# modeled R, occupied count, amplitude sum, terminal scan, slot, state, letter, fee, new geometry.
big=1.e10
def records(a,d,table,old,new,b,row,rp=False):
 n=len(a);arr=[]
 for t,u in enumerate(row):
  f=old[u].astype(float)
  hit=np.zeros(f.shape[:2])
  if rp:
   for (p,s),buf in new.items():
    if t==p:f[:,s::4]=buf[:,s::4];hit[:,s::4]=1
  g=f[:,:,7]
  ok=np.ones_like(g,bool)
  if b:
   ok=np.where(g>32,True,np.where(g>6,t<4,t==0))
   fee=np.where(g<=6,0,np.where((g>32)&(t>=2),3,2))
  else:fee=np.full_like(g,2)
  f[:,:,0]+=np.where(ok,fee,big);f[:,:,5]+=fee
  seq=np.arange(16)[None,:]+hit*0
  arr.append(np.concatenate([f,np.stack([hit*0+t,seq%4,seq//4,fee,hit],2)],axis=2))
 d=np.concatenate([d.astype(float),np.zeros((n,4,5))],axis=2)
 d[:,:,9]=-1;d[:,:,10]=np.arange(4)
 return np.concatenate([d]+arr,1)
def scenario(i,b,cc=4,rp=False):
 p=[];hs=[]
 for a,tab,legal,d,old,new in files(i,b,cc):
  s=a[:,-1];sel=tab[s]
  bank={}
  for t in range(tab.shape[1]):
   bank[t]=np.empty_like(next(iter(old.values())))
   for u in np.unique(sel[:,t]):
    m=sel[:,t]==u;bank[t][m]=old[u][m]
  p.append(records(a,d,tab,bank,new,b,range(len(bank)),rp));hs.append(a)
 return np.concatenate(hs),np.concatenate(p)
def proj(x,mask):
 return ((x&1)*(mask&1))^((x>>1)*((mask>>1)&1))
def prepare(a,z):
 n,w=z.shape[:2]
 k=z[:,:,6].astype('i4');t=z[:,:,9].astype('i4')
 g=z[:,:,11].astype('i4');s=z[:,:,10].astype('i4');q=z[:,:,12].astype('i4')
 v=np.where(t>3,t-2,t);H=np.arange(n)
 return dict(k=k,t=t,g=g,s=s,q=q,v=v,n=n,w=w,H=H,eligible=q>=2,active=z[:,:,0]<1e9)
def shift(x,kind):
 # lengths relative to the Original 2-bit core; the third bit is preserved
 if kind=='equal':return 0.
 if kind=='soft':return np.where(x==0,1.,np.where(x==1,0.,-1.))
 if kind=='full':return np.where(x==0,2.,-big)
 if kind=='one':return np.where((x&1)==0,1.,-big)
 if kind=='triple':return np.where(x==0,1.,np.where(x==3,-big,0.))
 if kind=='ideal':return 2.
 raise ValueError(kind)
def mapping(p,tag):
 h=p['g'];s=p['s'];t=p['v']
 if tag=='s':return t^s
 if tag=='h':return t^h
 if tag=='b':return t^h^s
 if tag=='a':return t^(h>>1)^((h&1)<<1)
 if tag=='x':return t^h^(s&1)
 if tag=='z':return t
 if tag=='k':return t^(p['k']&3)
 if tag=='mix':return t^h^((p['k']&1)<<1)
 raise ValueError(tag)
def reduce(z,v):
 j=v.argmin(1);H=np.arange(len(z));return z[H,j],j
def evaluate(i,b,a,z,ids0,rule,K,kind='h'):
 p=ids0;v=z[:,:,0];ok=p['eligible']&(p['k']>=K)
 rew=np.where(ok,shift(mapping(p,kind),rule),0)
 y,idx=reduce(z,v-rew);x,old=reduce(z,v)
 h=p['H'];s=rew[h,idx];fixed=rew[h,old]
 d=y[:,0]-x[:,0];net=s-d;dr=x[:,5]-y[:,5]+s
 assert d.min()>-1.e-6 and (s>-1e6).all()
 fb,ty=frameinfo(i);first=(a[:,0]==0);ip=ty[a[:,0]]
 pc=lambda x:pct(i,x.sum());fp=lambda x:100*x[ip].sum()/fb[ty].sum()
 return dict(i=i,b=b,rule=rule,K=K,kind=kind,base=pc(x[:,0]),raw=pc(net),local=pc(net+x[:,1]-y[:,1]),post=pc(net+x[:,2]-y[:,2]),alt=pc(net+x[:,3]-y[:,3]),header=pc(net+x[:,4]-y[:,4]) if i<23 else '',gross=pc(s),loss=pc(d),win=pc(net.clip(0)),risk=pc((-net).clip(0)),R=pc(dr),D=pc(net-dr),switch=(old!=idx).sum(),word=(x[:,9]!=y[:,9]).sum(),fixed=pc(fixed)if fixed.min()>-1e6 else '',first=pc(net*first),IP=fp(net),other=pc(net*(~first)),B=100*net[~ip].sum()/fb[~ty].sum(),poc0=100*net[first].sum()/fb[0])
def run(i):
 r=[]
 for b in (0,1):
  a,z=scenario(i,b);p=prepare(a,z)
  for kind in ['h','s','b','a','x','z','k','mix']:
   for rule in ['one','full','soft','triple','ideal']:
    if kind!='h' and rule=='ideal':continue
    for k in [0,7,12,16,24,32]:
     r.append(evaluate(i,b,a,z,p,rule,k,kind))
 print(i,flush=True)
 return r
fields='raw local post alt gross loss win risk R D first IP other B poc0'.split()
if __name__=='__main__':
 with ProcessPoolExecutor(5)as ex:z=sum(ex.map(run,ids('learn')+ids('select')),[])
 write('pilot',z)
 y=average(z,'pilot_mean',['b','rule','K','kind'],fields)
 for b,g,name in it.product([0,1],['learn','select'],['one','full','triple','soft']):
  a=[t for t in y if t['b']==b and t['split']==g and t['rule']==name];u=max(a,key=lambda t:t['raw'])
  print(b,g,name,u['kind'],u['K'],np.round([u[k]for k in ['raw','local','post','alt','IP','B']],5))
