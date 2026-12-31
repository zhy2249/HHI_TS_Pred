"""Algebra tests with explicit signed/level enumeration and old/new optimum decomposition."""
from phase8 import *
def brute():
 rng=np.random.default_rng(68262);num=0
 for K in [2,4]:
    G=2*K-1;M=3 if K==2 else 2
    A=np.array(list(itertools.product(range(M+1),repeat=G)),int)
    modes=np.abs(A).sum(1)==1
    modes&=(A[:,::2].sum(1)==1)
    for b in range(6):
        x=rng.integers(-225,226,size=G);t=float(rng.choice([.75,1.,1.25]));sc=int(rng.choice([40,45,57,102]));sh=int(rng.choice([-1,0,1,2,3]));w=float(rng.choice([.0007,.003,.02]));ids=np.array([G-1])
        P,S=positions(x,np.zeros(G,int),ids,np.array([w]),np.array([sc]),np.array([sh]),M,t)
        R,H=group(P[None],K)
        for s in range(4):
            state=np.full(len(A),s);cost=np.zeros(len(A))
            for j in range(G):
                u=A[:,j];g=cent(u,state,sc,sh)
                cost+=w*(g*g-2*g*abs(x[j]))+t*np.where(u>0,2+2*np.floor(np.log2(np.maximum(1,u))),0)
                state=tr[state,u%2]
            for j in range(4):
                for mask,chart in [(modes,H),(~modes,R)]:
                    val=cost[(state==j)&mask].min(initial=BIG)
                    assert abs(val-chart[0,s,j])<1.e-6
                    num+=1
            assert np.all(state[modes]==tr[s,1])
        # Compare all signed pulse labels to the extrema formula, including quantization of the perturbation.
        amps=cent(1,np.arange(2),sc,sh);opts=menus(K)
        d,h=codes(amps,K,opts);u=costP(x[None,::2],amps[None],K,np.array([w]),opts,t)[0]
        for j,(name,_,_)in enumerate(opts):
            for r in (0,1):
                mat=np.eye(K)*(d[r,j]-h[r,j])+h[r,j]
                if name.startswith('turn'):mat[1,0]*=-1
                both=np.vstack((mat,-mat))
                v=w*((both**2-2*both*x[None,::2]).sum(1)).min()+2*t
                assert abs(u[r,j]-v)<1.e-6
                num+=1
 for b in range(15):
    q=rng.integers(-4,5,size=(40,16))
    expected=np.zeros_like(q)
    for i in range(39,-1,-1):
        a=0
        for t in range(15,-1,-1):
            expected[i,t]=a;a=(587280912>>(8*a+4*(int(q[i,t])&1)))&15
    from pairs import state as exact_state
    assert np.array_equal(expected,exact_state(q))
 print('signed/extrema/matrix entries',num,'DQ steps',15*40*16)
