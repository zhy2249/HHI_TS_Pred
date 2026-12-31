from twentyfive import *
def analyze(parts=('train','select'),write=True):
 per=[];costs=[];traces=[]
 for p0 in parts:
  charges=tab25('charge_'+p0);roles=tab25('tasks_'+p0)
  ref={r['i']:r for r in charges if r['mask']=='0'}
  check=[r for r in tab24('packed')if r['label']=='Joint24']
  if p0=='select':assert all(r['digest']==ref[r['i']]['digest'] and r['payload']==ref[r['i']]['payload']for r in check)
  assert set(ref)=={i for i,q in co.items()if q['part']==p0}
  sections=tab25('sections_'+p0)
  G=by(sections,lambda t:(t['i'],t['mask'],t['rule']))
  for u in charges:
   i=u['i'];mask=int(u['mask']);rule=int(u['rule']);rows=G[i,str(mask),str(rule)]
   z=co[i];n=int(z['ep'])+int(z['regular']);k=100/int(z['bits'])
   a=dict(i=i,seq=z['seq'],part=p0,cfg=z['cfg'],qp=z['qp'])
   assert abs(float(u['cost'])-sum(float(v['skip'])for v in rows))<.003
   assert n==sum(int(v['n'])for v in rows)and len(rows)==7
   if not mask:
    for v in rows:
     per.append(dict(**a,group=v['group'],percent=100*int(v['n'])/n,share=100*int(v['active'])/n,reach=100*int(v['starts'])/n,avg=int(v['n'])/max(1,int(v['runs'])),cur=float(v['cur'])*k,gain=(float(v['cur'])-float(v['ref']))*k,extra=(float(v['prior'])-float(v['ref']))*k))
   else:
    inside=sum((float(v['skip'])-float(v['ref']))*k for v in rows if mask>>int(v['group'])&1)
    m=lambda h:(float(u[h])-float(ref[i][h]))*k
    costs.append(dict(**a,mask=mask,rule=rule,inside=inside,later=m('cost')-inside,cost=m('cost'),payload=m('payload'),first=m('first'),ep=m('ep'),affected=sum(int(v['n'])for v in rows if mask>>int(v['group'])&1)*100/n))
  for v in roles:
   z=co[v['i']];k=100/int(z['bits']);n=int(z['ep'])+int(z['regular'])
   traces.append(dict(seq=z['seq'],part=p0,cfg=z['cfg'],task=v['task'],pct=100*int(v['n'])/n,act=100*int(v['active'])/n,gain=(float(v['cur'])-float(v['ref']))*k,extra=(float(v['prior'])-float(v['ref']))*k,load=float(v['ref'])*k))
 s=report(per,'percent share reach avg cur gain extra'.split(),['part','group'])
 t=report(traces,'pct act gain extra load'.split(),['part','task'])
 r=report(costs,'inside later cost payload first ep affected'.split(),['mask','rule'])if costs else []
 if write:
  for k,y in [('coverage',s),('role_roll',t),('interventions',r),('points',per),('flow',costs)]:
   if y:save25(k,y)
 else:
  for k,y in [('coverage',s),('role_roll',t),('interventions',r),('points',per),('flow',costs)]:
   assert tab25(k)==[{a:str(b)for a,b in v.items()}for v in y]
 for k,q in by([x for x in s if x['part']==parts[-1]],lambda v:v['group']).items():
  print('group',k,*[round(t[h],4)for h in ['percent','avg','gain','extra']for t in q])
 for (k,l),q in by(r,lambda v:(v['mask'],v['rule'])).items():
  print('mask',k,l,*[round(t[h],4)for h in ['inside','later','payload'] for t in q])
if __name__=='__main__':analyze(tuple(sys.argv[1:])or ('train','select'))
