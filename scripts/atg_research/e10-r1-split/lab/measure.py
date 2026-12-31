from validate import *
import random
all_single=[h for h,r in info.items() if r['role']=='单开']
main=[groupkey(g,7) for g in cohorts]+['X1','X2','X3','X5','X6','S1']
assert len(all_single)==60 and len(main)==9
def schedule():
 old=idx([r for r in arch('clock_points')if r['method']=='Current'],'case')
 ks=list(cat);sets={};load={i:0 for i in range(0,12,2)}
 for k in sorted(ks,key=lambda k:-float(old[k,]['cpu'])):
  i=min(load,key=load.get);load[i]+=float(old[k,]['cpu']);sets[k]=i
 plan=[]
 # Complete the nine shared routing controls first. Alternate repeated passes in reverse order.
 for phase,block in enumerate([main,all_single]):
  for i,k in enumerate(ks):
   deck=[('Current',0),('X3',0)]
   for rr in range(1 if phase else 2):
    a=block.copy();random.Random(38373+100*phase+i+rr*500).shuffle(a)
    v=['Current']
    for off in range(0,len(a),12):v+=a[off:off+12]+['Current']
    deck += [(u,1+rr*2)for u in v]+[(u,2+rr*2)for u in v[::-1]]
   for j,(name,nr) in enumerate(deck):
    plan.append(dict(phase=phase,case=k,core=sets[k],order=j,method=name,round=nr))
 write(tables/'order.csv',plan)
 log('schedule',len(plan),load,cc.Counter(x['phase']for x in plan))
 return plan
def clock():
 a=schedule();assert appid(anchor)=='181aee413cb11bca5a8d504186ae207b000bf9c129b670fb97cdd67adb109603'
 for phase in [0,1]:
  def lane(i):
   got=[]
   for q in a:
    if q['core']!=i or q['phase']!=phase:continue
    name=q['method'];k=q['case']
    rec=readback(name,k,int(cat[k]['frames']),root/'clock'/str(phase)/k,str(q['order']),i,save=(phase==0 and q['round']==1 and name in ('X3','X5') and cat[k]['qp']=='32'))
    got.append(dict(phase=phase,round=q['round'],order=q['order'],**rec))
    if len(got)%60==0:log('lane',phase,i,len(got),rec['peak_kib']if 'peak_kib'in rec else rec['kib'])
   return got
  with cf.ThreadPoolExecutor(6) as pool:v=sum(pool.map(lane,range(0,12,2)),[])
  write(tables/f'cpu{phase}.csv',v)
  log('phase complete',phase,len(v),max(r['kib']for r in v));summarize(phase);os.sync()
def summarize(phase):
 z=get(f'cpu{phase}');a=cc.defaultdict(list)
 for q in z:
  k=q['case'];assert q['n']==cat[k]['frames'] and q['status']=='0'
  assert q['stream']==p0[q['method'],k]['digest'] and q['app']==appid(anchor if q['method']=='Current'else dec)
  if int(q['round']):a[q['method'],k].append(q)
 def med(u,k,r=0):
  return stats.median(float(t['cpu'])for t in a[u,k]if not r or int(t['round'])==r)
 ans=[];pcs=[]
 for name in ['Current']+(main if phase==0 else all_single):
  for c in cfgs:
   ks=[k for k in cat if cat[k]['config']==c]
   n=4 if phase==0 else 2
   d0=[]
   for k in ks:
    v=a[name,k];assert len({x['core']for x in v+a['Current',k]})==1
    assert len(v)==(8 if not phase else 12)if name=='Current'else len(v)==n
    rec=dict(phase=phase,id=idstr(name),cfg=c,case=k,core=v[0]['core'],time=med(name,k),ref=med('Current',k),cpu=100*med(name,k)/med('Current',k))
    d0.append(rec);pcs.append(rec)
   xx=sum(t['time']for t in d0);yy=sum(t['ref']for t in d0)
   t0=[100*sum(med(name,k,j)for k in ks)/sum(med('Current',k,j)for k in ks)for j in range(1,n+1)]
   worst=max(d0,key=lambda q:q['cpu'])
   ans.append(dict(phase=phase,id=idstr(name),cfg=c,rounds=len(a[name,ks[0]]),ratio=100*xx/yy,time=xx,ref=yy,low=min(t0),high=max(t0),worst=worst['case'],peak=worst['cpu']))
 write(tables/f'time{phase}.csv',ans);write(tables/f'elapsed{phase}.csv',pcs)
if __name__=='__main__':clock()

