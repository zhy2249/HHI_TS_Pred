from base import *
import numpy as np
def emit(tag):
 lines=['0 0\n'];out=[];nm='c'+tag
 for l in (models/('t'+tag+'.coeff')).read_text().splitlines():
  x=l.split();g,j,m=map(int,x[:3]);d=m.bit_count();k=1<<d
  w=np.array(x[4:4+k],float);h=np.array(x[4+k:4+2*k],float)
  b=int(x[4+2*k]);tr=x[5+2*k:];f=[i for i in range(6)if m>>i&1]
  if b>=0:
   assert len(tr)==2*(b+1)
   masks=[int(v)for v in tr[::2]];v=np.array(tr[1::2],float)
   sign=np.array([[1-2*((a&i).bit_count()%2)for i in masks]for a in range(k)])
   assert abs(sign@v-w).max()<1.e-5
   # integer coefficient of parity in {0,1} convention
   coefs=np.rint(-2*v).astype(int);coefs[0]=0
   phi=(1-sign)//2
   base=round(h@(w-phi@coefs)/sum(h))
   for _ in range(4):
    for i in range(1,len(masks)):
     delta=w-base-phi@coefs
     coefs[i]+=round((h*phi[:,i])@delta/np.sum(h*phi[:,i]))
    base=round(h@(w-phi@coefs)/sum(h))
   a1=[(p,int(q)) for p,q in zip(masks,coefs) if q]
   ix=functools.reduce(int.__or__,(p for p,q in a1),0)
   ff=[i for i in range(d)if ix>>i&1]
   m=sum(1<<f[i]for i in ff)
   fused=[(sum((p>>i&1)<<l for l,i in enumerate(ff)),q) for p,q in a1]
   raw=[i for z in fused for i in z]
   vals=[base+sum(y for mask,y in fused if (i&mask).bit_count()%2)for i in range(1<<len(ff))]
   sc,typ=(0,-9)if m else(1,0)
   assert max([0]+[abs(q)for p,q in fused])<128
  else:
   assert tag[0]=='Y'
   rr=(1<<np.arange(6)).repeat(3)
   c=h@w/h.sum();bb=np.tile([round(c),round((w.min()+w.max())/2),0],6)
   for _ in range(4):
    z0=np.clip(np.rint((w-bb[:,None])/rr[:,None]),-8,7)
    bb=np.rint(c-rr*(z0@h)/h.sum()).astype(int)
   z0=np.clip(np.rint((w-bb[:,None])/rr[:,None]),-8,7).astype(int)
   i=int(np.argmin(((z0*rr[:,None]+bb[:,None]-w)**2)@h))
   base=int(bb[i]);sc=int(rr[i]);typ=-4;raw=z0[i].tolist()
   vals=[base+sc*a for a in raw]
   if not m:sc=1;typ=0;raw=[];base=vals[0]
  lines.append(' '.join(map(str,[g,j,m,base,sc,typ,*raw]))+'\n')
  out.append(' '.join(map(str,[g,j,m,0,*vals]))+'\n')
 write(models/(nm+'.atlas'),''.join(lines));write(models/(nm+'.indexed'),''.join(out))
if __name__=='__main__':
 for name in sys.argv[1:]:emit(name)

