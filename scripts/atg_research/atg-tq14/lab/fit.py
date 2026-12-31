from lanes import *
def stats(b,model):
 old=get(b,model);m,s,y,r=old
 u,peer,key,valid,sign=labels(b,m,s)
 q=key[valid];scale=b.d[u][valid];wt=b.w[u][valid]*100/b.bits
 if b.view:
  target=load(b.i,2)[0]
 else:target=b.x
 vals=np.array([(v[valid]*sign[valid]-y[valid])for v in [b.x,target]])
 vals0=[wt*scale**2,wt*scale*vals[0],wt*scale*vals[1],np.ones(len(q))]
 return np.array([np.bincount(q,t,minlength=len(empty))for t in vals0])
def moments(i):
 return np.stack([stats(Batch(i),'best'),stats(Batch(i),'old'),stats(Batch(i,1),'old')if i>=6 else np.zeros((4,len(empty)))])
def group():
 k=np.arange(len(empty));t=k%2;k//=2;s=k%2;k//=2;n=k%3;k//=3;m=k%3;k//=3;pos=k%2;k//=2;first=k%2;I=k//2
 return m,n,s,t,pos,first,I
def kernel(x,method='pair',limit=8):
 m,n,s,t,pos,first,In=group()
 C=np.arange(len(m));act=m+n>0
 if method=='low':
  C=(m*3+n)*2+s
 if method=='axis':
  C=(((m*2+s)*2+first)*2+In)
  act&=m>0
 if method=='polar':
  C=(((m*3+n)*2+s)*2+first)*2+In
 if method=='edge':
  C=((m*3+n)*2+s)*2+t
 if method=='mass':
  C=((m*3+n)*2+s)*2+t;act&=(m+n==2)
 if method=='radial':
  C=((m*3+n)*2+s)*2+t;act&=m>0
 if method=='zero':
  C=((m*3+n)*2+s)*2+t;act&=m==0
 if method=='solo':
  C=((m*3+n)*2+s)*2+t;act&=n==0
 q=np.array([np.bincount(C,v*act)for v in x])
 w,l,r,b=q;mu=np.where(l*r>0,np.sign(l)*np.minimum(abs(l),abs(r))/np.maximum(1e-14,w),0)
 return H(np.clip(np.rint(64*mu),-limit,limit)[C]*act)
def recipes(u):
 base=u[0:4,0].mean(0);long=u[4:,0].mean(0);live=u[4:,2].mean(0)
 mix=(base+long)*0.5
 res={}
 for tag,obs in [('mix',mix),('L',long),('Q',base),('old',live),('avg',(base+2*long+live)/4)]:
  for rule in ['axis','low','edge','mass','pair','polar','radial','zero']:
   res[tag+'_'+rule]=kernel(obs,rule)
 return res
def pilot(i):
 b=Batch(i);old=get(b,'best');f=np.load(data/'policies.npz')
 r=[]
 for name in f.files:
  v=f[name];q=joint(b,old,v)
  r.append(dict(i=i,model=name,**compare(b,old,q,v)))
 return r
if __name__=='__main__':
 ii=list(range(4))+ids('learn')
 with ProcessPoolExecutor(3)as ex:u=np.stack(list(ex.map(moments,ii)))
 f=recipes(u)
 np.savez_compressed(data/'policies.npz',**f);np.savez_compressed(data/'training.npz',moments=u)
 with ProcessPoolExecutor(4)as ex:r=list(ex.map(pilot,[0,1,2,3]+ids('select')))
 write('pilot',sum(r,[]))
 for t in zip(*r):
  print(t[0]['model'],np.count_nonzero(f[t[0]['model']]),np.round([np.mean([v[k]for v in tt])for tt in (t[:4],t[4:])for k in ['gain','fixed']],5))
