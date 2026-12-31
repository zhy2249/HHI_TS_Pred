from scope6 import *
import numpy as np,math
def levels():
 # Weighted integer Lloyd-Max optimum over all monotone three-class partitions.
 ar=read('areas')
 hist=[sum(int(q[f'b{i}'])for q in ar if q['role']=='fit')for i in range(16)]
 def solve(lo,hi):
  return min((sum(hist[v]*(v-z)**2 for v in range(lo,hi+1)),z)for z in range(lo,hi+1))
 candidates=[]
 for i,j in itertools.combinations(range(1,15),2):
  r=[solve(1,i),solve(i+1,j),solve(j+1,15)]
  candidates.append((sum(t[0]for t in r),i,j,*[t[1]for t in r]))
 s,i,j,a,b,c=min(candidates)
 r=dict(hist=hist,cut=[i,j],centres=[a,b,c],err=s,total=sum(hist[1:]),map=[0]+[a if l<=i else b if l<=j else c for l in range(1,16)])
 put(meta/'grid.json',r);log(r);return r
cmap={int(q['field']):1+int(q['col'])for q in fields}
def convert(x,u,labels,exact=False):
 assert x.shape[0]==u.shape[0]
 p=np.array(labels,dtype='i4')[u[:,4:]]
 z=(p!=0);cnt=z.sum(axis=1)
 s=p.sum(axis=1);small=p.min(axis=1);high=p.max(axis=1)
 low=np.where(z,p,16).min(axis=1);last=p[:,4];w=u[:,3].astype('i4')
 a=np.abs(p[:,0]+p[:,1]-p[:,2]-p[:,3]);b=np.abs(p[:,0]-p[:,1]+p[:,2]-p[:,3])
 updates=[last,np.where(last,32+w-last,0),low,high,high-low,s,32+w-low,32+w-high,96+w*cnt-s,((p<w[:,None])&z).sum(axis=1),(p>w[:,None]).sum(axis=1),a,b,a>b,cnt]
 for j,v in enumerate(updates):
  v=np.where(cnt,v,0)
  if exact:assert np.array_equal(v,x[:,cmap[250+j]]),(j,int(np.count_nonzero(v!=x[:,cmap[250+j]])))
  else:x[:,cmap[250+j]]=v
 if not exact:x[:,cmap[265]:cmap[281]+1]=0
def trans(k,x,r):
 u=np.memmap(traces/k/'area.dat',mode='r',dtype='<u2').reshape(-1,9)
 assert np.array_equal(x[:,1],u[:,0]) and np.array_equal(x[:,2],u[:,1])
 convert(x,u,np.arange(16),True);convert(x,u,r['map'])
def pack():
 while not(tables/'areas.csv').exists():time.sleep(1)
 rec=levels()
 for g in (0,1):
  t=models/('datatwo'+str(g));inp=np.memmap(models/f'dataclip{g}',mode='r',dtype='<u2').reshape(-1,D)
  with t.open('wb')as dest:
   for v in read('shards'):
    if int(v['bank'])!=g:continue
    k=v['case'];u=np.memmap(traces/k/'area.dat',mode='r',dtype='<u2').reshape(-1,9)
    ix0=np.flatnonzero((u[:,0]>=10)==g)
    if len(ix0)>24576:ix0=np.sort(np.random.default_rng(int(v['seed'])).choice(ix0,24576,replace=False))
    first=int(v['first']);x=np.array(inp[first:first+int(v['n'])],copy=True);u=u[ix0]
    assert np.array_equal(x[:,[1,2,0]],u[:,:3])
    convert(x,u,np.arange(16),True);convert(x,u,rec['map'])
    x.tofile(dest);dest.flush();os.fdatasync(dest.fileno());os.posix_fadvise(dest.fileno(),0,0,os.POSIX_FADV_DONTNEED)
  assert len(inp)*D*2==t.stat().st_size
  for a in ('teacher','finalteacher','n','w'):reuse(models/f'{a}two{g}',models/f'{a}clip{g}')
  log('prepared two',g,sha(t))
 for v in read('areas'):
  if v['role'] in ('test','hold'):
   k=v['case'];x=np.memmap(trace(k),mode='c',dtype='<u2').reshape(-1,D)
   trans(k,x,rec);x.tofile(traces/k/'two.dat')
if __name__=='__main__':
 from learn6 import runfit
 pack();runfit([38,37,36],1);log('ready two')

