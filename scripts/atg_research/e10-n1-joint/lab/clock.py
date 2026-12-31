from native import *
import random
cores={r['case']:int(r['core'])for r in fd('order')}
head=['Current','R-ALL','ER1','H-ALL','Pr-ALL','L28-ALL']
other=['FD2']+[q['name']for q in get('candidates')if q['name']not in head]
singles=list(dict.fromkeys(aliases[t+'-'+str(k)]for t in ['R','H','B','L','H56','B56','L28','Pr','L40','L27']for k in range(1,5)))
integrate=[t+'-'+scope for t in ['R','Pr','H','L28','B56']for scope in ['Full','Six']]
def makeplan():
 print('sets',len(other),len(singles),len(integrate),flush=True)
 items=[]
 for ix,k in enumerate(cores):
  j=0
  def push(a,n,h):
   nonlocal j
   items.append(dict(block=a,case=k,core=cores[k],trial=j,round=n,name=h));j+=1
  push('main',0,'Current');push('main',0,'R-ALL')
  a=head.copy();random.Random(1718+ix).shuffle(a)
  for i in range(6):
   for n in (0,1,5,2,4,3):push('main',i+1,a[(i+n)%6])
  for stage,deck in [('joint',other),('single',singles),('integration',integrate)]:
   q=deck.copy();random.Random(84500+ix+len(deck)).shuffle(q)
   added=['Current']if stage!='joint'else ['Current','R-ALL']
   perm=added.copy()
   for r in range(0,len(q),10):perm+=q[r:r+10]+added
   for u in perm:push(stage,1,u)
   for u in perm[::-1]:push(stage,2,u)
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
  if stage=='main'and u!='Current':mates+=['R-ALL','ER1']
  if stage=='joint'and u!='Current':mates+=['R-ALL']
  if stage=='single'and u!='Current':mates+=['R-'+u.split('-')[1]]
  if stage=='integration'and u!='Current':mates+=['R-'+u.split('-')[1]]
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
    n=6 if stage=='main'else 2;ratios=[]
    for j in range(1,n+1):
     g=100*sum(sec(u,k,j) for k in ks)/sum(sec(b,k,j)for k in ks)
     ratios.append(g);runs.append(dict(**hdr,round=j,pct=g))
    peak=max(per,key=lambda t:t['pct'])
    leave=[100*(num-x['time'])/(den-x['anchor'])for x in per]
    dur.append(dict(**hdr,n=n,pct=num/den*100,seconds=num,anchor=den,low=min(ratios),high=max(ratios),faster=sum(t['pct']<100 for t in per),leave_low=min(leave),leave_high=max(leave),worst=peak['case'],peak=peak['pct']))
 for k,d in [('timing',dur),('elapsed',z),('rounds',runs)]:write(tables/f'{k}_{stage}.csv',d)
def go():
 plan=makeplan();write(tables/'schedule.csv',plan);assert len(cores)==16
 assert appid(anchor)==fd('cpu1')[0]['app'] or appid(anchor)=='181aee413cb11bca5a8d504186ae207b000bf9c129b670fb97cdd67adb109603'
 assert appid(old)==rd(tables/'guard.json')['original']
 for stage in ('main','joint','single','integration'):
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
  write(tables/f'cpu_{stage}.csv',x);summarize(stage);log('done',stage,len(x),max(int(q['kib'])for q in x));os.sync()
 for tag in ['timing','elapsed','cpu','rounds']:
  write(tables/(tag+'.csv'),sum([get(tag+'_'+s)for s in ('main','joint','single','integration')],[]))
if __name__=='__main__':go()
