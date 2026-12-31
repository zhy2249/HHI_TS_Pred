from fit import *
import numpy as np
def verify():
 verif=[]
 for x in read('capture'):
  k=x['case'];f=traces/k/'n1v5.dat';assert x['trace']==sha(f) and x['source']==sha(origin(k)['file']) and x['log']==sha(f.parent/'read.log'),k
  assert x['binary']==sha(bin0/'Observer')
 assert len(read('capture'))==153
 D=len(fd)+1
 for g in (0,1):
  z=rd(meta/f'teacher{g}.json')
  assert sha(models/f'finalteacher{g}')==z['sha'] and sha(models/f'teacher{g}')==z['initial']
  x=np.memmap(models/f'data{g}',mode='r',dtype='<u2').reshape(-1,D)
  w=np.fromfile(models/f'w{g}',dtype='f4');n=0
  for t in read('shards'):
   if int(t['bank'])!=g:continue
   a=np.memmap(traces/t['case']/'n1v5.dat',mode='r',dtype='<u2').reshape(-1,D)
   ind=np.flatnonzero((a[:,1]>=10)==g)
   if len(ind)>24576:ind=np.sort(np.random.default_rng(int(t['seed'])).choice(ind,24576,replace=False))
   assert np.array_equal(a[ind],x[n:n+len(ind)])and np.all(w[n:n+len(ind)]==np.float32(t['weight']))
   n+=len(ind)
  assert n==len(x)==len(w)==z['n']
  verif.append(dict(bank=g,n=n,data=sha(models/f'data{g}'),weights=sha(models/f'w{g}'),teacher=z['sha'],check='verified'))
 for r in read('development'):
  data=rd(models/(r['key']+'.json'));assert len(data['tables'])==axes[int(r['axis'])][2]
 write(tables/'integrity.csv',verif)
 log('integrity OK')
if __name__=='__main__':
 verify()
 jobs=[(name,i)for name in ['Fresh','Shape','Deep','Near','Trim','Plus']for i in range(2)]+[('Decomp',i) for i in (2,3,4)]
 poolrun(jobs,[3,5,7,9,11])
 write(tables/'development2.csv',sum([rd(root/'work'/f'{n}{j}/record.json')['rows']for n,j in jobs],[]))
 log('ready',len(jobs))
