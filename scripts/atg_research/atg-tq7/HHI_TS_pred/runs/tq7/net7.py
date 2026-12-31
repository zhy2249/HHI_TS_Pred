from patch7 import *
OD=f/'model';OD.mkdir(exist_ok=True)
def features(name):
 col=list(range(64))
 if 'lite'in name:col=[0,1]+list(range(3,15))+[15,18,21,24]+list(range(27,31))+list(range(35,39))+[51,53,54,55,56,60]
 if 'nosplit'in name:col=[c for c in col if c not in ([1,2,54]+list(range(5,27,3)))]
 # do not depend on encoder BIF mode decisions
 col=[c for c in col if c!=52]
 return col
def predict(w,x):
 for i,(u,b) in enumerate(zip(w[0::2],w[1::2])):
    x=x@u+b
    if 2*i+2<len(w):np.maximum(x,0,out=x)
 return x[:,0]
def fetch(name):
 a=np.load(OD/(name+'.npz'));return [a[k]for k in a]
def samples(k,rng,m,cols):
 x,y=xy(k);ix=rng.integers(len(x),size=m)
 return x[ix][:,cols].astype('f4')/32,y[ix]
def testcost(w,k,d,parity=None):
 x,y=d;er,post,t,q=y.T[:4]
 p=predict(w,x)
 if parity is not None:p=(p-predict(w,x*parity))/2
 p*=t
 lam=.57*2**((q+.25)/3)
 def fee(u,e):return np.mean((2*e-u)*u/lam)*len(xy0(k))*100/load(cd(k)/'fields.json')['bits']
 return np.array([fee(p,er),fee(p,post),fee(p.round(),er),fee(p.round(),post)])
def xy0(k):return np.load(cd(k)/'x.npy',mmap_mode='r')
def fit(name,width,steps,mix):
 c=features(name)
 rng=np.random.default_rng(173)
 v=np.array([1 if j>=51 else -1 for j in c],np.float32)
 n=0;X=[];Y=[]
 for k in learn:
    m=360000
    a,y=samples(k,rng,m,c);X.append(a);Y.append((y[:,0]*(1-mix)+y[:,1]*mix)/y[:,2])
 a=np.vstack(X);y=np.hstack(Y);del X,Y
 val={k:samples(k,rng,60000,c)for k in dev7+test}
 dims=[len(c)]+width+[1];W=[]
 for i,(j,l)in enumerate(zip(dims,dims[1:])):
    W.extend([(rng.standard_normal((j,l))*((1.1 if l>1 else .02)/np.sqrt(j))).astype('f4'),np.zeros((1,l),'f')])
 ema=[p.copy()for p in W]
 M=[np.zeros_like(p)for p in W];V=[p.copy()for p in M]
 bs=1536
 for st in range(1,steps+1):
    idx=rng.integers(len(a),size=bs)
    x=a[idx];r=y[idx,None]
    x[::2]*=v;r[::2]*=-1
    acts=[x]
    for j in range(0,len(W),2):
        x=x@W[j]+W[j+1]
        if j+2<len(W):np.maximum(x,0,out=x)
        acts.append(x)
    g=(x-r)/bs
    rate=.002*(.11+.89*(1-st/steps))*(1-.999**st)**.5/(1-.9**st)
    for i in reversed(range(len(dims)-1)):
        j=2*i
        d=acts[i].T@g;b=g.sum(axis=0,keepdims=True)
        if i:g=(g@W[j].T)*(acts[i]>0)
        for k,gg in [(j,d),(j+1,b)]:
            M[k]=.9*M[k]+.1*gg;V[k]=.999*V[k]+.001*gg*gg
            W[k]-=rate*M[k]/(np.sqrt(V[k])+1.e-8)
            ema[k]+=(W[k]-ema[k])*max(.006,1./st)
    if st in [500,2000,5000,10000,steps]:
        cost=np.stack([testcost(ema,k,t,v)for k,t in val.items()])
        print(name,st,np.round(cost[:-2].mean(0),4),np.round(cost[:,2],3),time.ctime(),flush=True)
        np.savez(OD/(name+str(st)+'.npz'),*ema)
 np.savez(OD/(name+'.npz'),*ema)
if __name__=='__main__':
 def unit(a):return fit(*a)
 tasks=[('all',[48,24],16000,.0),('lite',[24,16],16000,.0),('nosplit',[48,24],16000,.0),('deep',[64,48,24],24000,.05),('blend',[48,24],16000,.35)]
 with cf.ProcessPoolExecutor(5)as pool:list(pool.map(unit,tasks))
