from init import *
from policy import TYPES,models
def getclocks():
 z=source();root=P(os.environ['S'])/'results/atg_e11_20261218/time/main'
 c=read(root/'clock.csv')
 r=[]
 for t in z[:28]:
  w=[u for u in c if u['method']=='Current'and u['case']==t['case']]
  assert len(w)==2 and w[0]['input']==w[1]['input']==t['sha256']
  assert all(v['frames']==v['md5']=='32' for v in w)
  r.append(dict(i=t['i'],case=t['case'],base=t['sha256'],cpu0=w[0]['cpu'],cpu1=w[1]['cpu'],dec=w[0]['decoder']))
 write('history',r,data)
def modelcost():
 rows=[];params=[]
 static=set('B PA Q QT aspect co fill h near qp rel shape slice sx sy uv span'.split())
 for scheme,sz in models.items():
  if scheme=='R0':continue
  for b,n in zip(TYPES,sz):
   h=js(data/f'pnarrow{b}.json')[:n]
   u=[tuple(t)for q in h for t in q['tests']]
   unique=set(u)
   stats=dict(method=scheme,part=b,count=n,total=len(u),unique=len(unique),stable=sum(f in static for f,t in unique),dynamic=sum(f not in static for f,t in unique),fields=len(set(f for f,t in u)),params=128*n,software=(128+14)*n)
   params.append(stats)
   if scheme=='R4':
    for j,q in enumerate(h):
     rows.append(dict(key=b,table=j,condition=' & '.join(str(a)+' > '+str(k)for a,k in q['tests']),min=min(q['d']),max=max(q['d'])))
 write('model',params);write('checks',rows)
 return params
def report():
 params=modelcost();clocks=read(data/'history.csv');work=[];z=read(out/'coverage.csv');m=read(out/'mass.csv')
 for row in source():
  i=int(row['i']);c=z[i]
  if i>=28:continue
  t=clocks[i];sec=(float(t['cpu0'])+float(t['cpu1']))/2
  mass=next(x for x in m if x['model']=='R4'and int(x['i'])==i)
  act=int(c['body'])+int(c['prefix']);assert act==int(mass['oldBins'])
  v=loadL(i,'m edge n')
  count=dict(A=int(c['prefix']),S=np.count_nonzero(v['edge']==0),M=np.count_nonzero(v['m']),G=np.minimum(v['m'].astype(int)-1,6).clip(0).sum())
  assert sum(count.values())==act
  for method in ['R2','R4','R6','R8']:
   q=[x for x in params if x['method']==method]
   total=lambda k:int(sum(count[r['part']]*r[k]for r in q))
   du=int(c['tu'])*sum(r['stable']for r in q)
   work.append(dict(i=i,case=row['case'],model=method,seconds=sec,events=act,symbols=mass['packet'],reads=total('count'),comp=total('total'),shared=total('dynamic')+du,tuSetup=du,budget_ms=sec*20,ns=sec*2.e7/act,ns_per_read=sec*2.e7/total('count'),**count))
 write('cost',work)
 rs=[]
 for scope,idx in groups().items():
  if scope=='other':continue
  for m0 in ['R2','R4','R6','R8']:
   q=[x for x in work if x['i']in idx and x['model']==m0]
   tot=lambda k:sum(float(w[k])for w in q)
   events=tot('events');t0=tot('seconds');limit=2.e7*t0/events
   rs.append(dict(scope=scope,method=m0,baseSeconds=t0,old=int(events),logical=int(tot('symbols')),reduced=100*(1-tot('symbols')/events),reads=tot('reads')/events,comp=tot('comp')/events,shared=tot('shared')/events,ns=limit,point_min=min(x['ns']for x in q),point_max=max(x['ns']for x in q),**{'ns'+str(a):events*a*1e-7/t0 for a in [10,20,40,80]}))
 write('budget',rs)
 if __name__=='__main__':
  for t in rs:
   if t['scope']in ('CE','held')and t['method']in ('R2','R4'):print(t)
if __name__=='__main__':
 import sys
 if 'get'in sys.argv:getclocks()
 report()
