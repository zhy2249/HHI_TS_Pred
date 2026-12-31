from cells32 import *
def charges(part):
 rows=tab32('cell_'+part+'_roles')
 ids=[i for i,x in co.items()if x['part']==part];index={k:i for i,k in enumerate(ids)};options=arms();a=len(options)
 assert len(rows)==len(ids)*a*37
 data=np.full((len(ids),a,37),np.nan);occ=np.zeros((len(ids),37))
 for r in rows:
  j=index[r['i']];k=int(r['label']);b=int(r['g'])
  if not k:occ[j,b]=int(r['events'])
  assert int(r['events'])==occ[j,b]
  data[j,k,b]=float(r['nominal'])
 assert np.isfinite(data).all()
 for item in tab32('cell_'+part):
  i=item['i'];t=int(item['label']);v=co[i]
  assert abs(data[index[i],t].sum()+float(v['ep'])-float(item['nominal']))<.002
  assert occ[index[i]].sum()==int(v['regular'])
 cost=np.array([float(co[i]['bits'])for i in ids]);gain=(data[:,0:1]-data)*100/cost[:,None,None];freq=occ/occ.sum(1)[:,None]
 def grp(cfg,y):
  p=by([i for i in ids if co[i]['cfg']==cfg],lambda k:co[k]['seq'])
  return np.array([y[[index[i]for i in stream]].mean(0)for stream in p.values()]).mean(0)
 return np.stack([grp(c,gain)for c in ['LB','RA']]),np.stack([grp(c,freq)for c in ['LB','RA']])
def allocate(gain,freq,capacity,tax=0.,cap=4):
 opt=arms();z=np.full(capacity+1,-np.inf);z[0]=0.
 actions=[]
 for role in range(37):
  t=np.full_like(z,-np.inf);c=np.full_like(z,-1,dtype=int)
  for j,(w,m,kind)in enumerate(opt):
   k=m.bit_count();weight=w*k
   if weight>capacity or k>cap:continue
   current=gain[:,j,role];value=current.mean()-tax*freq[:,role].mean()*k
   x=capacity+1-weight
   r=z[:x]+value;mask=r>t[weight:]
   t[weight:][mask]=r[mask];c[weight:][mask]=j
  actions.append(c);z=t
 take=int(z.argmax());score=z[take];choice=[]
 for row in actions[::-1]:
  j=row[take];assert j>=0;choice.append(int(j));w,m,k=opt[j];take-=w*m.bit_count()
 assert take==0
 choice.reverse();return choice,float(score)
def rates(choices,gain,freq):
 opt=arms()
 b=np.array([opt[j][1].bit_count()for j in choices])
 values=lambda t:gain[t,choices,np.arange(37)].sum()
 return dict(LB=values(0),RA=values(1),readLB=b@freq[0],readRA=b@freq[1])
def train(save=True):
 g,f=charges('train');arms0=arms()
 rules=[('neutral',0,0,0),('B64',32,0,1),('B128',64,0,1),('B256',128,0,1),('B512',256,0,1),('B1024',512,0,1),('B256M',128,0,4),('B512M',256,0,4),('B512T',256,.025,4),('B512H',256,.075,4),('B512S',256,.2,4),('Large',37*64,0,4)]
 layouts=[];items=[]
 for name,capacity,price,limit in rules:
  route,score=allocate(g,f,capacity,price,limit);keys=[arms0[r]for r in route]
  info=rates(route,g,f)
  assert abs(score-.5*(info['LB']+info['RA']-price*(info['readLB']+info['readRA'])))<1.e-9
  items.append(dict(id=len(layouts),label=name,bytes=capacity*2,tax=price,limit=limit,used=sum(w*m.bit_count()*2 for w,m,k in keys),terms=sum(m.bit_count() for w,m,k in keys),roles=sum(bool(m)for w,m,k in keys),**info))
  layouts.append((name,keys))
 serialize('choice',layouts,save)
 if save:save32('allocation',items)
 else:assert tab32('allocation')==[{k:str(v)for k,v in z.items()}for z in items]
 return items,layouts
def validate(save=True):
 items,schemes=train(False)
 g,f=charges('select')
 old=tab32('cell_select_roles');source={(v['i'],int(v['label']),int(v['g'])):v for v in old}
 plan=arms()
 result=[];scores=[];catalogue=tab32('choice_select_roles')
 base={q['i']:q for q in tab32('readout')if q['label']=='Slim30'}
 for r in catalogue:
  j=int(r['label']);t=int(r['g']);key=schemes[j][1][t]
  assert r['nominal']==source[r['i'],plan.index(key),t]['nominal']
 for r in tab32('choice_select'):
  i=r['i'];v=co[i];z=base[i];cfg=v['cfg'];label=items[int(r['label'])]['label']
  if label=='neutral':assert all(z[k]==r[k]for k in ('digest','payload','first'))
  diff=lambda k:(float(z[k])-float(r[k]))*100/int(v['bits'])
  result.append(dict(i=i,seq=v['seq'],cfg=cfg,qp=v['qp'],label=label,increment=diff('payload'),first=diff('first'),nominal=diff('nominal')))
 agg=group32(result,'choice_points','increment first nominal'.split(),['label'],'choice_summary',save)
 details=[]
 for q,(name,layout)in zip(items,schemes):
  opt=[plan.index(k)for k in layout]
  value=rates(opt,g,f)
  for c,cfg in enumerate(('LB','RA')):
   a,=[z for z in agg if z['label']==name and z['cfg']==cfg]
   assert abs(a['nominal']-value[cfg])<1.e-9
   scores.append(dict(name=name,cfg=cfg,bytes=q['used'],roles=q['roles'],terms=q['terms'],fit=q[cfg],reads=value['read'+cfg],nominal=a['nominal'],earned=a['increment'],first=a['first'],wins=a['win']))
   for j,k in enumerate(opt):
    w,b,m=layout[j];details.append(dict(name=name,cfg=cfg,role=j,arm=k,states=w*b.bit_count(),mask=b,mode=m,saved=g[c,k,j],visits=f[c,j]))
 for key,d in [('front',scores),('component',details)]:
  if save:save32(key,d)
  else:assert tab32(key)==[{k:str(v)for k,v in z.items()}for z in d]
 return scores
if __name__=='__main__':
 if len(sys.argv)==1:
  for v in train()[0]:print(v['label'],v['used'],v['roles'],round(v['LB'],5),round(v['RA'],5))
 else:
  for k,q in by(validate(),lambda t:t['name']).items():print(k,q[0]['bytes'],q[0]['terms'],*[round(r[t],5)for t in ['earned','reads']for r in q],*[z['wins']for z in q])
