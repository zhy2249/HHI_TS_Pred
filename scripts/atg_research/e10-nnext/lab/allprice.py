from parts import *
def one(t):
 trial=list(alltrial(t,True));label='N'+str(t)
 write(tables/(label+'_modes.csv'),[dict(number=numbering(t)[q['mask']],**{k:v for k,v in q.items() if k!='b'})for q in trial])
 v=replay(trial,label,True,2)
 parent=trial[0]['name'];grp='R0_G3_N'+str(t)
 ind=uniq(v,'case','method');z=rd(meta/'frozen.json')[str(t)]
 old=uniq(rows(tables/(z['stage']+'_points.csv')),'case','method')
 for k in cat:assert int(ind[k,parent]['bits'])==int(old[k,z['base']]['bits']),(k,t)
 def tag(k):return label+'_'+str(k).zfill(2)
 plan=[];l=(1<<len(targets[t]))-1
 for r in trial:
  a=r['name'];mask=r['mask'];plan.extend([(a,'Current'),(a,grp)])
  if a!=parent:plan.extend([(a,parent),(parent,a)])
  if mask<=63:
   if mask:plan.append((a,tag(0)))
   for i in range(6):
    if mask&(1<<i):plan.append((a,tag(mask^(1<<i))))
  else:
   raw=mask-70
   for i in range(4):
    lo=raw^(1<<i)
    if raw&(1<<i)and lo:plan.append((a,tag(70+lo)))
 controls=report(label,v,plan,False)
 for c in ('LB','RA'):
  q=next(x for x in controls if x['method']==parent and x['ref']==grp and x['cfg']==c)
  assert q['bd_611_pct']<=0, q
  log('passed',t,c,len(trial),q['bd_611_pct'])
 write(tables/(label+'_costs.csv'),[dict(case=k,cfg=q['config'],**r)for k,q in cat.items()for r in rows(root/'work'/label/k/'cost.csv')])
 os.sync()
if __name__=='__main__':
 for t in map(int,sys.argv[1:]):one(t)
