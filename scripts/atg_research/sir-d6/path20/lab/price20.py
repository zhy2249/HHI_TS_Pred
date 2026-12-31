from twenty import *
from math import log
def score(name='recover',write=True):
 ref={u['i']:u for u in tab18('paths')if u['variant']=='3'}
 x=tab20(name)
 plans={int(v['key']):v['tag'] for v in tab20('plans')}
 plans[-1]='NoZ';plans[-2]='Wave18'
 data=[];roles=[]
 for i,a in by(x,lambda q:q['i']).items():
  b=co[i];assert b['part']=='select'
  s=100/int(b['bits'])
  u=ref[i]
  z,=[v for v in a if v['key']=='-2']
  assert u['hash']==z['digest'] and u['payload']==z['payload'] and abs(float(u['cost'])-float(z['cost']))<1.e-7
  for v in a:
   code=int(v['id']);label=plans[code] if '_'not in v['key']else v['key']
   d=lambda k:(float(v[k])-float(z[k]))*s
   ids=dict(i=i,seq=b['seq'],cfg=b['cfg'],qp=b['qp'],key=v['key'],label=label)
   byrole=[d('t'+str(j))for j in range(49)]
   assert abs(sum(byrole)-d('cost'))<1.e-6
   data.append(dict(**ids,nominal=d('cost'),fee=d('payload'),energy=float(v['energy'])*s*log(2)/8192,ep=d('ep'),first=d('first'),later=d('cost')-d('first'),inside=sum(k for t,k in enumerate(byrole)if int(v['mask'])>>t&1),outside=sum(k for t,k in enumerate(byrole)if not(int(v['mask'])>>t&1))))
   roles.append(dict(**ids,**{'t'+str(j):byrole[j]for j in range(49)}))
 fields='nominal fee energy ep first later inside outside'.split()
 avg=report(data,fields,['key','label']);rc=report(roles,['t'+str(i)for i in range(49)],['key','label'])
 for k,w in [('avg',avg),('tasks',rc),('points',data),('by_source',report(data,fields,['key','label','seq']))]:
  f=name+'_'+k
  if write:save20(f,w)
  else:assert tab20(f)==[{a:str(b)for a,b in q.items()}for q in w]
 for k,y in by(avg,lambda v:v['label']).items():print(k,*[round(v[m],5)for v in y for m in ('nominal','fee','energy')])
 return avg
if __name__=='__main__':score(*sys.argv[1:])
