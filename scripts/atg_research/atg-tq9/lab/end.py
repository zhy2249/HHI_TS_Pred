from run import *
from concurrent.futures import ProcessPoolExecutor
from itertools import product
O0='1302'
def endtab(b,**args):
 n=len(b.l);tmp=np.full(n*16,1e90)
 old=b.solve(**args,tail=tmp)
 A=tmp[:12*n].reshape(n,4,3);D=tmp[12*n:].reshape(n,4)
 A[b.l==0]=0;D[b.l==0]=old[b.l==0,0,None]
 H=np.minimum(A[:,:,0],A[:,:,2])+D[:,[0,2,1,3]]
 V=np.minimum(H.min(1),(A[:,:,1]+D[:,[1,3,0,2]]).min(1))
 assert np.allclose(V,old[:,0])
 return A,D,H.min(1),V
def expandargs(k):
 if k==0:return {}
 if k==1:return dict(par=(32,-64),launch=(0,-128))
 if k==2:return dict(par=(0,-48),launch=(0,-128))
def calc(i):
 b=Batch(i);r=[]
 for mode in [0,1]:
  for price in ['occ','conditional','r','flat']:
   args=dict(**expandargs(mode),style=1,rate=price)
   A,D,E,B0=endtab(b,**args);F=b.solve(style=1,rate=price)[:,0]
   J=A[:,:,1,None]+D[:,None,:];B1=np.minimum(E,J.min((1,2)))
   oracle=(B0-B1).sum()*100/b.B;d=(F-B0).sum()*100/b.B
   for a in product(range(4),repeat=4):
    v=np.minimum.reduce([E]+[J[:,s,t]for s,t in enumerate(a)])
    g=(B0-v).sum()*100/b.B
    r.append(dict(i=i,mode=mode,price=price,a=''.join(map(str,a)),switch=g,geometry=d,total=g+d,oracle=oracle))
 return r
def summary(z):
 y={}
 for d in z:
  y.setdefault((d['mode'],d['price'],d['a']),[]).append(d['total'])
 for mode in (0,1):
  g=[]
  for a in sorted(set(d['a']for d in z)):
   h=[np.mean(y[mode,p,a])for p in ['occ','conditional','r','flat']]
   g.append((a,*h))
  for sort in (1,4,0):
   v=sorted(g,key=lambda t:(t[sort] if sort else min(t[1:4])),reverse=True)
   print(mode,sort,[(s,np.round(x,4).tolist())for s,*x in v[:3]])
  for q in ['1302','2031']:
   print(q,[x for x in g if x[0]==q][0][1:])
if __name__=='__main__':
 with ProcessPoolExecutor(5)as f:z=sum(f.map(calc,ids('learn')),[])
 write('tail256',z);summary(z)
