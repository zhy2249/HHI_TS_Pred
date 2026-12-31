"""Numerical checks of the old/new lower envelopes independent of the DP code."""
from phase8 import *
def check():
 rng=np.random.default_rng(809)
 count=0;tests=[]
 for K in [2,4]:
    G=2*K-1
    labels=['base','pair','g0_8']if K==2 else['base','quad']
    # Small exhaustive signed inputs, using all magnitudes 0,1,2 including a mandatory pulse somewhere at last.
    for n,M,nTrials in [(G+2,2 if K==2 else 1,7),(2*G+2,1,4)]:
        rows=np.array(list(itertools.product(range(M+1),repeat=n)),int);rows=rows[rows[:,-1]!=0]
        st=np.zeros(len(rows),int);status=np.empty_like(rows)
        for j in range(n-1,-1,-1):
            status[:,j]=st
            st=(587280912>>(8*st+4*(rows[:,j]%2)))&15
        for case in range(nTrials):
            X=rng.integers(-148,149,size=n)
            w=rng.choice([.0002,.005,.015]);sc=rng.choice([40,57,90]);sh=rng.choice([0,1]);tilt=0 if K==4 else rng.choice([-1.,0.,.5,1.])
            data=(X,np.ones(n,int),np.array([n-1]),np.array([w]),np.array([sc]),np.array([sh]),0,0,0,0)
            gain,nr=evaluate(data,K,labels,1.,M,tilt)
            assert nr==(n-2)//G
            rr0=cent(rows,status,sc,sh)
            raw=w*(rr0.astype(float)**2-2*rr0*np.abs(X[None,:]))+np.where(rows>0,2+2*np.floor(np.log2(np.maximum(1,rows))),0)
            score=np.tile(raw.sum(1),(len(labels),1))
            for i in range(1,n-1,G):
                for j in range(K):
                    u=i+G-1-2*j
                    idx=(rows[:,u]==1)&(rows[:,i:i+G].sum(1)==1)
                    g=rr0[idx,u];y=raw[idx,u];signed=X[i:i+G:2][::-1]
                    low=status[idx,u]%2
                    for t,name in enumerate(labels):
                        off=g*0;diag=g
                        if name=='pair':
                            off=rr(g/8)*(1-2*low);diag=g-off
                        if name=='quad':
                            off=rr(g/32)*(1-2*low);diag=rr(g*7/8)-3*off
                        if name=='g0_8':
                            off=rr((cent(1,0,sc,sh)-cent(1,1,sc,sh))/4)*(1-2*low);diag=g-off
                        a=np.repeat(off[:,None],K,1);a[:,j]=diag
                        aa=w*np.minimum(((signed-a)**2).sum(1),((signed+a)**2).sum(1))-w*np.dot(signed,signed)
                        score[t,idx]+=aa+2-y+(tilt/2 if j==0 else -tilt/2)
            e=score.min(1);assert np.max(np.abs(gain[0]-(e[0]-e)))<1e-6
            count+=len(rows);tests.append(dict(K=K,dim=n,M=M,trial=case,paths=len(rows),diff=np.max(np.abs(gain[0]-(e[0]-e)))))
 print('checked',count,'candidate magnitude vectors,',len(tests),'cases')
 return tests
if __name__=='__main__':write('exhaustive',check())
