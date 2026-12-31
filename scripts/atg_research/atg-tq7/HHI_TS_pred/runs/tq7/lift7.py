from bank7 import *
from stats7 import neighbour,dirs
from patch7 import xy
def table(k):
 d=cd(k)
 gr=collections.defaultdict(list);p=0;meta=load(d/'fields.json')
 post=np.memmap(d/'post.i16',mode='r',dtype='<i2').reshape(meta['n'],meta['h'],meta['w'])
 for h,q in block7(k):
    fr,x,y,W,H=h[:5];N=len(q);gr[H,W].append((h+(p,),q[:,1:4],post[fr,y:y+H,x:x+W].ravel()));p+=N
 g=np.zeros((p,26),'i2');target=np.zeros((p,9),'i2');err=np.load(d/'rdo.npz')['e'];assert p==len(err)
 for (H,W),v in gr.items():
    N=H*W;cnt=max(1,200000//N)
    for pos in range(0,len(v),cnt):
        u=v[pos:pos+cnt];a=np.array([t[0]for t in u]);I=a[:,26,None]+np.arange(N);ii=I.flatten()
        b=np.stack([t[1]for t in u],0).reshape(-1,H,W,3);pred,r,q=b.transpose(3,0,1,2);z=r+pred
        g[ii,24]=r.ravel();g[ii,25]=z.ravel()
        for i,(dx,dy)in enumerate(dirs[0]+dirs[1]+dirs[2]):
            g[ii,i]=(neighbour(z,dy,dx)-z).ravel()
            g[ii,12+i]=(neighbour(r,dy,dx)-r).ravel()
        target[ii,0]=err[ii];target[ii,1]=np.concatenate([x[2] for x in u])
        for j,d0 in enumerate([a[:,7],a[:,8],a[:,6],np.count_nonzero(q,axis=(1,2)),np.ones(len(a),int)*N,a[:,0],np.abs(q).sum(axis=(1,2))]):
            target[ii,2+j]=np.repeat(d0,N)
 np.savez(d/'lift.npz',g=g,y=target)
 print(k,len(g),flush=True)
def read(k):
 a=np.load(cd(k)/'lift.npz');return a['g'],a['y'],load(cd(k)/'fields.json')['bits']
def stage(y):
 # scale 2^B approximately quarter of 2^(QP/6), through limit
 q=y[:,2].astype('i4');b=np.clip((q+3)//6-2,1,5)
 return b,1<<b
def tags(y,key):
 e,p,q,i,L,n,N,f,t=y.astype('i4').T
 g={'I':i,'D':L==0,'M':N>=128,'A':L>=5,'C':4*n>N,'S':12*n>N,'P':q>=32,'T':q>=40,'G':L*4>=N,'R':q<27,'O':L>=15,'U':t>n,'B':t*4>N,'F':f==0,'X':q>=24,'L':L*16>=N}
 out=i*0
 for c in key:out=out*2+g[c]
 return out
def addr(x,y,pattern,idx):
 b,t=stage(y);z=x[:,idx].astype('i4');r=x[:,idx+12].astype('i4')
 def bin0(a,h=1,n=7):
    c=np.maximum(0,b-h);return np.clip((np.abs(a)+(1<<c)//2)>>c,0,n)*np.sign(a)
 a=bin0(z);d=bin0(r)
 if pattern.startswith('p'):d=bin0(z-r)
 if pattern.startswith('u'):d=bin0(x[:,24].astype('i4'))
 if pattern.startswith('s'):d=bin0(x[:,24].astype('i4')*2+r)
 if pattern.startswith('e'):d=bin0(r,2)
 if pattern.startswith('v'):d=bin0(r,0)
 if pattern.startswith('z'):d=d*0
 if pattern.startswith('w'):a=bin0(z,0)
 if pattern.startswith('t'):a=bin0(z,2)
 if pattern.startswith('f'):a=bin0(z,0);d=bin0(r,0)
 return 15*a+d
def gen(x,y,pattern):
 return np.stack([addr(x,y,pattern,j) for j in range(4 if len(pattern)==1 else (8 if len(pattern)==2 else 12))],1)
def trainset(m=265000):
 a=[];rng=np.random.default_rng(627)
 for k in learn:
    x,y,r=read(k);ii=rng.integers(len(x),size=m)
    a.append((x[ii],y[ii],np.full(len(ii),len(x)/r/m)))
 return [np.concatenate(q)for q in zip(*a)]
def fit(src,pattern,key):
 X,Y,w=src;g=tags(Y,key);classes=1<<len(key);n=112*len(pattern)
 v=np.zeros((classes,n+len(pattern),2))
 for j in range(classes):
    ix=np.flatnonzero(g==j)
    x=X[ix];y=Y[ix];e=y[:,:2].astype(float);b,t=stage(y)
    W=w[ix]*100/(.57*2**((y[:,2]+.25)/3))/len(learn)
    A=gen(x,y,pattern)
    # map 1..112 per orientation, with a single dummy for zero
    U=(abs(A)+112*(np.arange(A.shape[1])//(2 if A.shape[1]==2*len(pattern) else 4))).astype('i4')
    V=np.sign(A).astype('i4');U[V==0]=0
    z=W*t*t
    rhs=np.zeros((n+1,2));G=np.zeros((n+1,n+1))
    for i in range(A.shape[1]):
        for r in range(2):
            rhs[:,r]+=np.bincount(U[:,i],V[:,i]*W*t*e[:,r],minlength=n+1)
        for l in range(i+1):
            a=np.bincount((n+1)*U[:,i]+U[:,l],z*V[:,i]*V[:,l],minlength=(n+1)**2).reshape(n+1,n+1)
            G+=a
            if i!=l:G+=a.T
    sol=np.linalg.solve(G+np.eye(n+1)*.10,rhs)
    v[j]=np.vstack([sol[1+112*i:1+112*(i+1)] if False else np.vstack([np.zeros((1,2)),sol[1+112*i:1+112*(i+1)]])for i in range(len(pattern))])
 return v
def ev(src,pat,key,V):
 x,y,w=src;A=gen(x,y,pat);b,t=stage(y);g=tags(y,key)
 est=np.zeros((len(x),2))
 for j in range(A.shape[1]):
    a=A[:,j];est+=np.sign(a)[:,None]*V[g,113*(j//2 if A.shape[1]==2*len(pat) else j//4)+abs(a)]
 out=[]
 W=100*w/(.57*2**((y[:,2]+.25)/3))
 for beta in [0,.25,.5]:
    v=(est[:,0]*(1-beta)+est[:,1]*beta)*t
    row=[]
    for vv in [v,np.round(v)]:
        for k in [0,1]:row.append(np.sum(W*(2*y[:,k]-vv)*vv))
    out.append(row)
 return np.array(out)
def assess(p):
 rng=np.random.default_rng(127);d=[]
 for k in dev7:
    x,y,r=read(k);ii=rng.integers(len(x),size=135000)
    d.append((x[ii],y[ii],len(x)/r/len(ii)))
 choices=['I','IS','IC','IG','ISG','ISGP','IGPR']if p in ['a','aa']else['ISG']
 rows=[]
 for k in choices:
    v=fit(train,p,k);u=np.stack([ev(t,p,k,v) for t in d])
    np.save(f/'model'/('lift_'+p+'_'+k+'.npy'),v)
    for b,inp in zip([0,.25,.5],u.transpose(1,0,2)):
        a=inp.mean(0);rows.append(dict(pat=p,key=k,beta=b,pre=a[0],pf=a[1],eq=a[2],post=a[3],**{k0:v0 for k0,v0 in zip(dev7,inp[:,2])}))
    print(p,k,*[np.round(z,4) for z in u.mean(0)[:,2:]],flush=True)
 return rows
if __name__=='__main__':
 if 'prepare'in sys.argv:
    with cf.ProcessPoolExecutor(4)as pool:list(pool.map(table,learn+dev7))
 if 'fit'in sys.argv:
    train=trainset()
    with cf.ProcessPoolExecutor(5)as pool:ds=list(pool.map(assess,['a','aa','aaa','u','s','p','e','v','w','t','f','z']))
    write('lift.csv',sum(ds,[]))
