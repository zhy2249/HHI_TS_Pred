from eight import *
def summary():
 a=tab8('union8');assert len(a)==25*12
 plans={x['id']:x for x in tab8('union_plans')}
 for v in a:
  i=v['i'];m0=co[i];plan=plans[v['id']];assert v['bytes']==plan['used']and m0['part']=='select'
  n=int(v['n']);assert n==int(m0['regular'])+int(m0['ep'])
  assert abs(sum(float(v['r'+str(k)])for k in range(38))-float(v['delta']))<1e-5
  v.update(seq=m0['seq'],cfg=m0['cfg'],qp=m0['qp'],gain=100*float(v['delta'])/int(m0['bits']),visits=int(v['states'])/n,old=int(v['from567'])/n,clip=100*int(v['clips'])/n)
 z=report(a,['gain','visits','old','clip'],['id','bytes'])
 for r in z:
  b=[v for v in a if v['cfg']==r['cfg']and v['id']==r['id']]
  r.update(cap=plans[r['id']]['cap'],win=sum(v['gain']>0 for v in b),lo=min(v['gain']for v in b),hi=max(v['gain']for v in b))
 for k,b in by(z,lambda v:v['id']).items():
  print(k,b[0]['bytes'],*[round(r[f],5)for r in b for f in ('gain','visits','win')])
 save8('union_roll',z)
if __name__=='__main__':summary()
