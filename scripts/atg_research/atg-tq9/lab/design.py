from end import *
def mean(z):
 return np.mean([q['g']for q in z])
def silent(a):
 # p=0 and p=1 both map 0/2 within class, preserve states 1/3
 return ('2013' if a&1 else '0213')+('1320'if a&2 else '1302')
def config(a=32,b=-64,l=-128,h=0,k=0,e=0,m=0,z=0,shift=0,near=1.5):
 # main two levels, launch, opposite DC offsets in the two terminal even states, common odd
 return dict(par=(a,b),launch=(0,l),variant=4 if m else 0,alt=silent(m),dc=((0,e+h),(k,),(0,e-h),(k,)),style=2,bias=shift,near=near)
def menu():
 yield 'ref',{}
 for l in [-64,-96,-128,-160,-192,-224,-256]:
  yield 'l'+str(l),config(a=0,b=0,l=l)
 for a in [-32,0,32,64,96]:
  for b in [-32,-64,-96,-128,-160]:
   yield 'u%d_%d'%(a,b),config(a,b)
 for m in range(4):
  for h in [-256,-128,0,128,256]:
   yield 's%d_%d'%(m,h),config(m=m,h=h)
 for k in [-192,-128,-64,0,64,128,192]:
  for e in [-192,-96,0,96,192]:
   yield 'd%d_%d'%(k,e),config(k=k,e=e)
def calc(i):
 b=Batch(i);z=[]
 for p in ['occ','r']:
  base=b.solve(style=1,rate=p)
  for name,c in menu():
   d=b.solve(rate=p,**c)
   z.append(dict(i=i,price=p,name=name,g=b.gain(base,d)))
 return z
def summary(z):
 for family in ['l','u','s','d']:
  names=[k for k,g in menu() if k.startswith(family)]
  w={k:[mean([q for q in z if q['name']==k and q['price']==p])for p in ['occ','r']]for k in names}
  print(family,[(k,np.round(w[k],5).tolist())for k in sorted(w,key=lambda k:-w[k][0])[:5]])
  if family=='s':
   for m in range(4):print(m,[np.round(w[k][0],5).item()for k in names if k.startswith('s'+str(m))])
if __name__=='__main__':
 with ProcessPoolExecutor(5)as f:z=sum(f.map(calc,ids('learn')),[])
 write('gridfit',z);summary(z)
