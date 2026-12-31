from host import *
def fix():
 p0=meta/'dependencies.json'
 if p0.exists():return
 old=sha(tables/'plan.csv')
 oldm=sha(meta/'final.list')
 changed=[]
 for k in ('plan','overview','check_overview','pool_scores','bvi_screen','pool_plan','swaps'):
  z=get(k)
  for r in z:
   keys=fixed(r['keys'] if 'keys'in r else r['enter'])
   t=str(int(any(trail(i)for i in keys)))
   if r['trail']!=t:
    assert 'B22'in list0(keys)
    r['trail']=t
    if k=='plan':changed.append(r['short'])
  write(tables/(k+'.csv'),z)
 dump()
 a=get('plan');emit([arm(65535,'Current',set())]+a,meta/'test.list')
 assert oldm==sha(meta/'test.list')
 write(proj/'SF1-modes.csv',a)
 f='Lib/CommonLib/CommonDef.h';s=read0(f);x=s.index('constexpr unsigned limit=210;')
 put(src/f,s[:x]+definitions(a)+s[s.index('\n}',s.index('inline constexpr unsigned providers',x))+1:])
 put(p0,dict(fixed='B22 uses q241, timestamp of family 1',affected=changed,plan_before=old,plan_after=sha(tables/'plan.csv'),score_plan=oldm,reference=sha(tables/'points.csv'),failed=['T13','T15-BC']))
 print(changed)
if __name__=='__main__':fix()
