from price5 import *
from build5 import build
import bdv5
def supplement(ids0):
 m=read('models');b=read('banks');q=read('points');w=read('cost')
 for i in ids0:
  if i<49:
   keys=[rateNames[(i-31)//2]+str(g)+('a' if i%2 else 'h') for g in (0,1)]
   ar=[rd(models/(key+'.json'))for key in keys]
  elif i<51:
   v0=entry(1);v1=entry(21)
   keys=['Fresh0h','M1']if i==49 else['M1','Fresh1h']
   ar=[v1[0],v0[1]]if i==49 else[v0[0],v1[1]]
  else:
   keys=rd(meta/f'keys{i}.json');ar=[rd(models/(key+'.json'))for key in keys]
  put(mpath(i),ar);item,rec=stats0(i,ar,keys)
  if any(int(x['mode'])==i for x in m):
   assert next(x['digest']for x in m if int(x['mode'])==i)==item['digest']
  else:m.append(item);b+=rec
  put(bin0/str(i)/'E10Models.inl',compile_source(i,ar))
 f=str(min(ids0));loc='replay'+f
 put(meta/f'freeze{f}.json',{str(i):sha(mpath(i))for i in ids0})
 with cf.ThreadPoolExecutor(2)as pool:
  wip=pool.submit(lambda: [build(i) for i in ids0])
  go(ids0,loc,f)
  for k in ev+['cropLB','cropRA']:
   for i in ids0:shutil.copy2(root/loc/k/f'{i}.bin',root/'replay'/k/f'{i}.bin')
  update=[z for z in read('points'+f)if int(z['mode'])in ids0]
  cst=[z for z in read('cost'+f)if int(z['mask'])in ids0]
  if not any(int(x['mode']) in ids0 for x in q):q+=update;w+=cst
  for fname,rows0 in [('models',m),('banks',b),('points',q),('cost',w)]:write(tables/(fname+'.csv'),rows0)
  bdv5.results();log('priced')
  wip.result()
if __name__=='__main__':
 while not(tables/'development3.csv').exists():time.sleep(1)
 supplement(list(range(31,51)))
