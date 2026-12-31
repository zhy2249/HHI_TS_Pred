from run import *
from concurrent.futures import ProcessPoolExecutor
def alternatives():
 # The two first transitions can feed any two states.
 for o in range(4):
  for e in range(4):
   if o!=e: yield 1,str(e)+'213'+str(o)+'302'
 # affine corrections to the hidden bit or to the instantaneous phase
 for t in (2,4,5,6,7,8):
  for mask in (1,2,3):
   for pc in ('both','odd','even'):
    yield t,C[:4]+''.join(str(int(x)^(0 if pc=='even'else mask))for x in C[4:])+''.join(str(int(x)^(0 if pc=='odd'else mask))for x in C[:4])
def task(i):
 b=Batch(i);z=[]
 for price in ('conditional','r'):
  a=b.solve(style=1,rate=price)
  for par,last in [((),()),((32,-64),(0,-128))]:
   v=b.solve(style=1,rate=price,par=par,launch=last)
   for variant,alt in alternatives():
    o=b.solve(style=1,par=par,launch=last,variant=variant,alt=alt,rate=price)
    z.append(dict(i=i,price=price,sh=int(bool(par)),v=variant,alt=alt,g=b.gain(a,o),r=b.gain(v,o)))
 return z
if __name__=='__main__':
 with ProcessPoolExecutor(5)as f:z=sum(f.map(task,ids('learn')),[])
 write('route',z)
 for sh in (0,1):
  for v in [1,2,4,5,6,7,8]:
   c=[]
   for u,alt in alternatives():
    if u==v:
     a=[q for q in z if q['sh']==sh and q['alt']==alt and q['v']==v]
     c.append([np.mean([q['r']for q in a if q['price']==p])for p in ['conditional','r']]+[alt])
   print(sh,v,[(q,round(float(y),5),round(float(k),5))for y,k,q in sorted(c,reverse=True)[:2]])
