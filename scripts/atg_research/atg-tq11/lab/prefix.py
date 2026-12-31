from extract import *
import collections
def prefix(a,meta):
 # Axis events only before the suffix. Exclude TS and CBF.
 cid=a['c'];events=(((cid>=711)&(cid<789))|((cid>=1125)&(cid<1203)))&(a['phase']==6)&(a['plane']==1)&(a['axis']<=2)&(a['axis']>0)
 k=np.flatnonzero(events);x=a[k]
 if not len(x):return None
 y=x['axis']==2;threshold=np.where(y,x['hy'],x['hx'])
 start=np.flatnonzero((~y&(threshold==0))|(y&(x['maxX']==0)&(threshold==0)))
 assert start[0]==0
 count=np.diff(np.r_[start,len(x)]);who=np.repeat(np.arange(len(start)),count)
 gx=np.add.reduceat(x['truth']*(~y),start);gy=np.add.reduceat(x['truth']*y,start)
 assert np.all((np.where(y,gy[who],gx[who])>threshold)==x['truth'])
 assert np.all((x['maxX']==x['maxX'][start[who]])&(x['maxY']==x['maxY'][start[who]]))
 old=lut[x['r'],x['truth']]
 forest=np.frombuffer(meta,dtype=[('j','<u4'),('r','<u2',(54,))])
 idx=np.searchsorted(forest['j'],k[start],side='right')-1
 assert min(idx)>=0
 node=forest['r'][idx]
 z={c:x[c][start]for c in 'inter mode prediction maxX maxY reverse qtdepth mask'.split()}
 z.update(r=x['r'],c=x['c'],t=threshold,axis=x['axis'],truth=x['truth'],cost=old,which=who.astype('i4'),gx=gx.astype('i2'),gy=gy.astype('i2'),count=count.astype('u1'),node=node)
 return z
def job2(q):
 i=q['i'];k=q['case'];acc=[];audit=[];n=0;match=0
 for fr in range(32):
  a,_,src=obtain(q,fr);name=f'trace/{k}/{fr}.nodes';entry=js(R4/'trace'/k/'receipt.json')
  z,h=nodes[name]
  with zipfile.ZipFile(z)as f:b=f.read(name)
  assert digest(b)==h==entry['files'][str(fr)+'.nodes']
  d=prefix(a,b)
  if d is None:continue
  d['fr']=np.full(len(d['count']),fr,'u1');d['which']+=n;n+=len(d['count'])
  start=a[(a['phase']==8)&(a['plane']==1)&(a['edge']==2)&(a['kind']==1)]
  if len(start)==len(d['fr']):
   match+=np.sum((d['gx']==start['hx'])&(d['gy']==start['hy']))
  audit.append(dict(i=i,fr=fr,n=len(d['count']),marks=len(start),hash=h));acc.append(d)
 x={k:np.concatenate([z[k]for z in acc]) for k in acc[0]}
 np.savez_compressed(data/f'P{i}.npz',**x)
 print(i,n,match,round(x['cost'].sum()/32768/int(q['bits'])*100,3),flush=True)
 return audit
nodes={k:(f.with_suffix('').with_suffix('.zip'),v[0])for f in sorted(AR.glob('E104_features-0*.files.json')) for k,v in js(f).items() if k.endswith('.nodes')}
if __name__=='__main__':
 with cf.ProcessPoolExecutor(4)as f:t=sum(f.map(job2,low),[])
 write('nodes',t,data)
