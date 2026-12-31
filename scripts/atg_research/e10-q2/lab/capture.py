from observe import *
from paths import origin0,bankpath
import numpy as np
def dr(k):return root/'raw'/k
def obsfile(k,g):return dr(k)/f'g{g}.dat'
def widthraw(g):return 8+lens[g]
def read0(k,g):
 return np.memmap(obsfile(k,g),mode='r',dtype='u1').reshape(-1,widthraw(g))
@lru_cache(None)
def hashobs():return sha(obs)
def one(k,cpu):
 train=k in prior;z=prior[k] if train else cases[k]
 w=dr(k);w.mkdir(parents=True,exist_ok=True);done=w/'done.json'
 if done.exists():
  x=rd(done);assert x['app']==hashobs()and x['source']==z['source']
  return x
 src,md,_=origin0(k);assert sha(src)==z['source'] and len(md)==int(z['frames'])
 if train:put(w/'training.seed',str(list(W0).index(k)+20261228)+'\n')
 t=run([obs,'-b',src,'--SEIDecodedPictureHash=1'],w,'capture',cpu)
 assert re.findall(r'\[MD5:([\w,]+),\(OK\)\]',(w/'capture.log').read_text())==md,k
 if not train:original=np.memmap(bankpath(k),mode='r',dtype='<u2').reshape(-1,7)
 x=dict(case=k,role=z['role'] if train else z['window'],seq=z['seq'],cfg=z['cfg'],qp=z['qp'],frames=z['frames'],source=z['source'],app=hashobs(),kib=t['kib'])
 for g in groups:
  a=[r for r in rows(w/'n.csv')if int(r['f'])==g]
  assert len(a)==4
  file=obsfile(k,g);n=sum(int(r['kept'])for r in a)
  assert file.stat().st_size==n*widthraw(g)
  if n:
   data=read0(k,g)
   assert np.all(data[:,8:8+width[g]]<64)
   if not train:
    ctx=original[:,0]&2047
    ref=original[((ctx>=70)&(ctx<107))if g==2 else((ctx>=1219)&(ctx<1226))]
    assert len(ref)==n and np.all(ref[:,6]>>8==20)
    for j,b in enumerate([0,1,4]):
     assert np.array_equal(data[:,j*2].astype('u2')+data[:,2*j+1].astype('u2')*256,ref[:,b]),(k,g,b)
    del ref
   del data
  x[f'h{g}']=sha(file)
  x[f'count{g}']=' '.join(r['count']for r in a)
  x[f'kept{g}']=' '.join(r['kept']for r in a)
  cold(file)
 if not train:del original
 put(done,x);return x
def group0(keys,tag,n=3):
 def worker(i):
  a=[]
  for j,k in enumerate(keys[i::n]):
   a.append(one(k,i*2))
   if not j%6:log(tag,i,j,k)
  return a
 with cf.ThreadPoolExecutor(n)as th:a=sum(th.map(worker,range(n)),[])
 d={t['case']:t for t in a};write(tables/(tag+'.csv'),[d[k]for k in keys]);log('checked',tag,len(d),max(v['kib']for v in a))
def go():
 assert set(W0)==set(prior)and not ({r['source']for r in prior.values()}&{r['source']for r in cases.values()})
 assert not ({r['seq'].lower()for r in prior.values()}&{r['seq'].lower()for r in cases.values()})
 group0(['LB_BQMall_s64_f32_q22','RA_Johnny_s64_n33_q27',next(iter(prior))],'pilot')
 group0(list(prior),'inputs',3)
 group0(list(cases),'validation',3)
if __name__=='__main__':go()

