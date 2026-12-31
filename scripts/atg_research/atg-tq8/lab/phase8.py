from envelope import *
def banks(r,K,names):
 b=r.astype(float);g=b[:,0,None]-b[:,1,None];p=np.zeros_like(b)
 off=[];diag=[]
 for name in names:
    if name=='base':x=y=p
    elif name=='pair':
        assert K==2
        y=rr(b*np.array([1,-1])/8);x=-y
    elif name=='quad':
        assert K==4
        y=rr(b*np.array([2,-2])/64);x=rr(0.875*b)-b-3*y
    elif name.startswith('g'):
        # gA_B denotes G shift A/16 and contrast shift B/16, each multiplied by gap and signed per phase.
        i,j=map(int,name[1:].split('_'))
        x=rr(g*np.array([-1,1])*i/16)
        y=rr(g*np.array([-1,1])*(i-j)/(16*K))
        x=x-(K-1)*y
    elif name.startswith('ind'):
        i,j=map(int,name[3:].split('_'))
        y=rr(b*np.array([16-i,16-j])/(16*K));x=-(K-1)*y
    else:raise ValueError(name)
    diag.append(x+b);off.append(y)
 return np.stack(diag,2),np.stack(off,2)
def evaluate(data,K,names,tax=1.,M=15,tilt=0.,cut='all',detail=False,unilateral=False):
 # Uses the independent finite comparison model, never a bitstream.
 X,O,L,w,sc,sh,po,It,ty,size=data
 P,S=positions(X,O,L,w,sc,sh,M,tax);N=len(L);G=2*K-1
 mode=list(names);assert mode[0]=='base'
 stride=np.maximum(0,(L-1)//G);base=S+L;first=P[base,0]
 d=np.full((N,4,1),BIG);d[:,0,0]=first[:,1];d[:,1,0]=np.minimum(first[:,0],first[:,2])
 for j in range(1,G):
    i=np.flatnonzero(L-stride*G>j);d[i]=compose(d[i],scalar(P[base[i]-j]))
 d=np.repeat(d,len(mode),axis=2);kk=np.repeat(np.arange(N),stride)
 low=1+G*(np.arange(len(kk))-(np.cumsum(stride)-stride)[kk])
 hi=S[kk]+low+G-1;E=hi[:,None]-np.arange(G)
 r=np.column_stack([cent(1,o,sc,sh) for o in [0,1]]);ex=tr[:,1]
 count=0
 if len(kk)>0:
    R,H=group(P[E],K)
    X0=X[E[:,::2]];s=X0.sum(1)[:,None];p=X0.max(1)[:,None];q=X0.min(1)[:,None]
    db,ob=banks(r,K,mode)
    act=np.empty((len(kk),2,len(mode)))
    for j,name in enumerate(mode):
        A=db[kk,:,j];B=ob[kk,:,j]
        if cut=='same':A,B=A,r[kk]*0
        if not tilt:mx=2*np.maximum(abs((A-B)*p+B*s),abs((A-B)*q+B*s))*w[kk,None]
        else:
            assert K==2
            mx=np.maximum(2*abs((A-B)*X0[:,0,None]+B*s)*w[kk,None]-tilt/2,2*abs((A-B)*X0[:,1,None]+B*s)*w[kk,None]+tilt/2)
        act[:,:,j]=w[kk,None]*(A*A+(K-1)*B*B)-mx+tax*2+(abs(tilt)/2 if unilateral else 0)
    if not tilt:assert np.allclose(H[:,np.arange(4),ex],act[:,[0,1,0,1],0],atol=2e-7)
    offsets=np.cumsum(stride)
    for j in range(1,stride.max()+1):
        i=np.flatnonzero(stride>=j);p=offsets[i]-j;d0=d[i]
        y=compose(d0,R[p])
        for z in range(4):
            y[:,ex[z]]=np.minimum(y[:,ex[z]],d0[:,z]+act[p,z%2])
        d[i]=y
 i=np.flatnonzero(L>0);d[i]=compose(d[i],scalar(P[S[i]]))
 val=d.min(1)
 if not tilt and detail:
    a0=evaldata(data,K,[('old',16,16)],tax,M)[0]
    assert np.max(abs(a0))<1.e-6
 return val[:,0,None]-val,len(kk)
def nameset(K):
 return (['base','pair','ind12_20'] if K==2 else ['base','quad'])+['g%d_%d'%(a,b)for a,b in [(0,2),(0,4),(0,6),(0,8),(0,10),(0,12),(0,14),(0,16),(0,-4),(0,-8),(2,2),(4,4),(6,6),(8,8),(2,6),(2,8),(4,8),(4,10),(-2,6),(-2,8),(-4,8)]]
def summarize(k,data,K,names,raw,n,den,tax=1.,M=15,tilt=0.):
 v=raw*100/den;L,w,scale,sh,poc,I,ty,size=data[2:]
 rows=[]
 for j,s in enumerate(names+['free']):
    a=v.max(1) if s=='free' else v[:,j]
    rows.append(dict(k=k,K=K,label=s,tax=tax,cap=M,tilt=tilt,tu=len(L),groups=n,eff=float(a.sum()),flag=float(a.sum()-2400/den),positive=float(a.clip(min=0).sum()),negative=float(a.clip(max=0).sum()),first=float(a[poc==0].sum()),later=float(a[poc!=0].sum()),intra=float(a[I!=0].sum()),DCT=float(a[ty==0].sum()),units=int(sum(abs(a)>1.e-11)),hits=int(sum(a>1.e-11)),free1=float((a-100/den).clip(min=0).sum())))
 return rows
def routine(task):
 k,K,price,cap,tilt=task;data=sample(k);names=nameset(K)
 v,n=evaluate(data,K,names,price,cap,tilt)
 if tilt==0 and cap==15 and price==1.:
    np.savez_compressed(C/(str(K)+k+'_phase.npz'),gain=v)
    # Directly compare two independently implemented optimizers on the same phase policies
    from adaptive import phasecost,phase_menu
    g=phasecost(data,K)
    o=[a[0]for a in phase_menu(K)]
    ix=o.index('c12')+len(o)*o.index('c20') if K==2 else o.index('j12_14')+len(o)*o.index('m14')
    assert np.max(np.abs(v[:,1]-g[:,ix]))<1.e-7,(k,K,np.max(np.abs(v[:,1]-g[:,ix])))
 return summarize(k,data,K,names,v,n,bits(k),price,cap,tilt)
if __name__=='__main__':
 import sys
 if 'pilot'in sys.argv:tasks=[(k,K,1.,15,0.)for k in main()[:4]for K in [2,4]]
 else:tasks=[(k,K,tax,m,g)for k in main()for K in [2,4]for tax,m,g in [(1.,15,0.),(.75,15,0.),(1.25,15,0.),(1.,7,0.)]+([(1.,15,x) for x in [-1.,1.,-.5,.5]]if K==2 else [])]
 with ProcessPoolExecutor(5)as pool:r=sum(pool.map(routine,tasks),[])
 write('phase_fit'if 'pilot'in sys.argv else'phase_all',r)
 for K in (2,4):
    vals=[]
    for j in nameset(K):
        p=[x['eff']for x in r if x['K']==K and x['tax']==1. and x['cap']==15 and not x['tilt'] and x['label']==j]
        vals.append((np.mean(p[:4]),j,np.round(p,5)))
    for v in sorted(vals,reverse=True)[:6]:print(K,*v)
