from itertools import product
from collections import Counter
def tr(s,p):return ((s&1)<<1)^((s>>1)^p)
def rot(s,n):return tr(s,0) if n&1 else s
C1=[0,2,3,1];C2=[0,3,1,2]
def mapg(n,p,mode=1):
    s=0
    for i in range(n):s=tr(s,(p>>i)&1)
    s=(C1 if mode==1 else C2)[rot(s,n)] if mode else 0
    t=0
    for i in range(n):
        t|=(s&1)<<i
        s=tr(s,(p>>i)&1)
    return t
def cost(p,f):return f.bit_count()+4*(p&~f).bit_count()
def table(n,m):
    w=[(cost(x,mapg(n,x,m)),x,mapg(n,x,m))for x in range(1,2**n)]
    return min(w),Counter(a for a,b,c in w)
if __name__=='__main__':
 for n in range(1,17):
    print(n,*(table(n,m)[0] for m in [0,1,2]))
