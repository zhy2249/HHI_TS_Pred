from native import *
import random
cores={r['case']:int(r['core'])for r in fd('order')}
stages={
'main':(6,'Current old:N5-R N5-R N5-S N5-M old:N4-R N4-R N4-S N4-M R-45 S-45 M-45'.split()),
'family':(4,'Current old:N2-R N2-R N2-S old:N3-R N3-R N3-S old:N6-R N6-R N6-S N6-P'.split()),
'joint':(4,'Current R-5 S-5 P-5 R-F S-F S-only45_F P-F old:R-F R-MF S-MF P-MF'.split()),
'child':(2,['Current']+[key(g,l)+'.'+str(i+1)for g in priority for i in range(ntag[g])for l in ['R','S']]+['N4-R.12','N4-S.12']),
'other':(2,'Current N2-R N2-Free N2-Fixed N2-Hist N3-R N3-M N3-Hist N4-R N4-W4 N4-K N4-Rich N5-R N5-P N5-K N5-W4 N5-L N5-FreeEq N5-RichEq N6-R N6-M N6-Max N6-Big R-45 P-45 K-45 R-5 K-5 M-5 R-6 S-6 R-M6 S-M6'.split())
}
def makeplan():
 items=[]
 for ix,k in enumerate(cores):
  j=0
  def push(a,n,h):
   nonlocal j
   items.append(dict(block=a,case=k,core=cores[k],trial=j,round=n,name=h));j+=1
  push('main',0,'Current');push('main',0,'S-45')
  for si,(a,(nn,deck))in enumerate(stages.items()):
   assert len(deck)==len(set(deck))
   for j0 in range(nn//2):
    q=deck.copy();random.Random(68400+ix+si*1000+100*j0).shuffle(q)
    if nn==2:
     q.remove('Current');q=['Current']+sum([q[i:i+10]+['Current']for i in range(0,len(q),10)],[])
    for u in q:push(a,2*j0+1,u)
    for u in reversed(q):push(a,2*j0+2,u)
 return items

def summarize(stage):
 raw=get('cpu_'+stage);pool=cc.defaultdict(list)
 for q in raw:
  assert q['status']=='0' and q['frames']==tests[q['case']]['frames']
  if q['round']!='0':pool[q['name'],q['case']].append(q)
 dur=[];z=[];runs=[]
 def sec(u,k,r=0):return stats.median(float(a['cpu'])for a in pool[u,k]if not r or int(a['round'])==r)
 for u in dict.fromkeys(q['name']for q in raw):
  mates=['Current']
  if u!='Current':
   h=u.split(':')[-1];r=real(tab[real(h),]['ref'])
   if r in stages[stage][1]:mates.append(r)
   if 'old:'+r in stages[stage][1]:mates.append('old:'+r)
   if stage=='joint' and h.endswith('MF'):mates+=['R-F','old:R-F']
   if stage=='main' and u.endswith('-45'):mates+=['N4-'+u[0],'N5-'+u[0]]
  mates=list(dict.fromkeys(mates))
  for b in mates:
   if u==b and b!='Current':continue
   for c in cfgs:
    ks=[k for k in cores if k.startswith(c)];assert len(ks)==8
    hdr=dict(block=stage,trial=u,ref=b,cfg=c);per=[]
    for k in ks:
     assert len({t['core']for t in pool[u,k]+pool[b,k]})==1
     a=sec(u,k);t=sec(b,k)
     per.append(dict(**hdr,case=k,core=cores[k],time=a,anchor=t,pct=a/t*100))
    z+=per;num=sum(t['time']for t in per);den=sum(t['anchor']for t in per)
    n=stages[stage][0];ratios=[]
    for j in range(1,n+1):
     g=100*sum(sec(u,k,j) for k in ks)/sum(sec(b,k,j)for k in ks)
     ratios.append(g);runs.append(dict(**hdr,round=j,pct=g))
    peak=max(per,key=lambda t:t['pct'])
    leave=[100*(num-x['time'])/(den-x['anchor'])for x in per]
    dur.append(dict(**hdr,n=n,pct=num/den*100,seconds=num,anchor=den,low=min(ratios),high=max(ratios),faster=sum(t['pct']<100 for t in per),leave_low=min(leave),leave_high=max(leave),worst=peak['case'],peak=peak['pct']))
 for k,d in [('timing',dur),('elapsed',z),('rounds',runs)]:write(tables/f'{k}_{stage}.csv',d)
def go():
 plan=makeplan()
 for task in plan:
  name=task['name'];k=task['case'];path0=storebit(name.split(':')[-1],k);assert path0.is_file(),(k,name)
 write(tables/'schedule.csv',plan);assert len(cores)==16
 assert appid(anchor)==fd('cpu1')[0]['app'] or appid(anchor)=='181aee413cb11bca5a8d504186ae207b000bf9c129b670fb97cdd67adb109603'
 assert appid(old)==rd(tables/'guard.json')['original']
 for stage in stages:
  def lane(i):
   v=[]
   for a in plan:
    if a['block']!=stage or a['core']!=i:continue
    k=a['case'];n=str(a['trial'])
    t=verify(a['name'],k,root/'clock'/k,n,i)
    v.append(dict(block=stage,trial=a['trial'],round=a['round'],**t))
    if len(v)%64==0:log(stage,i,len(v))
   return v
  with cf.ThreadPoolExecutor(6)as th:x=sum(th.map(lane,range(0,12,2)),[])
  write(tables/f'cpu_{stage}.csv',x);summarize(stage);log('done',stage,len(x),max(int(q['kib'])for q in x));
 for tag in ['timing','elapsed','cpu','rounds']:
  write(tables/(tag+'.csv'),sum([get(tag+'_'+s)for s in stages],[]))
if __name__=='__main__':go()
