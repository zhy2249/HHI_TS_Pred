"""Same point, same CPU. Only compare repetitions available in both arms."""
from scope import *
def paired():
 pairs=[];data=[];per=cc.defaultdict(list)
 pairs=[(int(r['mode4']),int(r['mode8'])) for r in read('widths')if r['cfg']=='LB']
 pairs += [(i,j)for i,j in [(-4,-3),(-4,227),(-3,127),(327,127),(227,327),(427,227),(527,227),(620,0),(120,620),(220,620),(121,620),(221,620),(223,620),(227,620),(127,620),(127,120),(227,220),(121,120),(221,220),(223,221),(227,221),(227,223)]]
 assert len(set(pairs))==len(pairs)
 for r in read('timings'):
  if r['round']!='W':per[r['case'],int(r['mode']),int(r['round'])].append(float(r['cpu']))
 records=ix(read('timing'),'cfg','mode')
 for c in cfgs:
  ks=[k for k,u in cat.items() if u['config']==c]
  for i,j in pairs:
   a=records[c,str(i)];b=records[c,str(j)]
   n=min(int(a['rounds']),int(b['rounds']))
   def med(k,z,t0=0):
    v=sum([per[k,z,t] for t in range(1,n+1) if not t0 or t==t0],[])
    assert v
    return stats.median(v)
   ratios=[100*med(k,i)/med(k,j) for k in ks]
   def rat(t=0):return 100*sum(med(k,i,t)for k in ks)/sum(med(k,j,t)for k in ks)
   ticks=[rat(t+1)for t in range(n)]
   data.append(dict(cfg=c,mode=i,ref=j,method=prof(i),reference=prof(j),all_rounds=100*float(a['cpu'])/float(b['cpu']),matched=n,ratio=rat(),low=min(ticks),high=max(ticks),faster_rounds=sum(t<100 for t in ticks),faster_points=sum(t<100 for t in ratios),best=min(ratios),worst=max(ratios)))
 return data
if __name__=='__main__':write(tables/'paired_cpu.csv',paired())
