from scope6 import *
def compute():
 plan=read('schedule');raw=read('timings')
 assert len(plan)==len(raw)==3216
 lookup=ix(raw,'case','ord');program=ix(read('binaries'),'method')
 bank=ix(read('points'),'case','mode')
 sig={r['case']:r['stream']for r in read('refstreams')}
 for p0 in plan:
  t=lookup[p0['case'],p0['ord']]
  assert all(v==t[k]for k,v in p0.items())
  assert t['verified']==cat[t['case']]['frames'] and t['status']=='0'and program[t['method'],]['sha']==t['binary']
  i=int(t['mode']);k=t['case'];assert t['stream']==(sig[k]if i==-1 else bank[k,str(max(0,i))]['stream'])
 ar=[];qps=[];repeat=[];noise=[];match=[];cal=[];keyed=cc.defaultdict(list);refpairs=cc.defaultdict(list)
 core={};modes=sorted(set(int(v['mode']) for v in raw))
 for v in raw:
  if v['round']=='W':continue
  i=int(v['mode']);k=v['case'];r=int(v['round'])
  assert core.setdefault(k,v['core'])==v['core']
  keyed[k,i].append((r,float(v['cpu'])))
  refpairs[k,r].append(v)
 def med(k,i,r=0,n=6):return stats.median(q for j,q in keyed[k,i]if j<=n and (not r or j==r))
 def total(keys,i,r=0,n=6):return sum(med(k,i,r,n)for k in keys)
 def rat(keys,i,b=0,r=0,n=6):return 100.0 if i==b else 100*total(keys,i,r,n)/total(keys,b,r,n)
 near=cc.defaultdict(list)
 for (k,r),ls in refpairs.items():
  ls.sort(key=lambda x:int(x['ord']))
  for t,v in enumerate(ls):
   i=int(v['mode'])
   if i in (-1,0):continue
   for b in [0,-1]:
    left=next(y for y in reversed(ls[:t])if int(y['mode'])==b)
    right=next(y for y in ls[t+1:]if int(y['mode'])==b)
    near[k,i,b].append(float(v['cpu'])*2/(float(left['cpu'])+float(right['cpu'])))
 for c in cfgs:
  keys=[k for k,q in cat.items()if q['config']==c];assert len(keys)==8
  for b in (0,-1):
   vals=[100*x/med(k,b)for k in keys for j,x in keyed[k,b]]
   quant=stats.quantiles(vals,n=10,method='inclusive')
   noise.append(dict(cfg=c,ref=name(b),count=len(vals),p10=quant[0],p50=quant[4],p90=quant[8]))
  for i in modes:
   n=max(j for j,x in keyed[keys[0],i]);assert n in [2,4]
   rec=dict(cfg=c,method=name(i),mode=i,rounds=n)
   part=[]
   for k in keys:
    hits=keyed[k,i]
    assert len(hits)==(20 if i in (0,-1)else n)and len(set(t[0]for t in hits))==n
    a=dict(**rec,case=k,seq=cat[k]['sequence'],qp=cat[k]['qp'],core=core[k],cpu=med(k,i),ref=med(k,0),v5=med(k,-1),ratio=rat([k],i),vs_v5=rat([k],i,-1),**{f'R{j}':rat([k],i,0,j)if j<=n else''for j in range(1,5)})
    qps.append(a);part.append(a)
   for j in range(1,n+1):
    repeat.append(dict(**rec,repeat=j,cpu=total(keys,i,j),ref=total(keys,0,j),v5=total(keys,-1,j),ratio=rat(keys,i,0,j),vs_v5=rat(keys,i,-1,j)))
   spread=[t['ratio']for t in repeat[-n:]];vs=[t['vs_v5']for t in repeat[-n:]]
   peak=max(part,key=lambda q:q['ratio'])
   ar.append(dict(**rec,cpu=total(keys,i),ref=total(keys,0),v5=total(keys,-1),ratio=rat(keys,i),vs_v5=rat(keys,i,-1),vs_full=rat(keys,i,31),vs_off=rat(keys,i,-2),low=min(spread),high=max(spread),peak=peak['ratio'],worst=peak['case'],v5_low=min(vs),v5_high=max(vs),faster_points=sum(t['vs_v5']<100 for t in part),faster_rounds=sum(v<100 for v in vs),**{s:rat([k for k in keys if cat[k]['sequence']==s],i)for s in ('BQMall','Johnny')},**{f'Q{t}':rat([k for k in keys if int(cat[k]['qp'])==t],i)for t in (22,27,32,37)}))
   if i not in (0,-1):
    for b in (0,-1):
     v=100*sum(med(k,b)*stats.median(near[k,i,b])for k in keys)/total(keys,b)
     cal.append(dict(**rec,reference=name(b),ratio=rat(keys,i,b),nearby=v,delta_pp=v-rat(keys,i,b)))
  pairs=[(23,19),(27,19),(31,23),(31,27),(31,19),(35,31),(38,31),(27,31),(38,35),(34,23),(37,23),(19,23),(33,4),(36,4)]+[(i,-1)for i in selected()]+[(31^m,31) for m in switches]+[(100+(31^m),31)for m in switches]+[(100+m,m)for m in strict]
  for i,j in list(dict.fromkeys(pairs)):
   n=min(max(v[0]for v in keyed[keys[0],k])for k in (i,j))
   d=[rat(keys,i,j,r)for r in range(1,n+1)]
   match.append(dict(cfg=c,mode=i,ref=j,method=name(i),reference=name(j),rounds=n,full=rat(keys,i,j),ratio=rat(keys,i,j,0,n),low=min(d),high=max(d),wins=sum(v<100 for v in d),faster=sum(rat([k],i,j,0,n)<100 for k in keys)))
 return dict(timing=ar,clock_points=qps,rounds=repeat,jitter=noise,nearby=cal,paired=match)
if __name__=='__main__':
 for k,v in compute().items():write(tables/(k+'.csv'),v)
 log('checked timing')

