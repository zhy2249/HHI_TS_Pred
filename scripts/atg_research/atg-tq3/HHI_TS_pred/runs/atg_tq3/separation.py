from ref import *
import math, itertools,re
import numpy as np
dp=(W/'source/Lib/CommonLib/DepQuant.cpp').read_text()
weights=list(map(int,re.search(r'coeffShiftArray\[64\] = \{([^}]+)',dp)[1].split(',')))
assert len(weights)==64
def qround(x,b):
    return (1 if x>=0 else -1)*((abs(int(x))+b//2)//b)
def grid(w,h,q):
    r=int(math.log2(w*h))
    tr=5-r//2;norm=r%2
    shift=7+norm-q//6-tr
    m=[[40,45,51,57,64,72],[57,64,72,80,90,102]][norm][q%6]
    def g(l):return qround(l*m*2**max(0,-shift),2**max(0,shift))
    def dq(l):
        c=weights[l]if l<64 else 0
        return ((1024-c)*g(l)+c*g(l+1))//1024
    return g(1),dq
def bounds():
    a=[]
    for w,h in itertools.product([4,8,16,32],repeat=2):
        for q in range(77):
            gap,dq=grid(w,h,q);cap=gap//4
            for s in range(2):
                y1=dq(2-s);y2=dq(4-s)
                to_zero=y1-2*cap
                to_two=y2-y1-cap
                if y1+cap<=32767:
                    assert min(to_zero,to_two)>0 or cap==0
                a.append(dict(w=w,h=h,q=q,s=s,gap=gap,cap=cap,y1=y1,y2=y2,zeroMargin=to_zero,nextMargin=to_two,clip=int(y2>32767),oneClip=int(y1+cap>32767)))
    save(R/'grids.csv',a)
    print(len(a),sum(v['clip']for v in a),sum(v['oneClip']for v in a),sum(v['cap']==0 for v in a),
          min(v['zeroMargin']for v in a if v['cap']>0),min(v['nextMargin']for v in a if v['cap']>0))
def example():
    A=np.array([[64]*4,[83,36,-36,-83],[64,-64,-64,64],[36,-83,83,-36]],dtype=np.int64)
    rnd=lambda v,s:(v+2**(s-1))>>s
    tr=lambda u:rnd(A@rnd(u@A.T,3),8)
    inv=lambda v:rnd(rnd(A.T@v,7)@A,10)
    v,dq=grid(4,4,39)
    p=np.tile([480,488,498,506],(4,1))
    y=np.zeros((4,4),dtype=np.int64);y[0,0]=dq(2)
    a=qround(3*qround(57*64,128),8)
    u=p+inv(y);f=np.zeros_like(y)
    for i in range(4):
        for j in range(4):
            for l in [1,2]:
                for b,c in [(i+l,j),(i,j+l)]:
                    if b>=4 or c>=4:continue
                    s=int(u[b,c]-u[i,j]);z=qround((3-l)*a*a*s,a*a+s*s)
                    f[i,j]+=z;f[b,c]-=z
    d=tr(f);delta=np.array([[qround(x,32)for x in r]for r in d]);delta[0,0]=0
    delta=delta.clip(-(v//4),v//4)
    print('step, a',v,a,'dc',y[0,0],'r0',inv(y)[0],'pred',p[0],'field',f[0],'DCT',d[0],'offset',delta[0],'r2',inv(y+delta)[0])
def theorem():
    # exact spectrum on finite path graph + random box minimizer and counterexamples
    rng=np.random.default_rng(1969);rec=[]
    for n in [4,8,16,32]:
        E=np.eye(n);D=E[1:]-E[:-1];T=E[2:]-E[:-2]
        eig=np.linalg.eigvalsh(2*D.T@D+T.T@T)
        assert eig[-1]<=9+1.e-10
        Q=np.linalg.qr(rng.normal(size=(n,n)))[0]
        strong=0;regress=0
        for i in range(256):
            x=rng.normal(size=n)*25
            a=15
            def F(x):
                return sum(c*a*a/2*np.log1p((d@x/a)**2).sum()for c,d in [(2,D),(1,T)])
            grad=sum(c*(d.T@((d@x)/(1+(d@x/a)**2)))for c,d in [(2,D),(1,T)])
            g=Q.T@grad;mask=rng.integers(2,size=n)
            d=np.rint(-g/32).clip(-3,3)*mask
            assert F(x+Q@d)-F(x)+7*(d@d)<=1.e-9
            if np.any(d):
               strong+=1
               target=x+rng.normal(size=n)
               regress+=int(np.linalg.norm(x-target)<np.linalg.norm(x+Q@d-target))
        rec.append(dict(n=n,spectral=eig[-1],trials=256,moves=strong,actualWorse=regress))
    save(R/'bounds.csv',rec);print(rec)
if __name__=='__main__':bounds();example();theorem()
