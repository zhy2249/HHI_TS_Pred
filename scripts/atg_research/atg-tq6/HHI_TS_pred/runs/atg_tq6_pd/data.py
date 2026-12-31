from collect import *
import math, collections
from functools import lru_cache
def get_sign(folder):
 a=np.fromfile(folder/'sign.bin','<i4');i=0;tab={}
 while i<len(a):
    u=tuple(int(c)for c in a[i:i+5]);n=int(a[i+5]);i+=6
    assert u not in tab
    tab[u]=(a[i:i+n],a[i+n:i+n+2**n]);i+=n+2**n
 assert i==len(a)
 return tab
def blocks(k,verify=False):
 d=here/'capture'/k;meta=load(d/'record.json')
 for a,b in [('tu','tu.bin'),('sign','sign.bin'),('inter','inter.csv')]:assert meta[a]==sha(d/b)
 z=get_sign(d);a=np.fromfile(d/'tu.bin','<i4');i=0
 if verify and k not in long:hist={q[:5]:(q,x)for q,x in word(k)}
 occupied=np.zeros((meta['n'],meta['height'],meta['width']),dtype=np.uint8)
 while i<len(a):
    q=tuple(map(int,a[i:i+26]));p,x,y,w,h=q[:5];i+=26;N=w*h;b=a[i:i+6*N].reshape(-1,6);i+=6*N
    t=occupied[p,y:y+h,x:x+w];assert t.size==N and not np.any(t);t.fill(1)
    if verify and k not in long:
       key,u=hist.pop(q[:5])
       assert key[:7]==q[:7] and np.array_equal(u[:,1:4],b[:,1:4])
       if not q[12]:assert np.array_equal(u[:,0],b[:,0])
    pos,cost=z.pop(q[:5],(np.empty(0,int),np.empty(0,int)))
    if len(pos):
        assert min(abs(b[pos,3]))>=1 and len(pos)==len(set(pos)) and len(pos)<=4
    yield q,b,pos,cost
 assert not z and i==len(a)
 if verify and k not in long:assert not hist
def lam0(q):
 return .57*2**((q[7]+.25)/3)
def measure(k):
 mp=multipliers(k) if k not in long else {}
 row=collections.Counter();rat=collections.Counter();P=collections.Counter()
 for q,b,pos,c in blocks(k,True):
    p,x,y,w,h,_,L,cqp,intra,ol,pl,sbt,ibc,mrg,aff,mts,nst,dr,v,a0,a1=q[:21]
    row['n']+=1;row['sign']+=int(len(pos)>0)
    if intra or ibc:continue
    if mp:
        m=mp[p,x//128,y//128];rat[(p,round(m/lam0(q),5))]+=1
    row['inter']+=1;row['ac']+=int(L>0)
    row['bi']+=dr==3;row['bad']+=v==-1;row['s']+=len(pos)>0
    if mts==0 and not nst:row['DCT']+=1
    if v==1:
        row['valid']+=1;row['diffref']+=a0!=a1
        if np.ptp(b[:,4]-b[:,5])>0:
            row['var']+=1
            if mts==0 and not nst:row['dct2']+=1
            if L>0:row['yes']+=1
        P[(q[19]==q[20],q[21],q[22],q[23])]+=1
 print(k,*[row[k]for k in 'n sign inter ac s DCT bi bad valid var diffref dct2 yes'.split()],rat.most_common(5),P.most_common(2),flush=True)
if __name__=='__main__':
 print('key n sign inter ac s DCT bi bad valid var diffref dct2 yes')
 for k in keys:measure(k)
