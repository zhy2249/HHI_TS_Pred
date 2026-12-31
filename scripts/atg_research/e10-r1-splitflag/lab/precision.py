from native0 import *
from extend import plus
import exttest as ep
from itertools import permutations
def execute():
 ep.register()
 which={r['case']:int(r['core'])for r in fd('order')}
 design=list(permutations(['C','FD2','U6']))
 def lane(i):
  a=[]
  for j,(k,n) in enumerate(which.items()):
   if i!=n:continue
   seq=design[j%6:]+design[:j%6];count=0
   for r,t in enumerate([('U6','C','FD2')]+seq):
    for u in t:
     z=verify(u,k,root/'precision'/k,str(count),i)
     a.append(dict(part='balance',round=r,order=count,**z));count+=1
   log(k,i,len(a))
  return a
 with cf.ThreadPoolExecutor(6)as th:data=sum(th.map(lane,range(0,12,2)),[])
 assert len(data)==336;write(tables/'balance.csv',data)
def calc():
 a=[r for r in get('balance')+get('cpu_ext')if int(r['round'])and r['id']in ('C','U6','FD2')]
 assert all(r['status']=='0'for r in a)
 out=[];allv=[]
 for c in ('LB','RA'):
  for b in ('FD2','C'):
   for scope in ('ext','balance','combined'):
    keys=[k for k in windows if source0[k,]['window']=='main'and k.startswith(c)]
    ch={}
    for k in keys:
     v=[r for r in a if r['case']==k and scope in (r['part'],'combined')]
     assert len(set(r['core']for r in v))==1
     sides={u:{(r['part'],r['round']):float(r['cpu'])for r in v if r['id']==u}for u in ('U6',b)}
     assert sides['U6'].keys()==sides[b].keys()
     idx0=list(sides[b]);assert len(idx0)=={'ext':4,'balance':6,'combined':10}[scope]
     x,w=(stats.median(sides[u].values())for u in ('U6',b))
     ch[k]=(x,w,sides)
     allv.append(dict(stage=scope,cfg=c,ref=b,case=k,n=len(idx0),seconds=x,anchor=w,pct=100*x/w))
    def ratio(skip=None):
     v=[ch[k]for k in keys if k!=skip]
     return 100*sum(q[0]for q in v)/sum(q[1]for q in v)
    vals=[100*sum(z[2]['U6'][j] for z in ch.values())/sum(z[2][b][j]for z in ch.values())for j in idx0]
    out.append(dict(stage=scope,cfg=c,ref=b,rounds=len(vals),pct=ratio(),low=min(vals),high=max(vals),worst=max(100*x/y for x,y,_ in ch.values()),faster=sum(x<y for x,y,z in ch.values()),leave_low=min(ratio(k)for k in keys),leave_high=max(ratio(k)for k in keys)))
 write(tables/'precision.csv',out);write(tables/'precision_points.csv',allv)
 for r in out:print(r['stage'],r['cfg'],r['ref'],round(r['pct'],4))
if __name__=='__main__':execute();calc()
