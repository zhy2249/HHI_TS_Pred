from thirtyone import *
def make(save=True):
 # Tests are grouped by one hypothesis, avoiding a Cartesian product.
 base=(1,3,0,1,9,1)
 bank=[]
 def add(group,*cases):
  for args in cases:
   if args not in bank:bank.append(args)
 add('group',base,(0,3,0,1,9,1),(2,3,0,1,9,1),(3,1,0,1,9,1),(4,3,0,1,9,1),(5,3,0,1,9,1),(6,2,0,1,9,1))
 add('history',*((1,j,0,1,9,1)for j in (0,1,2,4,5)))
 add('code',*((1,5 if j==6 else 3,j,1,9,1)for j in range(1,10)))
 add('step',*((1,3,0,j,9,1) for j in (0,2,3,4)))
 add('duration',*((1,3,0,1,j,1)for j in (0,6,12)))
 add('map',*((1,3,0,1,9,f)for f in (0,2)))
 add('one',*((1,1,0,j,9,1)for j in (0,2,3)))
 info=[]
 for i,(g,h,source,step,forget,form)in enumerate(bank):
  info.append(dict(id=i,g=g,width=h,source=source,speed=step,forget=forget,form=form,weights=[1,9,43,1362,20,4,86][g]*(1<<h)))
 if save:
  save31('plan',info)
  put(work31/'plan.txt',''.join(' '.join(map(str,list(row.values())[:-1]))+'\n'for row in info))
 else:assert tab31('plan')==[{k:str(v)for k,v in r.items()}for r in info]
 return info
def eval31(tag='plan',part='select',save=True):
 data=tab31(tag+'_'+part);rows=[]
 plan=tab31(tag);spec={v['id']:v for v in plan}
 ref={q['i']:q for q in tab28('latent_'+part)}if part!='check'else {q['i']:q for q in tab28('review')if q['label']=='Current'}
 assert set(ref)==set(z['i']for z in data)
 assert len(data)==len(set((v['id'],v['i'])for v in data))==len(ref)*len(plan)
 for r in data:
  i=r['i'];v=co[i];scale=100/int(v['bits']);n=int(v['regular'])
  if part=='check':
   assert ref[i]['digest']==r['base_digest']and ref[i]['payload']==r['base']and abs(float(ref[i]['nominal'])-float(r['nominal_ref']))<.001
  else:assert abs(float(r['nominal_ref'])-float(ref[i]['current'])-int(v['ep']))<.001
  assert v['part']==part
  gain=(int(r['base'])-int(r['total']))*scale
  first=(int(r['first_ref'])-int(r['first']))*scale
  rows.append(dict(i=i,id=r['id'],seq=v['seq'],qp=v['qp'],cfg=v['cfg'],gain=gain,nominal=(float(r['nominal_ref'])-float(r['nominal']))*scale,first=first,other=gain-first,moved=100*int(r['changed'])/n,saturated=100*int(r['clips'])/n,updates=100*int(r['updates'])/n))
 agg=report(rows,'gain nominal first other moved saturated updates'.split(),['id'])
 for t in agg:
  sample=[z for z in rows if z['id']==t['id']and z['cfg']==t['cfg']]
  t.update(**{('terms'if k=='n'else k):v for k,v in spec[t['id']].items()if k!='id'},wins=sum(z['gain']>0 for z in sample),low=min(z['gain']for z in sample),high=max(z['gain']for z in sample))
 for suff,x in [('points',rows),('summary',agg)]:
  key=tag+'_'+part+'_'+suff
  if save:save31(key,x)
  else:assert tab31(key)==[{k:str(v)for k,v in w.items()}for w in x]
 return agg
if __name__=='__main__':
 if len(sys.argv)==1:print(len(make()))
 else:
  for idx,q in by(eval31(*sys.argv[1:]),lambda u:u['id']).items():print(idx,q[0]['weights'],*[round(u['gain'],5)for u in q],*[u['wins']for u in q])
