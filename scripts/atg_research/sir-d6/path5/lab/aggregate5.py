from five import *
def data5():
 arr=[]
 for k in ['train','select','check']:
  v=take('branch_'+k+'_roll')
  for r in v:
   s={a:y for a,y in r.items()if a not in ['hard','peak']}
   label='C8' if r['width']=='8' else 'C4'
   v0={'3_0':'完整','3_1':'屏蔽结构输入','3_2':'屏蔽方向','3_3':'两者都屏蔽','3_4':'参考字段置零','3_5':'邻域字段置零','2_0':'半强度'}[r['mode']]
   arr.append(dict(part=k,label=label,scope=v0,**s))
 export('role_share',arr)
 raw=[dict(part=k,**z)for k in ['select','check']for z in take('match_'+k)]
 export('model_match',raw)
 load0=[]
 for part in ('select','check'):
  for cfg in ['LB','RA','all']:
   x=[v for v in raw if v['part']==part and v['width']=='8' and cfg in ('all',co[v['i']]['cfg'])]
   tot=lambda k:sum(int(y[k])for y in x)
   e=tot('events');p=tot('pass');nodes=tot('valid')
   core=16*(e-p)-10*tot('repeat');a=16*nodes
   load0.append(dict(part=part,cfg=cfg,n=len(x),events=e,active=e-p,reference_reads=core,nodes=nodes,extra_reads=a,extra_percent=100*a/core,per_active=a/(e-p),pernode=(e-p)/nodes,structural=tot('syntax')))
 export('traffic',load0)
 params=read(root/'path4/tables/memory.csv')
 mem=[]
 for name,prev,k in [('P128','P128',0),('L128','L128',0),('C8','P128',8),('C4','L128',4)]:
  u,=[z for z in params if z['label']==prev];tot=int(u['params']);obj=int(u['live']);digest=u['profile']
  if k:
   ptr=wk/('H2_'+str(k)+'.dat');digest=sha(ptr)
   assert ptr.stat().st_size==tot+4224;tot+=4224
   obj=int(next(x['object'] for x in take('bounds') if x['label']==name))
  mem.append(dict(label=name,fixed=tot,static_node=4224 if k else 0,cal=int(u['cal_rom']),route=int(u['model_delta']),history=int(u['history']),nodebuf=64 if k else 0,cache=int(u['cache']),object=obj,fp=digest))
 export('memory',mem)
 out=[]
 for k in ['diag','rank128f12','rank128f48']:
  for r in take(k+'_estimate'):
   out.append(dict(test=k,**{a:x for a,x in r.items()if not a.startswith('role')}))
 export('projections',out)
 out=[]
 for k in ['moment','spin','power','sense','parity']:
  for r in take(k+'_detail'):
   out.append(dict(test=k,**r))
 export('diagnostic',out)
 saved={z['i']:z for z in take('restored')};records=[]
 for s in ['train','select','check']:
  for v in take('nodes_'+s):
   i=v['i'];r=saved.get(i)
   records.append(dict(part=s,**v,updated_log=r['recapture']if r else '',repeated=int(r is not None)))
 export('observed',records)
 n=0
 for z in take('branch_check_points'):
  if z['mode']=='3_0':n+=1
 assert n==70
if __name__=='__main__':data5()

