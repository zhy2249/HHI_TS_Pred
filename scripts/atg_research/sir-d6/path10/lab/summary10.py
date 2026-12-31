from ten import *
import math
def summary(write=True):
 def pub(k,rows):
  if write:save10(k,rows)
  else:assert tab10(k)==[{j:str(a)for j,a in r.items()}for r in rows],k
 trial=[];slot=[]
 for kind,file in [('same6','a6'),('same4','e4'),('fixed','more'),('scaled','sc'),('scratch','fr'),('packed','pack')]:
  for r in tab10('int_grade'+file):trial.append(dict(experiment=kind,**r))
  for r in tab10('int_points'+file):slot.append(dict(experiment=kind,**r))
 pub('development',trial);pub('development_points',slot)
 given=[]
 for t in ['4','8']:
  for r in tab10('cv'+t):given.append(dict(model='Flow'+t,**r))
 pub('screen',given)
 pair=[('0','同流较早各帧'),('1','同流前一帧'),('2','排除本帧但含未来帧'),('3','同帧真值拟合')]
 a=[]
 for cfg in ('LB','RA'):
  for k,name in pair:
   best=max([r for r in tab10('transfer')if r['cfg']==cfg and r['scope']==k],key=lambda r:float(r['gain']))
   a.append(dict(history=name,**best))
 pub('transfer_summary',a)
 q=tab10('bd_summary');l=[]
 for name in ('567','A4','Flow4','Flow8','Scale4','Scale8'):
  def find(scope):return float(next(r for r in q if r['scope']==scope and r['label']==name and r['ref']=='Current')['bd_611_pct'])
  lb,c,e,r=map(find,['LB7','LBC','LBE','RAC'])
  assert abs((4*c+3*e)/7-lb)<1.e-8
  l.append(dict(label=name,lb=lb,c=c,e=e,ra=r,common=r-c,mix=c-lb,gap=r-lb,left_lb=lb+3,left_ra=r+3))
 pub('split',l)
 def log0(k):
  rows=tab10('snap_'+k);assert {r['i']for r in rows}=={i for i,v in co.items()if v['part']==k}
  return dict(part=k,sources=len({co[v['i']]['seq']for v in rows}),streams=len(rows),**{f:sum(int(r[f])for r in rows)for f in ('frames','events','nodes','active')})
 pub('acquisition',[log0(k)for k in ['train','select']])
 f=[]
 for k in range(8):
  a=(r10/'logs/gradtest').read_text().splitlines()[k].split()
  assert int(a[0])==k and float(a[1])<.005*max(1.,float(a[2]))
  f.append(dict(rule=k,directions=20,worst=a[1],peak=a[2],halved=a[3]))
 pub('gradients',f)
 if write:print(l[-1])
if __name__=='__main__':summary()

