from pathlib import Path as P
import csv,hashlib,os,json,itertools as it
from functools import lru_cache
from concurrent.futures import ProcessPoolExecutor
import numpy as np
root=P(__file__).resolve().parents[1];data=root/'data';out=root/'tables';cache=root/'cache'
for p in (data,out,cache):p.mkdir(exist_ok=True)
def read(t):
 with P(t).open(encoding='utf-8-sig')as f:return list(csv.DictReader(f))
def write(k,z,dir=out):
 with (dir/(k+'.csv')).open('w')as f:
  w=csv.DictWriter(f,fieldnames=list(z[0]),lineterminator='\n')
  w.writeheader();w.writerows(z)
def sha(p):
 h=hashlib.sha256()
 with P(p).open('rb')as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return h.hexdigest()
def js(p):return json.loads(P(p).read_text())
def src():return read(data/'inputs.csv')
def point(i):return src()[i-6]
def ids(*tags):return [int(t['i'])for t in src() if not tags or t['role']in tags]
def groups():
 return {**{k:ids(k)for k in ('learn','select')},'LB8':ids('eval')[:-1],'RA1':ids('eval')[-1:],'LB21':[int(z['i'])for z in src()if z['cfg']=='LB'],'RA5':[int(z['i'])for z in src()if z['cfg']=='RA']}
def old(i):
 with np.load(data/f'q{i}.npz',allow_pickle=False)as t:return t['tu'].astype('i4'),t['ac'].astype('i4')
def rate(i,v):return 100.*v/int(point(i)['whole_bits'])
def diag(w,h):
 return [(j,k-j)for k in range(w+h-1)for j in range(max(0,k-h+1),min(w-1,k)+1)]
@lru_cache(None)
def stencil(w,h):
 xy=np.array([(4*u+x,4*v+y)for u,v in diag(w//4,h//4)for x,y in diag(4,4)],'i4')
 inv={tuple(xy[k]):k for k in range(len(xy))}
 nn=np.array([[inv.get((x+dx,y+dy),-1)for dx,dy in [(1,0),(2,0),(1,1),(0,1),(0,2)]]for x,y in xy])
 return xy,nn
def scan(tu,ac):
 n=tu[:,11];idx=np.repeat(np.arange(len(n)),n)
 j,ix,state,d,eb,ef,sg=ac.T;m=(ix+1)//2
 end=np.cumsum(tu[:,3]+1)-1;base=end-tu[:,3];owner=np.repeat(np.arange(len(tu)),tu[:,3]+1);pos=np.arange(len(owner))-base[owner]
 M=np.zeros(len(pos),'i4');loc=base[idx]+j;M[loc]=m
 assert np.all(M[end])and np.all(sg**2==1)
 a=np.cumsum((M%2)*(pos%2==0));b=np.cumsum((M%2)*(pos%2==1))
 even=(a[end[owner]]-a)%2;odd=(b[end[owner]]-b)%2
 st=np.where(pos%2,even+odd*2,odd+even*2).astype('i4')
 assert np.array_equal(st[loc],state)
 hi=tu[owner,3]//16;g=pos//16
 bmask=np.zeros(len(pos),'i4');bmask[loc]=1;gaddr=base[owner]+16*g
 live=np.zeros(len(pos),'i4');np.maximum.at(live,gaddr,bmask)
 possible=(g==0)|(live[gaddr]!=0)
 lp=np.minimum(tu[owner,3],g*16+15)
 nzend=np.cumsum(bmask);higher=nzend[base[owner]+lp]-nzend
 implicit=(pos==tu[owner,3])|((g!=0)&(pos%16==0)&(higher==0))
 assert np.all(M[implicit&possible]>0)
 charged=possible*((~implicit)+np.minimum(M,7))
 past=np.r_[0,np.cumsum(charged)]
 budget=(28*tu[:,1]*tu[:,2])//16
 rem=budget[owner]-(past[end[owner]+1]-past[1:])
 regular=possible&(rem>=8)
 return M,st,owner,pos,loc,possible,regular,implicit
def length(v,k):
 v=np.asarray(v,dtype='i8');k=np.asarray(k,dtype='i8')
 q=v>>k
 depth=np.floor(np.log2(np.maximum(1,q-4))).astype(int)
 return np.where(q<5,q+1+k,np.where(depth>=12,32,6+2*depth+k))
