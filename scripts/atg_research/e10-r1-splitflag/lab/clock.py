from native0 import *
import random
sets={r['case']:int(r['core'])for r in fd('order')}
anchors=['Current','C','T9','FD2']
others=['A','B','C','T9','T6','T7','T8','T11','T9-A','T9-C']
family=['N1-C','N1-T9','Six-C','Six-T9','Full-C','Full-T9']
def schedule():
 jobs=[]
 for ix,k in enumerate(sets):
  order=0
  for part,deck,n in [('head',anchors,6),('more',others,2),('scope',family,2)]:
   if part=='head':
    for warm in ['Current','T9']:
     jobs.append(dict(part=part,case=k,order=order,round=0,method=warm,core=sets[k]));order+=1
   for r in range(1,n+1):
    if r%2:
     q=deck.copy()
     random.Random(6122814+ix*10+r).shuffle(q)
     if part!='head':q=['Current']+q+['Current']
    else:q.reverse()
    for u in q:
     jobs.append(dict(part=part,case=k,order=order,round=r,method=u,core=sets[k]));order+=1
 return jobs
def go():
 assert len(sets)==16 and appid(anc)=='181aee413cb11bca5a8d504186ae207b000bf9c129b670fb97cdd67adb109603'
 jobs=schedule();write(tables/'schedule.csv',jobs)
 for stage in ['head','more','scope']:
  def lane(i):
   a=[]
   for j in jobs:
    if j['core']!=i or j['part']!=stage:continue
    t=verify(j['method'],j['case'],root/'clock'/j['case'],str(j['order']),i)
    a.append(dict(part=j['part'],order=j['order'],round=j['round'],**t))
    if len(a)%40==0:log(stage,'core',i,len(a))
   return a
  with cf.ThreadPoolExecutor(6)as pool:allr=sum(pool.map(lane,range(0,12,2)),[])
  write(tables/f'cpu_{stage}.csv',allr);analyze(stage);log('done',stage,len(allr),max(r['kib']for r in allr));os.sync()
def analyze(stage):
 cases=get('cpu_'+stage);data=cc.defaultdict(list)
 for z in cases:
  assert z['status']=='0'and z['stream']==(record['C',z['case']]['source']if z['id']=='Current'else record['C'if z['id']=='FD2'else z['id'],z['case']]['digest'])
  if int(z['round'])>0:data[z['id'],z['case']].append(z)
 def secs(u,k,r=0):
  rows0=[float(w0['cpu'])for w0 in data[u,k]if not r or int(w0['round'])==r]
  assert rows0;return stats.median(rows0)
 raw=[];out=[];paired=[]
 for u in dict.fromkeys(r['id']for r in cases):
  ref=['Current']
  if (stage=='head' and u in ['T9','C','FD2']) or (stage=='ext' and u!='Current'):ref+=['C','FD2']
  if stage=='more'and u not in ('C','Current'):ref.append('C')
  if stage=='scope'and u.endswith('-T9'):ref.append(u.split('-')[0]+'-C')
  for b in ref:
   if b==u and b!='Current':continue
   for cfg in ('LB','RA'):
    inc=dict(part=stage,id=u,ref=b,cfg=cfg);ks=[k for k in sets if k.startswith(cfg)]
    assert len(ks)==8
    v0=[]
    for k in ks:
     assert len({q['core']for q in data[u,k]+data[b,k]})==1
     v0.append(dict(**inc,case=k,core=sets[k],time=secs(u,k),anchor=secs(b,k),pct=100*secs(u,k)/secs(b,k)))
    raw+=v0
    t=sum(x['time']for x in v0);a=sum(x['anchor']for x in v0)
    rr=[100*sum(secs(u,k,i)for k in ks)/sum(secs(b,k,i)for k in ks)for i in range(1,7 if stage=='head'else 5 if stage=='ext'else 3)]
    for i0,h in enumerate(rr,1):paired.append(dict(**inc,round=i0,pct=h))
    worst=max(v0,key=lambda j:j['pct']);out.append(dict(**inc,rounds=len(rr),pct=100*t/a,time=t,anchor=a,low=min(rr),high=max(rr),wins=sum(x['pct']<100 for x in v0),median_paired=stats.median(rr),worst=worst['case'],peak=worst['pct']))
 for kind,a0 in [('elapsed',raw),('timing',out),('rounds',paired)]:write(tables/(kind+'_'+stage+'.csv'),a0)
if __name__=='__main__':go()
