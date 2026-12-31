from price import *
def charges(z):
 t=np.abs(z);m0=np.floor(t/step)
 f=lambda m:np.where(m<0,np.inf,(t-step*m)**2+penalty(m))
 m=m0+(f(m0+1)<f(m0))
 r=f(m);other=np.minimum(f(m-1),f(m+1));diff=other-r
 assert diff.min()>-1e-8
 J=r.sum(1);p=m.astype(int)
 def part(k):
    d=np.zeros(8);state=np.zeros(8,int)
    for v in range(k):
        par=p[:,v::k].sum(1)%2
        price=diff[:,v::k].min(1)
        d+=price*(par!=((np.arange(8)>>v)&1));state|=(par<<v)
    return J[0]-J-d,d,state
 raw=J[0]-J
 methods={'eight':part(3)[0]}
 for j in [1,2,4]:
    par=p.sum(1)%2
    v=raw[[0,j]]-(par[[0,j]]!=[0,1])*diff[[0,j]].min(1)
    methods['one'+str(j)]=v
 return methods,raw
def calc(k):
 stats=collections.defaultdict(list)
 for num,(q,b,pos,cost)in enumerate(blocks(k)):
    if q[8]or q[12]:continue
    w,h=q[3:5];N=w*h;W=math.sqrt(lam0(q));mat=lambda v:v.reshape(h,w).astype(float)
    p=mat(b[:,1]);x=D((mat(b[:,0])-p)/W);x[0]=0
    d=mat(b[:,4]-b[:,5])/(16*W)
    a0=np.arange(8)[:,None]*pi/4;C=np.cos(a0);S=np.sin(a0)
    for kind,g in [('pair',d),('gradient',pc(p)/W)]:
        if np.ptp(g)<1e-9:continue
        for mode in ['true','mirror']:
            u=D(g if mode=='true'else g[:,::-1]);u[0]=0;u/=np.linalg.norm(u)
            i,co,si,t,sg=sweep(u)
            if si<=1e-10:t=np.zeros_like(x);t[1 if i!=1 else w]=1
            a=x[i]*sg;r=x@t
            z=x[None,:]+((C-1)*r-S*a)*t
            z[:,i]=(sg*(a*C+r*S)).ravel()
            acts,raw=charges(z[:,1:])
            for name,v in acts.items():
                g0=raw if name=='eight'else raw[[0,int(name[3:])]]
                stats[kind,mode,name].append((v.max(),g0.max(),v[0],N,int(q[15]==q[16]==0 and not q[11]),int(v.argmax()!=0)))
 rows=[];scale=100/label(k)['bits']
 for (kind,mode,name),lst in stats.items():
    a=np.array(lst)
    for scope,sel in [('all',np.ones(len(a),bool)),('large',a[:,3]>=256),('small',a[:,3]<256),('dct2',a[:,4]==1)]:
        v,free,keep,_,_,use=a[sel].T
        rows.append(dict(**label(k),guide=kind,direction=mode,rule=name,scope=scope,n=len(v),switch=int(sum(use)),gain=v.sum()*scale,free=free.sum()*scale,penalty=(free-v).sum()*scale,stay=keep.sum()*scale))
 return rows
def train(x):
 p=np.ones(8)/8
 for i in range(50):
    a=np.argmax(x+np.log2(p),1)
    q=(np.bincount(a,minlength=8)+.5)/(len(a)+4)
    if np.array_equal(q,p):break
    p=q
 u=np.maximum(1,np.rint(4096*p).astype(int))
 u[np.argmax(u)]+=4096-u.sum()
 return u
def testprior():
 out=[];records=[];cache={k:dat(k,'actions')for k in paths}
 for k in paths:
    a=[w for w in lb if w!=k]
    for mode in ['fixed','requant']:
        for guide in ['pair','gradient']:
            for cond in ('energy','one'):
                def subset(k):
                    m=cache[k];r=m[(m['guide']==guide)&(m['mode']==mode)]
                    return np.column_stack([np.zeros(len(r))]+[r['d'+str(i)]for i in range(1,8)]+[r['high'] if cond=='energy'else np.zeros(len(r))])
                I=np.vstack([subset(w)for w in a]);T=subset(k)
                tot=L=act=0
                for j in np.unique(T[:,-1]):
                    r=I[I[:,-1]==j,:-1];t=T[T[:,-1]==j,:-1]
                    p=train(r);cost=12-np.log2(p);path=np.argmax(t-cost,1);act+=sum(path>0)
                    c=cost[path].sum();gross=t[np.arange(len(t)),path].sum()
                    tot+=gross;L+=c
                    records.append(dict(**label(k),objective=mode,guide=guide,condition=cond,high=j,ntrain=len(r),ntest=len(t),freq=' '.join(map(str,p)),net=gross-c))
                bits=math.ceil(L)+1
                out.append(dict(**label(k),objective=mode,guide=guide,condition=cond,n=len(T),used=act,gross=tot,cost=bits,gain=100*(tot-bits)/label(k)['bits']))
 write('prior.csv',out);write('prior_tables.csv',records)
def certify():
 rng=np.random.default_rng(175)
 for _ in range(12):
    v=rng.uniform(-8,8,(8,5));M,raw=charges(v)
    def check(G,k,n):
        assert abs(G[0]-n)<1e-8
    y=np.indices((6,)*5).reshape(5,-1).T
    for i in range(8):
        yy=np.sum((abs(v[i])-y*step)**2+penalty(y),1)
        state=sum((y[:,j::3].sum(1)%2)<<j for j in range(3))
        if not i:base=yy.min()
        assert abs(M['eight'][i]-base+yy[state==i].min())<1.e-7
        if i in [1,2,4]:
            assert abs(M['one'+str(i)][1]-base+yy[y.sum(1)%2==1].min())<1.e-7
            assert abs(M['one'+str(i)][0]-base+np.sum((abs(v[0])-y*step)**2+penalty(y),1)[y.sum(1)%2==0].min())<1.e-7
if __name__=='__main__':
 certify();testprior()
 with cf.ProcessPoolExecutor(3)as pool:r=[x for z in pool.map(calc,paths)for x in z]
 write('implicit.csv',r)
 for x in r:
    if x['scope']=='all'and x['direction']=='true':print(x['frames'],x['title'][:3],x['guide'][:2],x['rule'],*(round(x[z],5)for z in ['free','penalty','gain']))
