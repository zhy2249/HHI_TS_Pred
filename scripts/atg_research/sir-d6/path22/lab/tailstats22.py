from twentytwo import *
names='CurrentRow Prior Before Round Fixed Online Split21 Hold'.split()
def stats(save=True):
 points=[];loss=[]
 for part,count in [('train',77),('select',25)]:
  a=tab22('outlet_'+part)
  b=tab22('roles_'+part)
  assert len(a)==count*len(names) and len(b)==49*count
  for i,v in by(a,lambda r:r['i']).items():
   z=co[i]
   assert z['part']==part and set(q['bits']for q in v)=={z['bits']}
   k=int(z['bits']);D={w['name']:w for w in v}
   assert set(D)==set(names)
   u=[e for e in b if e['i']==i];n=sum(int(q['n'])for q in u)
   assert n==int(z['regular'])+int(z['ep']) and sorted(int(x['t'])for x in u)==list(range(49))
   if part=='select':assert D['Split21']['digest']==next(r['digest']for r in tab22('exact')if r['i']==i)
   meta=dict(i=i,seq=z['seq'],part=part,cfg=z['cfg'],qp=z['qp'])
   for tag,w in D.items():
    assert abs(sum(float(q[tag])for q in u)-float(w['cost']))<1.e-10*float(w['cost'])
    diff=lambda a,ref:100*(float(D[ref][a])-float(w[a]))/k
    points.append(dict(**meta,name=tag,cost=diff('cost','CurrentRow'),payload=diff('payload','CurrentRow'),nominalVsSplit=diff('cost','Split21'),integerVsSplit=diff('payload','Split21'),firstVsSplit=diff('first','Split21'),epVsSplit=diff('bypass','Split21')))
   for q in u:
    v=lambda a,c:100*(float(q[a])-float(q[c]))/k
    loss.append(dict(**meta,t=q['t'],rate=100*int(q['n'])/n,base=v('CurrentRow','Prior'),early=v('Prior','Before'),tail=v('Before','Split21'),res=v('Before','Round'),fixed=v('Round','Fixed'),adapt=v('Round','Online'),both=v('Round','Split21'),adaptLast=v('Fixed','Split21'),fixedLast=v('Online','Split21'),hold=v('Hold','Split21')))
 ps=report(points,'cost payload nominalVsSplit integerVsSplit firstVsSplit epVsSplit'.split(),['part','name'])
 roles=report(loss,'rate base early tail res fixed adapt both adaptLast fixedLast hold'.split(),['part','t'])
 for tip,data in [('outlet_summary',ps),('outlet_points',points),('tail_roles',roles)]:
  if save:save22(tip,data)
  else:assert tab22(tip)==[{k:str(v)for k,v in r.items()}for r in data]
 for r in ps:
  if r['part']=='select':print(r['cfg'],r['name'],*(round(r[k],4)for k in ('cost','payload','nominalVsSplit','integerVsSplit')))
 if save:return roles
if __name__=='__main__':stats()
