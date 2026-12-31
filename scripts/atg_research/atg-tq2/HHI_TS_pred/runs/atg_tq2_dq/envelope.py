from codes import *
from itertools import product
import csv
def dp(N):
    # Min cost of each nonzero difference word, by starting and final difference.
    m=[[100 for _ in range(4)]for _ in range(4)]
    u=list(range(4));base=[0]*4
    for k in range(N):
        a=[[100]*4 for _ in range(4)]
        for s in range(4):
            for t in range(4):
                for e in (0,1):
                    r=tr(t,e);a[s][r]=min(a[s][r],m[s][t]+(1 if t&1 else 4*e))
            v=u[s];j=tr(v,1)
            a[s][j]=min(a[s][j],base[s]+(1 if v&1 else 4))
            u[s]=tr(v,0);base[s]+=v&1
        m=a
        yield k+1,m
def name(f):return 'g'+''.join(map(str,f))
def test(nMax=21):
    out=[]
    for k,m in dp(nMax):
        ts=range(2)if k==1 else range(4)
        def distance(g):
            return min(16,min(m[g[t]^g[v]][rot(g[t]^g[v],k)^t^v]for t in ts for v in ts))
        def twist(n):return [C1[rot(j,n)]for j in range(4)]
        scores=[(distance(g),name(g))for g in product(range(4),repeat=4)]
        d=max(scores)[0];names=[n for v,n in scores if v==d]
        linear=[(distance([0,x,y,x^y]),name([0,x,y,x^y]))for x,y in product(range(4),repeat=2)]
        assert max(linear)[0]==d
        if k>1:
            def safe(u):
                return [[h for h in ts if m[h][rot(h,k)^r]>=u]for r in range(1,4)]
            def triangle(target):
                a,b,c=safe(target)
                return any((x^y)in c for x in a for y in b) and m[0][0]>=target
            assert triangle(d)and not triangle(d+1)
        a=distance(twist(k))
        assert a==min(9,(k+1)//2)
        assert distance([0]*4)==4
        if k>=17:assert d==9
        if k<=6:
            for g,(q,_) in zip(product(range(4),repeat=4),scores):
                def word(x):
                    t=0
                    for i in range(k):t=tr(t,x>>i&1)
                    s=g[t];mask=0
                    for i in range(k):
                        mask|=(s&1)<<i;s=tr(s,x>>i&1)
                    return mask
                w=[word(x)for x in range(1<<k)]
                assert q==min(cost(x^y,w[x]^w[y])for x in range(1<<k)for y in range(x))
        out.append(dict(K=k,zero=4,twisted=a,best=d,num_best=len(names),example=next(n for v,n in linear if v==d),twist=name(twist(k))))
    return out
if __name__=='__main__':
    a=test()
    for z in a:print(*z.values())
    with open('all_rules.csv','w',newline='')as f:
        w=csv.DictWriter(f,list(a[0]),lineterminator='\n');w.writeheader();w.writerows(a)
