from native33 import *
def account(save=True):
 layout=[];size=[]
 def store(k,z):
  if save:save33(k,z)
  assert tab33(k)==[{a:str(b)for a,b in x.items()}for x in z]
 compression={q['label']:q for q in tab33('compression')}
 for name in phases:
  k=base33(name);new=name!=k;f=bins[name]
  v=subprocess.check_output(['size','-A',f],text=True)
  s={a.split()[0]:int(a.split()[1])for a in v.splitlines()if a.startswith('.')}
  g=dict(label=name,size=f.stat().st_size,code=s['.text'],rodata=s['.rodata'],bss=s['.bss'],tbss=s.get('.tbss',0),program=sign[name])
  if not new:
   q,=[t for t in tab30('sections')if t['label']==k]
   assert all(str(g[h])==y for h,y in q.items())
  size.append(g)
  if k in names:
   obj=f.parent/'RouteBin.o'
   content=subprocess.check_output(['nm','-CS',obj],text=True)
   def field(key):return sum(int(t.split()[1],16)for t in content.splitlines()if t.endswith(key))
   r=compression[k]
   model=field('stage2::model');active=field('stage2::state')
   assert field('mapped24::odds')==196 and not field('::oddsRatio')
   z=next(w for w in tab33('proof_select')if w['label']==k)
   n='new'if new else'old'
   assert model==int(z[n+'Model']) and active==int(z[n+'State'])==g['tbss']
   fixed=int(r['fixed'if new else'original']);words=int(r[n+'_vector']);params=int(r[n+'_params'])
   added=64 if new else 0
   assert fixed==params+14114+20 and fixed==23768+592+(1280 if k=='Open30'else 296)+words+added
   layout.append(dict(label=name,vectors=words,remap=added,fixed=fixed,bookBytes=params,objectBytes=model,padding=model-params,selector=20,prior=14114,state=active,allState=active+1104,temporary=48,perNode=(int(r['width'])*4+1+(8 if k=='Open30'else 0))if new else 0,nonCoeffBytes=(8 if k=='Open30'else 0)if new else int(r['width'])*int(r['banks']),coeffBytes=4*int(r['width'])+(8 if new else 16)*(k=='Open30'),slopeGate=24))
 store('layout',layout);store('sections',size)
 for tag in ['lanes','example','dependency_summary']:store(tag,tab30(tag))
 store('pilot', [dict(batch=tag,**r)for tag in ['pass1']+ [key+n for key in ('node','tight') for n in names]for r in tab33(tag+'_roll')])
 store('frames',[v for v in tab30('frame_summary')if v['label']in ('Joint27','567',*names) and v['segment']in ('intra','inter','first','rest')])
 store('history',[v for v in tab30('bd_summary')if v['label']in ('A4','Joint27','Lean29',*names) and v['ref']=='Current'])
if __name__=='__main__':account()
