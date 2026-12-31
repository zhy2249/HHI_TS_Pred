from train import *
def model(name):
 a=(models/name).read_text().strip().splitlines()
 f,cap,bits,n=map(int,a[0].split());v=[list(map(int,q.split()))for q in a[1:]]
 assert n==len(v) and n<=budgets[f]and all(len(z)==71 for z in v)
 assert all(min(z[7:])>=0 and max(z[7:])<1<<bits for z in v)
 return f,cap,bits,v
def controls(g):
 tag=f'N{g}_select_M'
 f,cap,bits,src=model(tag)
 r=[]
 for j,x in enumerate(src):
  q=x[:];q[1:5]=[int(j%ntag[g]==v)for v in range(4)];r.append(q)
 seed=f'N{g}_disjoint'
 put(models/seed,f'{g} {cap} {bits} {len(r)}\n'+''.join(' '.join(map(str,z))+'\n'for z in r))
 seedN=f'N{g}_sign'
 signed=[x.copy() for x in src]
 for x in signed:x[1:5]=[int(t!=0) for t in x[1:5]]
 put(models/seedN,f'{g} {cap} {bits} {len(src)}\n'+''.join(' '.join(map(str,z))+'\n'for z in signed))
 return seed,seedN
def runset(g,phase,pin):
 def do(tag,n,cap,pool,field,s,bits,bal,seed):
  return fit(g,tag,n,cap,pool,field,s,bal,bits,phase,1,6,seed,pin)
 a=[]
 for name,(n,cap,k,field,bits,bal) in pilots(g).items():
  seed=f'N{g}_select_{name}'
  if phase=='final' and name not in finals[g]:continue
  a.append(do(name,n,cap,k,field,165,bits,bal,seed))
 n,cap,_,_,bits,_=pilots(g)['M'];seed=f'N{g}_select_M'
 pvt,gate=controls(g)
 for label,policy,start in [('Equal',0,seed),('Private',-1,pvt),('Mask',1,seed)]:
  a.append(do(label,n,cap,policy,'fast',165,bits,0,start))
 if g in (4,5):
  a.append(do('Pack',n,cap,2,'fast',165,4,0,seed))
  a.append(do('LowPenalty',n,cap,2,'fast',55,bits,0,seed))
 if g!=6:
  a.append(do('Fixed',budgets[g],short[g],2,'C',165,bits,0,'orig'))
 else:
  a.append(do('Fixed',70,70,0,'C',165,bits,0,'orig'))
 return a
finals={g:set(pilots(g))for g in priority}
def execute(stage):
 def lane(k):
  out=[]
  for g in ([5,2,3]if k==0 else[4,6]):
   a=runset(g,stage,k*2);write(tables/f'{stage}{g}.csv',a);out+=a
  return out
 with cf.ThreadPoolExecutor(2)as th:v=sum(th.map(lane,[0,1]),[])
 write(tables/(stage+'_training.csv'),v)
if __name__=='__main__':execute('dev')