def backtrack(data,K,name):
 # records the old optimal path cost with the new dictionary, with deterministic ties
 X,O,L,w,sc,sh,po,It,ty,size=data;N=len(L);G=2*K-1
 P,S=positions(X,O,L,w,sc,sh)
 stride=np.maximum(0,(L-1)//G);base=S+L;first=P[base,0]
 d=np.full((N,4,1),BIG);d[:,0,0]=first[:,1];d[:,1,0]=np.minimum(first[:,0],first[:,2])
 for j in range(1,G):
    i=np.flatnonzero(L-stride*G>j);d[i]=compose(d[i],scalar(P[base[i]-j]))
 caps=[0,.05,.25,.5,1.,2.,1e9];arms=2+len(caps)
 d=np.repeat(d,arms,axis=2);debt=np.zeros((N,4));uses=debt.copy()
 kk=np.repeat(np.arange(N),stride);low=1+G*(np.arange(len(kk))-(np.cumsum(stride)-stride)[kk])
 E=(S[kk]+low+G-1)[:,None]-np.arange(G)
 r=np.column_stack([cent(1,o,sc,sh)for o in [0,1]]);ex=tr[:,1]
 R,H=group(P[E],K);x=X[E[:,::2]];s=x.sum(1)[:,None];p=x.max(1)[:,None];q=x.min(1)[:,None]
 db,ob=banks(r,K,['base',name])
 v=np.empty((len(kk),2,2))
 for j in [0,1]:
    A=db[kk,:,j];B=ob[kk,:,j]
    v[:,:,j]=w[kk,None]*(A*A+(K-1)*B*B-2*np.maximum(abs((A-B)*p+B*s),abs((A-B)*q+B*s)))+2
 assert np.allclose(H[:,np.arange(4),ex],v[:,[0,1,0,1],0],atol=1.e-7)
 if K==2:
    g=db[kk,:,1]+ob[kk,:,1];t=db[kk,:,1]-ob[kk,:,1]
    assert np.array_equal(g,r[kk])and np.min(t)>0
    assert np.allclose(v[:,:,1]-v[:,:,0],w[kk,None]*(t-g)*((t+g)*.5-abs(x[:,0,None]-x[:,1,None])),atol=1.e-8)
 offsets=np.cumsum(stride);call=np.zeros((N,arms));flip=np.zeros((N,arms));pos=np.zeros(N)
 for j in range(1,stride.max()+1):
    i=np.flatnonzero(stride>=j);p=offsets[i]-j;prev=d[i];y=compose(prev,R[p])
    other=(prev[:,:,0,None]+R[p]).argmin(1);order=np.arange(len(i))[:,None]
    debt0=debt[i][order,other];uses0=uses[i][order,other]
    for z in range(4):
        k=ex[z];new=v[p,z%2,1];old=v[p,z%2,0];score=prev[:,z]+old[:,None]-y[:,k]
        win=(score[:,0]<0)
        debt0[:,k]=np.where(win,debt[i,z]+new-old,debt0[:,k])
        uses0[:,k]=np.where(win,uses[i,z]+1,uses0[:,k])
        eligible=np.column_stack([np.ones((len(i),2),bool),score[:,2:]<=np.array(caps)])
        eligible&=prev[:,z]<BIG*.5
        hit=eligible&((score<0)!=(score<(old-new)[:,None]))
        call[i]+=eligible;flip[i]+=hit
        y[:,k]=np.minimum(y[:,k],np.where(eligible,prev[:,z]+np.column_stack([old]+[new]*(arms-1)),BIG))
    d[i]=y;debt[i]=debt0;uses[i]=uses0
 i=np.flatnonzero(L>0);pre=d[i];r=scalar(P[S[i]]);d[i]=compose(pre,r)
 prev=(pre[:,:,0,None]+r).argmin(1);idx=np.arange(len(i))[:,None]
 debt[i]=debt[i][idx,prev];uses[i]=uses[i][idx,prev]
 a0=np.arange(N);old=d[:,:,0].argmin(1);fixed=-debt[a0,old];hit=uses[a0,old]
 win=d.min(1);gain=win[:,0,None]-win
 assert np.all(gain[:,1]>=fixed-1e-7)and np.max(abs(gain[:,-1]-gain[:,1]))<1e-6
 assert np.all(gain[:,1,None]>=gain[:,2:]-1e-6)
 baseline,g=evaluate(data,K,['base',name])
 assert np.max(abs(gain[:,1]-baseline[:,1]))<1e-6
 return gain,fixed,call,flip,hit,caps,g
def run(k):
 data=sample(k);rows=[];gate=[]
 for K,l in [(2,'pair'),(2,'g0_8'),(4,'quad')]:
    v,z,c,u,h,t,g=backtrack(data,K,l);b=bits(k);f=lambda x:float(x.sum()*100/b)
    rows.append(dict(k=k,label=l,groups=g,tu=len(h),active_old=int(h.sum()),fixed=f(z),recovered=f(v[:,1]-z),gross=f(v[:,1]),net=f(v[:,1])-2400/b,without_new=f(v[:,2]),admit=f(v[:,1]-v[:,2]),lost_without=int(sum(v[:,1]>v[:,2]+1e-8)),revised=int(sum(v[:,1]>z+1e-8))))
    for j,c0 in enumerate(t):
        n=j+2;gate.append(dict(k=k,label=l,threshold=c0,share=c[:,n].sum()/c[:,1].sum(),rate=f(v[:,n]),lost=f(v[:,1]-v[:,n]),per_tu=c[:,n].mean(),flips=u[:,n].sum(),full_per_tu=c[:,1].mean()))
 return rows,gate
if __name__=='__main__':
 brute()
 with ProcessPoolExecutor(3)as pool:r=list(pool.map(run,main()))
 write('decomposition',sum([a[0]for a in r],[]));write('admission',sum([a[1]for a in r],[]))
