from params import *
import math
import numpy as np
def setup():
 old=ix(rows(n/'tables/bvi_sources.csv'),'case')
 observe=sha(n/'bin/Observer')
 schema=sha(n/'HHI/source/Lib/CommonLib/N1Engine.inl')
 assert schema==sha(cm/'N1Engine.inl') or schema=='304404045a3881834abf873c4b9f441368516628a7c596c7d13100f0d7898227'
 assert observe=='69c2dddb0e388939c5d42887e8273181bacca3383a5e0f2102deab02ab3689fe'
 files=[(models/f'in{j}').open('wb')for j in range(4)]
 start=[0]*4;manifest=[];records=[];test=[];audit=[]
 for k in sorted(list(bvi)+list(cat),key=lambda k:(['fit','dev','test'].index(role(k)),k)):
  v=bvi[k]if k in bvi else cases[k];d0=traces/k;f=d0/'n1.dat';q=rd(d0/'ok.json')
  src=sha(v['file']);s=sha(f)
  assert src==v['sha256']==q['trial']['src'] and s==q['digest']and q['status']==0 and q['trial']['binary']==observe and q['trial']['schema']==schema
  assert re.findall(r'\[MD5:([0-9a-f,]+),\(OK\)\]',(d0/'read.log').read_text(errors='replace'))==v['md5']
  assert q['md5']==int(v['frames']) and q['length']==f.stat().st_size
  if k in bvi:assert src==old[k,]['stream']and old[k,]['log']==sha(v['log'])
  else:assert cat[k]['source']==src and sha(v['log'])==cat[k]['log']
  a=np.fromfile(f,'u1').reshape(-1,132)
  assert np.all(a[:,1]<=1)and np.all(a[:,4]<25)and np.all(a[:,5]==a[:,2]//2+128*a[:,3])and np.max(a[:,3])<=1
  assert np.all((a[:,0]&2)!=0)and np.all(a[:,0]<=31)and np.all(((a[:,0]&16)==0)|((a[:,0]&13)==13))
  kind=np.searchsorted([10,16,21],a[:,4],side='right')
  for j in range(4):
   ii=np.flatnonzero(kind==j);t=len(ii)
   if k in bvi and t>8192:
    seed=int.from_bytes(hashlib.sha256((k+'-N1v3-'+str(j)).encode()).digest()[:8],'little')
    ii=np.sort(np.random.default_rng(seed).choice(ii,8192,replace=False))
   count=len(ii)
   r=dict(case=k,cfg=v['config'],role=role(k),seq=v['seq'],qp=v['qp'],frames=v['frames'],kind=j,events=t,kept=count,old=min(768,t)if k in bvi else t,hash=s,src=src,binary=observe,kib=q['kib'])
   (records if k in bvi else test).append(r)
   if k in bvi and t:
    b=start[j];end=b+count;start[j]=end
    a[ii].tofile(files[j]);weight=t/count*np.clip(math.sqrt(18000/t),.4,3.)
    manifest.append(dict(kind=j,case=k,role=role(k),cfg=v['config'],events=t,n=count,start=b,end=end,initial=weight))
   if k in cat:
    for m in (1,2,4,8,16):audit.append(dict(case=k,cfg=v['config'],kind=j,mask=m,events=t,available=int(np.count_nonzero(a[ii,0]&m))))
 for j,f in enumerate(files):f.close();assert (models/f'in{j}').stat().st_size==start[j]*132
 for r in ('fit','dev'):
  for j in range(4):
   group=[q for q in manifest if q['role']==r and q['kind']==j]
   for c in cfgs:
    sub=[q for q in group if q['cfg']==c];scale=.5*sum(x['n']for x in group)/sum(x['initial']*x['n']for x in sub)
    for q in sub:q['weight']=q['initial']*scale
 write(tables/'shards.csv',manifest);write(tables/'samples.csv',records);write(tables/'test_trace.csv',test)
 write(tables/'availability.csv',audit);write(tables/'bvi_sources.csv',list(old.values()))
 put(meta/'sampled.json',{f'in{j}':sha(models/f'in{j}')for j in range(4)})
 log('shards',start,sum(start),sum(t['events']for t in records),sum(t['old']for t in records),sum(t['events']for t in test))
if __name__=='__main__':setup()
