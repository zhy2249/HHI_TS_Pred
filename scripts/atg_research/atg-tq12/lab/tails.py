"""Symbolic lengths on already available coefficient data, not a coder."""
from base import *
import math
from collections import Counter
def ilog(x):
 return np.floor(np.log2(np.maximum(1,x))).astype('i8')
def staircase(q,a,b):
 # a short unit rungs; remaining slots form a dyadic staircase of initial width 2^b.
 return np.where(q<a,q+1,a+b+1+2*ilog(1+(np.maximum(q-a,0)>>b)))
def elias(q):
 h=ilog(q+1);return 1+h+2*ilog(h+1)
def uniform_rank(n,j):
 b=n.bit_length()-1
 return b+int(int(j)>=(2<<b)-n)
def stage(k,u):
 # mathematical class of the first digit: standard k is inherited
 return int(u)>>int(k)
def pair_sums(q,a,b):
 # tuple-aware sum and relative order, allow zero quotient
 v=a+b;l=ilog(v+1);price=l+(a>=((2<<l)-v-1))
 return price+staircase(v,*q)
def relabel(u,k,mode):
 q=u>>k
 if mode==0:return length(u,k)
 if mode==1:return k+staircase(q,3,1)
 if mode==2:return k+staircase(q,1,1)
 if mode==3:return k+staircase(q,0,2)
 if mode==4:return k+np.where(q<5,q+1,5+elias(np.maximum(q-5,0)))
 if mode==5:return k+staircase(q,2,2)
 if mode==6:return k+np.where(q<5,q+1,5+staircase(np.maximum(q-5,0),0,2))
 if mode==7:return k+staircase(q,4,2)
 raise ValueError(mode)
def assignment(e):
 # 0 Current, 1..3 fixed schedules; sets predeclared before transfer
 i,j,h,m,s,k,u,L,ex,mass=e.T
 q=u>>k
 # 2x4 maps indexed by (pass, isDC, k=0). Keep only first band for positive shift
 vector=np.array([[0,0,0,0,0,0,0,0],
                  [0,0,1,2,0,0,0,4],
                  [0,0,1,3,0,0,0,6],
                  [0,7,0,2,0,0,0,4]])
 idx=h*4+2*(j==0)+(k==0)
 a=np.vstack([relabel(u,k,mode)for mode in range(8)])
 return a[vector[:,idx],np.arange(len(q))[None,:]]
def group_rank(e,unit,tag='sum'):
 if not len(e):return 0,0
 i,j,h,m,s,k,u,L,ex,mass=e.T; q=u>>k
 start=np.flatnonzero(np.r_[True,(i[1:]!=i[:-1])|(j[1:]//16!=j[:-1]//16)|(h[1:]!=h[:-1])])
 count=np.diff(np.r_[start,len(i)]);left=np.arange(len(i))-np.repeat(start,count)
 valid=(left%unit==0)&(left+unit<=np.repeat(count,count))
 groups=np.where(valid)[0][:,None]+np.arange(unit);items=q[groups]
 if tag=='sum':
  if unit==2:cost=pair_sums((0,2),items[:,0],items[:,1])
  else:
   # conditional on total the weak compositions are ranked in dictionaries of identical size
   V=items.sum(1);cost=elias(V)+np.fromiter(((math.comb(int(v)+unit-1,unit-1)-1).bit_length()for v in V),int,len(V))
 elif tag=='plane':
  H=ilog(items.max(1))+1;H[items.max(1)==0]=0
  cost=staircase(H,2,0)+unit*H
 else:
  # class by weight of zero quotients. Positive quotients use original quotient less its first 1.
  k0=np.sum(items>0,axis=1);fee=np.array([(math.comb(unit,t)-1).bit_length()for t in range(unit+1)])
  cost=unit.bit_length()+fee[k0]+(L[groups]-k[groups]-1).sum(1)
 return ((L[groups]-k[groups]).sum(1)-cost).sum(),len(groups)
def descriptive(v,cls):
 # Post-hoc upper bound from Kraft, no distribution used for any decision or length.
 total=0.;repeat=0
 for x in np.unique(cls):
  g=v[cls==x];b=np.unique(g,return_counts=True)[1];total+=b@np.log2(len(g)/b);repeat+=len(b)
 return total,repeat
def main(i):
 e=np.load(cache/f'ep{i}.npy');ix,j,h,m,s,k,u,L,ex,mass=e.T
 g=u>>k;T=old(i)[0];poc=T[ix,0]
 arr=[]
 for mode in range(8):
  z=L-relabel(u,k,mode)
  for kind in [0,1]:
   mask=h==kind
   arr.append(dict(i=i,passid=kind,action=mode,gain=rate(i,z[mask].sum()),first=rate(i,z[mask&(poc==0)].sum())))
 # deterministic uniform choice for an observation window, side fee always paid; avoid per-token knobs
 v=L[None,:]-assignment(e);t=v.sum(1);winner=t.argmax()
 sides=[]
 for depth in [0,1,2,3]:
  # independent 3-bit representation choice, includes old; no surcharge for an empty class
  c=h.copy()if depth else h*0
  if depth>1:c=c*2+(j==0)
  if depth>2:c=c*4+k
  order=np.vstack([L-relabel(u,k,z)for z in range(8)])
  value=0;fee=0
  for label in np.unique(c):
   vals=order[:,c==label].sum(1);fee+=3;value+=max(vals)
  sides.append(dict(i=i,partition=depth,gross=rate(i,value),paid=rate(i,value-fee),fee=fee))
 caps=[]
 for mode,cls in enumerate([h*4+k,(h*4+k)*2+(j==0),((h*4+k)*2+(j==0))*2+s%2,(((h*4+k)*2+(j==0))*2+s%2)*2+T[ix,5]]):
  for name,a,price in [('quotient',g,L-k),('label',u,L)]:
   t1,nn=descriptive(a,cls)
   caps.append(dict(i=i,scope=name,mode=mode,events=len(a),cells=len(np.unique(cls)),labels=nn,cost=int(price.sum()),lower=t1,cap=rate(i,price.sum()-t1)))
 stats=[]
 for typ in ['sum','plane','mask']:
  for n in [2,4,8,16]:
   for z in [0,1]:
    val,groups0=group_rank(e[h==z],n,typ)
    stats.append(dict(i=i,tag=typ,n=n,part=z,count=groups0,bits=val,gain=rate(i,val)))
 return arr,sides,caps,stats,dict(i=i,mid=int(winner),gross=rate(i,v[winner].sum()),net=rate(i,v[winner].sum()-2),preferred=rate(i,v[1].sum()))
if __name__=='__main__':
 import sys
 ii=ids()if 'frozen'in sys.argv else ids('learn','select')
 with ProcessPoolExecutor(3)as ex:r=list(ex.map(main,ii))
 for k,g in zip(['stairs','options','limits','joint','fixed'],zip(*r)):
  write(k, list(g)if k=='fixed'else sum(g,[]))
 for tag in ['learn','select']:
  print(tag)
  for j,field in [(0,'gain'),(1,'paid'),(2,'cap'),(3,'gain'),(4,'net')]:
   print(field,np.round(np.mean([[q[field]for q in (t[j]if j!=4 else [t[j]])]for t in r if t[-1]['i']in ids(tag)],0),5))
