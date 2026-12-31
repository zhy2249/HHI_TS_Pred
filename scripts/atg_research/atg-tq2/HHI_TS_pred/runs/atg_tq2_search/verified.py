from data import *
import math,itertools
import numpy as np
from itertools import product
def geometry():
    masks=[];mismatch=0
    for h in range(16):
        L=[x for x in range(4) if (h>>x)&1]
        odd=set(x^y^z for x,y,z in product(L,repeat=3))
        def flip(x,a,b):
            return ((x&a).bit_count()&1)^b
        sym=[(a,b) for a,b in product(range(4),range(2)) if all(flip(x,a,b)==0 for x in L)]
        possible=set(x for x in range(4)if all(flip(x,*s)==0 for s in sym))
        assert odd==possible
        assert (set(range(4)) if len(L)>=3 else set(L))==possible
        masks.append(dict(mask=h,length=len(L),active=''.join(map(str,L)),allowed=''.join(map(str,sorted(possible))),possible_mask=sum(2**z for z in possible)))
    return masks
def lemma():
    # Find a boundary bottleneck that 1D coordinate decisions alone cannot certify.
    # If the largest and smallest residuals tie at a full unit, scan order resolves them.
    d=31;g=np.array([-13,5,5,0]);x=np.array([-5,0,0,-2])
    c=128*x-d*g;b=128*x.sum()+7*d*len(x)
    assert -64<=b<=63
    return dict(d=d,roles=g.tolist(),chosen=x.tolist(),residual=c.tolist(),threshold=int(c.max()),balance=int(b))
def refine():
    keys=['all','base','incoming','full','phase','both']
    rows=[]
    for key in read(R/'effects.csv'):
       if key['part']!='all':continue
       z=np.genfromtxt(R/'direction'/(key['case']+'.csv'),delimiter=',',names=True) if (R/'direction'/(key['case']+'.csv')).exists() else None
       if z is None:continue
       for j in range(5):
          a=z[np.array([int(x).bit_count()==j for x in z['patt']])]
          rows.append(dict(scope=key['scope'],case=key['case'],patt_count=j,tu=len(a),
                  zeros=int(a['erased'].sum()),forced=int(a['forced'].sum()),live=int(a['pred1'].sum()),
                  improvement=a['C1'].sum(),total=a['den'].sum()))
    save(R/'patterns.csv',rows)
def numerical():
    # Test affine consistency and fixed-point convergence for a deterministic
    # family of exact (within roundoff) DCT projections on nested supports.
    res=[]
    for n in (4,8):
        A=np.arange(n)
        T=(2/n)**.5*np.cos(np.pi*A[:,None]*(A+.5)/n);T[0]/=2**.5
        B=np.kron(T,T)
        D=np.diff(np.eye(n),axis=0);E=np.vstack([np.kron(np.eye(n),D),np.kron(D,np.eye(n))])
        K=E@B.T;L=K.T@K;v=np.diag(L)
        assert np.max(abs(L-np.diag(v)))<1.e-10
        rng=np.random.default_rng(1719)
        w=np.ones(n*n)
        def f(x):
            y=abs(K@x);t=math.sqrt(2/3)
            return .5*x@x+np.where(y<t,.5*y*y,t*y-.5*t*t).sum()/8
        def grad(x):return x+K.T@np.clip(K@x,-math.sqrt(2/3),math.sqrt(2/3))/8
        def div(x,y):return f(x)-f(y)-grad(y)@(x-y)
        def project(x,M,steps=128):
            y=x*M
            for i in range(steps):
                z=K@y
                h=K.T@(z-np.clip(z,-math.sqrt(2/3),math.sqrt(2/3)))/(8*w+v)
                t=np.where(M,x,h)
                if np.max(abs(t-y))<1.e-14:break
                y=t
            return y
        for j in range(80):
            x=rng.normal(size=n*n);x[0]=0.
            order=rng.permutation(n*n);s=order<n*n//3;t=order<=2*n*n//3
            s[0]=t[0]=True
            a,b=project(x,s),project(x,t)
            d=np.max(abs(project(a,t)-a));q=np.max(abs(project(b,s)-a))
            assert d<1e-10 and q<1e-10
            err=abs(div(x,a)-div(x,b)-div(b,a));assert err<1e-9
            # Just one iteration is generally not consistent. Preserve that gap.
            p=project(x,s,1);gap=np.max(abs(project(p,t,1)-p))
            res.append((n,j,d,q,err,gap))
    return res
if __name__=='__main__':
    save(R/'mask.csv',geometry());refine()
    m=numerical()
    print('first sample',lemma())
    print('nested max |differences|',np.max(np.array(m)[:,2:],axis=0),'one step >1e-8',sum(v[-1]>1e-8 for v in m))
    save(R/'nested.csv',[dict(zip(['n','test','up','down','divergence','one_step_failure'],v)) for v in m])
